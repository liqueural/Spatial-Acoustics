"""Run all 10 demos sequentially."""
import subprocess
import sys
import os

demo_dir = os.path.dirname(os.path.abspath(__file__))

for i in range(1, 11):
    script = os.path.join(demo_dir, f"demo{i}", "simulate.py")
    print(f"\n{'='*60}")
    print(f"Running demo{i}...")
    print(f"{'='*60}")
    result = subprocess.run([sys.executable, script], cwd=os.path.dirname(script))
    if result.returncode != 0:
        print(f"  demo{i} FAILED with code {result.returncode}")
    else:
        print(f"  demo{i} OK")
