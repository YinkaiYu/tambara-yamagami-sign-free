"""Build the two standalone solvers next to their sources (or in --out-dir)."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
SOLVERS = ("ty_projected_sse", "ty_fullspace_sse")


def build(out_dir=HERE, cxx=None):
    compiler = shutil.which(cxx or os.environ.get("CXX", "g++"))
    if not compiler:
        raise SystemExit("Set CXX to a g++ executable or install g++ on PATH.")
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    result = {}
    for name in SOLVERS:
        exe = out_dir / (name + (".exe" if os.name == "nt" else ""))
        subprocess.run([compiler, "-O3", "-std=c++17", str(HERE / f"{name}.cpp"),
                        "-o", str(exe)], check=True)
        result[name] = exe
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=HERE)
    parser.add_argument("--cxx", help="compiler executable (default CXX or g++)")
    for binary in build(**vars(parser.parse_args())).values():
        print(binary)

