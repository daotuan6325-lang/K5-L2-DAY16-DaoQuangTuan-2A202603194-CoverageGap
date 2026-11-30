"""Tải đúng 10 khung liên tiếp (nhịp 0,5 s) + GPS của 20 chuyến KITTI raw, qua HTTP Range.
Khung bắt đầu: lấy ngẫu nhiên bằng seed 16, chốt trước khi xem ảnh."""
import random, json, hashlib, pathlib
from httpzip import open_zip
ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://s3.eu-central-1.amazonaws.com/avg-kitti/raw_data/"
# chuyến -> (vai trò, ghi chú tạm KHÔNG dùng trong phân tích; bối cảnh gán bằng mắt ở 05_analyze.py)
DRIVES = {
 "2011_09_26_drive_0001": ("pool","city"), "2011_09_26_drive_0002": ("pool","city"),
 "2011_09_26_drive_0005": ("pool","city"), "2011_09_26_drive_0017": ("pool","city"),
 "2011_09_26_drive_0018": ("pool","city"), "2011_09_26_drive_0057": ("pool","city"),
 "2011_09_26_drive_0060": ("pool","city"), "2011_09_26_drive_0015": ("pool","road"),
 "2011_09_26_drive_0027": ("pool","road"), "2011_09_26_drive_0070": ("pool","road"),
 "2011_09_26_drive_0019": ("pool","residential"), "2011_09_26_drive_0035": ("pool","residential"),
 "2011_09_26_drive_0064": ("pool","residential"), "2011_09_28_drive_0016": ("pool","campus"),
 "2011_09_28_drive_0034": ("pool","campus"),
 "2011_09_26_drive_0052": ("dev","road"), "2011_09_26_drive_0079": ("dev","residential"),
 "2011_09_28_drive_0002": ("dev","city"), "2011_09_29_drive_0026": ("dev","city"),
 "2011_09_28_drive_0045": ("dev","campus"),
}
N, STEP, SEED = 10, 5, 16
rng = random.Random(SEED); rows = []
for d, (role, env) in DRIVES.items():
    z = open_zip(f"{BASE}{d}/{d}_sync.zip")
    day = d[:10]; pre = f"{day}/{d}_sync/"
    frames = sorted(x for x in z.namelist() if x.startswith(pre + "image_02/data/") and x.endswith(".png"))
    step = min(STEP, (len(frames) - 1) // (N - 1))
    start = rng.randint(0, len(frames) - 1 - step * (N - 1))
    ts = z.read(pre + "image_02/timestamps.txt").decode().splitlines()
    for k in range(N):
        src = frames[start + k * step]; idx = int(src[-14:-4])
        f = ROOT / "data/raw/kitti" / d / f"{idx:010d}.png"; f.parent.mkdir(parents=True, exist_ok=True)
        if not f.exists(): f.write_bytes(z.read(src))
        ox = z.read(f"{pre}oxts/data/{idx:010d}.txt").decode().split()
        pos = frames.index(src)
        rows.append(dict(sample_id=f"k-{day[5:].replace('_','')}-{d[-4:]}-{idx:04d}", drive=d, role=role, env=env,
            idx=idx, step=step, n_frames=len(frames), time=ts[pos], lat=float(ox[0]), lon=float(ox[1]), yaw=float(ox[5]),
            speed=(float(ox[6])**2+float(ox[7])**2)**.5, path=str(f.relative_to(ROOT)).replace("\\","/"),
            source_item_id=f"{d}_sync/image_02/data/{idx:010d}.png", sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    print(d, len(frames), "start", start, "step", step, flush=True)
(ROOT/"data/cache/index.json").write_text(json.dumps(rows, indent=1), encoding="utf8")
print("DONE", len(rows))
