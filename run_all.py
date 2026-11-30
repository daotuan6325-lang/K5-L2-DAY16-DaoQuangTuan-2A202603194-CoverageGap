"""Chạy lại bài. Mặc định dùng cache đã nộp (vài giây). --full: tải KITTI và tính lại từ đầu."""
import os
import pathlib
import subprocess
import sys

R = pathlib.Path(__file__).resolve().parent
full = ["01_fetch_kitti", "02_features", "03_make_review_sheets"] if "--full" in sys.argv else []
steps = full + ["04_write_labels", "05_analyze", "07_controlled_test"]
if (R / "data/raw/kitti").exists() or full:
    steps.append("06_figures")
for s in steps + ["validate"]:
    print(f"== {s}", flush=True)
    quiet = subprocess.DEVNULL if s == "05_analyze" else None
    subprocess.run([sys.executable, str(R / "src" / f"{s}.py")], check=True, stdout=quiet, cwd=R,
                   env={**os.environ, "PYTHONUTF8": "1"})
