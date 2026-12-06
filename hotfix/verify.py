"""Build each pinned source tree and exercise the same CSV consumer and total check."""
import csv
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import zipapp
from zipfile import ZipFile


def import_legacy(raw):
    reader = csv.DictReader(io.StringIO(raw))
    if reader.fieldnames != ["quote_id", "total_pence"]:
        raise ValueError(f"unexpected CSV header: {','.join(reader.fieldnames)}")
    row, = reader
    if row["quote_id"] != "Q-17":
        raise ValueError("wrong quote")
    return int(row["total_pence"])


def verify(label, revision, out):
    src = out / label
    src.mkdir()
    archive = subprocess.check_output(["git", "archive", "--format=zip",
                                       revision + ":hotfix/exporter"])
    with ZipFile(io.BytesIO(archive)) as files:
        files.extractall(src)
    package = out / f"quote-export-{label}.pyz"
    zipapp.create_archive(src, package)
    raw = subprocess.check_output([sys.executable, str(package), "Q-17", "3", "1250"],
                                  text=True, cwd=out)
    (out / f"{label}.csv").write_text(raw)
    row, = csv.DictReader(io.StringIO(raw))
    correct = int(row["total_pence"]) == 3750
    try:
        import_legacy(raw)
        importer = "accepted"
    except ValueError as error:
        importer = str(error)
    accepted = importer == "accepted"
    verdict = "PASS" if correct and accepted else "BLOCK"
    report = (f"### {label} — {verdict}\n\nSource: `{revision}`  \n"
              f"Package SHA-256: `{hashlib.sha256(package.read_bytes()).hexdigest()}`\n\n"
              f"```csv\n{raw.rstrip()}\n```\n\n"
              f"Expected total: 3750 pence. Legacy importer: {importer}.\n")
    return (correct, accepted), report


def main():
    revisions = Path(__file__).with_name("revisions.tsv").read_text().splitlines()
    expected = {"1.4.0": (False, True), "main": (True, False), "1.4.1": (True, True)}
    reports = ["## Three units at 1250 pence each"]
    out = Path(sys.argv[1]).resolve()
    out.mkdir(exist_ok=True)
    for line in revisions:
        label, revision = line.split()
        observed, report = verify(label, revision, out)
        print(report, flush=True)
        reports.append(report)
        if observed != expected.pop(label):
            raise RuntimeError(f"Unexpected gate result for {label}: {observed}")
    if expected:
        raise RuntimeError(f"Missing packages: {list(expected)}")
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            print("\n".join(reports), file=summary)


if __name__ == "__main__":
    main()
