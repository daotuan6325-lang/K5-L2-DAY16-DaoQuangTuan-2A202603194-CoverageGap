"""Ảnh minh họa thu nhỏ (rộng 420 px, không đọc được biển số) kèm nguồn."""
import csv
import json
import pathlib

from PIL import Image, ImageDraw, ImageFont

R = pathlib.Path(__file__).resolve().parents[1]
rows = {r["sample_id"]: r for r in json.load(open(R / "data/cache/index.json", encoding="utf8"))}
lab = {r["pid"]: r for r in csv.DictReader(open(R / "evidence/details/pair_labels.csv", encoding="utf-8"))}
grp = json.load(open(R / "evidence/details/near_dup_groups.json"))
try:
    F = ImageFont.truetype("arial.ttf", 15)
except OSError:
    F = ImageFont.load_default()
O = R / "evidence/figures"
O.mkdir(exist_ok=True)
W, H = 420, 127
CREDIT = "Nguồn: KITTI Raw (Geiger et al.), CC BY-NC-SA 3.0, đã thu nhỏ và ghép"


def th(s):
    return Image.open(R / rows[s]["path"]).convert("RGB").resize((W, H), Image.LANCZOS)


def sheet(name, items):
    S = Image.new("RGB", (2 * W + 10, len(items) * (H + 26) + 24), "white")
    d = ImageDraw.Draw(S)
    for k, (pid, note) in enumerate(items):
        p = lab[pid]
        g = grp[p["left_id"]] == grp[p["right_id"]]
        y = k * (H + 26)
        d.text((4, y + 4), f"{pid} | gộp={'có' if g else 'không'} | gần trùng={'có' if p['near_duplicate_strict'] == 'true' else 'không'} | {note}",
               fill="black", font=F)
        S.paste(th(p["left_id"]), (0, y + 26))
        S.paste(th(p["right_id"]), (W + 10, y + 26))
    d.text((4, S.height - 20), CREDIT, fill=(90, 90, 90), font=F)
    S.save(O / name, quality=90)


fp, fn, tp = [], [], []
for pid, p in lab.items():
    if p["role"] != "pool":
        continue
    g = grp[p["left_id"]] == grp[p["right_id"]]
    t = p["near_duplicate_strict"] == "true"
    (tp if g and t else fp if g else fn if t else []).append(pid)
print("TP", tp, "\nFP", fp, "\nFN", fn)
sheet("cap_gop_dung.jpg", [(p, "đúng") for p in tp[:3]])
sheet("cap_gop_sai.jpg", [(p, "gộp sai") for p in ("pool-12", "pool-30", "pool-38", "pool-08") if p in fp])
sheet("cap_bo_sot.jpg", [(p, "bỏ sót") for p in fn[:3]])
S = Image.new("RGB", (2 * W + 10, H + 50), "white")
d = ImageDraw.Draw(S)
a, b = "k-0926-0017-0081", "k-0926-0018-0151"
d.text((4, 4), f"{a} và {b}: hai mã chuyến, GPS cách 0,1 m, 31 giây -> cùng cảnh", fill="black", font=F)
S.paste(th(a), (0, 26))
S.paste(th(b), (W + 10, 26))
d.text((4, H + 30), CREDIT, fill=(90, 90, 90), font=F)
S.save(O / "hai_chuyen_cung_giao_lo.jpg", quality=90)
