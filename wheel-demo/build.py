"""Build the quote policy twice, varying only the source of its packaged timestamp."""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
epoch = int(subprocess.check_output(["git", "show", "-s", "--format=%ct", "HEAD"], cwd=root))
for mode in ("clock", "fixed"):
    with tempfile.TemporaryDirectory() as directory:
        project = Path(directory)
        package = project / "quote_policy"
        package.mkdir()
        shutil.copyfile(root / "workflow.py", package / "__init__.py")
        stamp = int(time.time()) if mode == "clock" else epoch
        (package / "_build.py").write_text(f"BUILD_EPOCH = {stamp}\n")
        (project / "pyproject.toml").write_text(
            '[build-system]\nrequires=["setuptools==75.8.0", "wheel==0.45.1"]\n'
            'build-backend="setuptools.build_meta"\n[project]\n'
            'name="quote-policy-demo"\nversion="1.0.0"\n'
        )
        output = root / "dist" / mode
        output.mkdir(parents=True, exist_ok=True)
        # Control ZIP timestamps in BOTH cases to isolate the packaged clock value.
        subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-index",
                        "--no-build-isolation", "--no-deps", "--no-cache-dir",
                        "--wheel-dir", str(output), "."], cwd=project,
                       env={**os.environ, "SOURCE_DATE_EPOCH": str(epoch)}, check=True)
        wheel, = output.glob("*.whl")
        subprocess.run([sys.executable, "-c",
                        "import sys; sys.path.insert(0, sys.argv[1]); "
                        "from quote_policy import Quote, review_acceptance as review; "
                        "q=Quote(2,100); assert review(q,q)=='Ready to book'; "
                        "assert review(q,Quote(1,100))=='Hold for office review'", str(wheel)],
                       cwd=project.parent, check=True)
