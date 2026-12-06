"""Compare cached Python zip applications with unconditional, cache-free builds."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
TOOLS = ("quote", "invoice")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pack(src, tool, target):
    with ZipFile(target, "w") as archive:
        for name, source in [("__main__.py", tool), ("pricing.py", "pricing")]:
            # Fixed ZIP metadata keeps the comparison about source inputs.
            archive.writestr(ZipInfo(name), (src / (source + ".py")).read_bytes())


def key(src, tool, broken):
    names = [tool] if broken and tool == "invoice" else [tool, "pricing"]
    inputs = [(n, digest((src / (n + ".py")).read_bytes())) for n in names]
    return digest(json.dumps([tool, digest(Path(__file__).read_bytes()), inputs]).encode())


def cached(src, tool, cache, broken):
    path = cache / (key(src, tool, broken) + ".pyz")
    if path.exists():
        return path, "reuse"
    pack(src, tool, path)
    return path, "build"


def scenario(work, name, changed, broken):
    src = work / name / "src"
    shutil.copytree(ROOT / "src", src)
    cache = src.parent / "cache"
    cache.mkdir()
    for tool in TOOLS:
        cached(src, tool, cache, broken)
    if changed == "README":
        (src / "README.md").write_text("Updated usage instructions.\n")
    else:
        path = src / (changed + ".py")
        old, new = ('"quote"', '"quote v2"') if changed == "quote" else ("* 100", "* 110")
        original = path.read_text()
        assert original.count(old) == 1
        path.write_text(original.replace(old, new))
    start = time.perf_counter()
    outputs = [cached(src, t, cache, broken) for t in TOOLS]
    elapsed = (time.perf_counter() - start) * 1000
    verdicts = []
    lines = [f"### {name}", f"Incremental selection and packaging: {elapsed:.3f} ms", ""]
    for tool, (artifact, action) in zip(TOOLS, outputs):
        clean = src.parent / (tool + "-clean.pyz")
        pack(src, tool, clean)  # No cache lookup or dependency selector.
        actual, reference = artifact.read_bytes(), clean.read_bytes()
        result = "PASS" if actual == reference else "BLOCK"
        verdicts.append((action, result))
        commands = [subprocess.check_output([sys.executable, str(p)], text=True).strip()
                    for p in (artifact, clean)]
        lines.extend([f"- {tool}: {action} · {result}",
                      f"  - incremental: `{digest(actual)}` → `{commands[0]}`",
                      f"  - clean: `{digest(reference)}` → `{commands[1]}`"])
        if result == "BLOCK":
            with ZipFile(artifact) as a, ZipFile(clean) as b:
                differences = [n for n in b.namelist() if a.read(n) != b.read(n)]
            assert differences == ["pricing.py"] and commands == ["invoice 300", "invoice 330"]
            lines.append("  - Changed archive member: pricing.py")
    return verdicts, lines


def main():
    cases = [
        ("Quote-only edit", "quote", False, [("build", "PASS"), ("reuse", "PASS")]),
        ("README edit", "README", False, [("reuse", "PASS"), ("reuse", "PASS")]),
        ("Shared pricing, incomplete invoice key", "pricing", True, [("build", "PASS"), ("reuse", "BLOCK")]),
        ("Shared pricing, corrected invoice key", "pricing", False, [("build", "PASS"), ("build", "PASS")]),
    ]
    report = ["## Incremental builds checked against clean packages"]
    with tempfile.TemporaryDirectory() as temp:
        for name, changed, broken, expected in cases:
            verdicts, lines = scenario(Path(temp), name, changed, broken)
            print("\n".join(lines), flush=True)
            if verdicts != expected:
                raise RuntimeError(f"{name}: expected {expected}, observed {verdicts}")
            report.extend(["", *lines])
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            print("\n".join(report), file=summary)


if __name__ == "__main__":
    main()
