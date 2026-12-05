"""Verify both the expected discrepancy and byte-identical fixed wheels."""
import hashlib
import os
from pathlib import Path
from zipfile import ZipFile

report = []
for mode in ("clock", "fixed"):
    paths = [next(Path("results", runner, mode).glob("*.whl")) for runner in ("a", "b")]
    blobs = [p.read_bytes() for p in paths]
    report.append(f"### {mode}\n")
    for runner, blob in zip(("A", "B"), blobs):
        report.append(f"- Runner {runner} SHA-256: `{hashlib.sha256(blob).hexdigest()}`")
    with ZipFile(paths[0]) as a, ZipFile(paths[1]) as b:
        assert sorted(a.namelist()) == sorted(b.namelist())
        changed = [n for n in a.namelist() if a.read(n) != b.read(n)]
        stamp = "quote_policy/_build.py"
        for runner, archive in (("A", a), ("B", b)):
            report.append(f"- Runner {runner} {stamp}: `{archive.read(stamp).decode().strip()}`")
        if mode == "clock":
            assert blobs[0] != blobs[1]
            assert sorted(changed) == sorted([stamp, next(n for n in a.namelist() if n.endswith(".dist-info/RECORD"))])
            report.append("- Changed members: " + ", ".join(changed))
        else:
            assert not changed and blobs[0] == blobs[1]
            report.append("- Entire wheel archives are byte-for-byte identical.")
summary = "\n".join(report)
print(summary)
with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as stream:
    print(summary, file=stream)
