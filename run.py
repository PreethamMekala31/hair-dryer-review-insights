"""Run the whole pipeline: python run.py"""
import subprocess
import sys
from pathlib import Path

STEPS = ["clean", "tag_rules", "tools", "make_labeler", "evaluate", "analyze"]

if __name__ == "__main__":
    for step in STEPS:
        print(f"\n== {step}")
        subprocess.run([sys.executable, str(Path(__file__).parent / "src" / f"{step}.py")], check=True)
