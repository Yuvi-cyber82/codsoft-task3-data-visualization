"""Run the whole Task 3 pipeline in one command:  python run_all.py"""
import subprocess, sys
from pathlib import Path

STEPS = [
    ("Building the dataset",      "src/generate_dataset.py"),
    ("Drawing the static charts", "src/visualizations.py"),
    ("Building the dashboard",    "src/dashboard.py"),
]
root = Path(__file__).resolve().parent
for i, (label, script) in enumerate(STEPS, 1):
    print(f"\n[{i}/{len(STEPS)}] {label}\n" + "-" * 52)
    if subprocess.run([sys.executable, str(root / script)]).returncode:
        sys.exit(f"Failed at: {script}")
print("\nAll done. Open dashboard.html in a browser.")
