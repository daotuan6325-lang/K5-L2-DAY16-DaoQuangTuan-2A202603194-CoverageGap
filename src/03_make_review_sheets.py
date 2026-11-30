"""Ảnh ghép để kiểm bằng mắt: (a) từng chuyến, (b) các cặp. Không hiện điểm số."""
import json, pathlib, random, numpy as np
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parents[1]
rows = json.load(open(R/"data/cache/index.json", encoding="utf8"))
Z = np.load(R/"data/cache/features.npz"); D = Z["dino"] @ Z["dino"].T
P = (Z["phash"][:, None] != Z["phash"][None]).sum(-1)
O = R/"data/review_sheets"; O.mkdir(exist_ok=True)
def th(i, w): return Image.open(R/rows[i]["path"]).convert("RGB").resize((w, round(w*375/1242)))
for k, d in enumerate(dict.fromkeys(r["drive"] for r in rows)):
    ix = [i for i, r in enumerate(rows) if r["drive"] == d]
    S = Image.new("RGB", (1240, 5*205), "white"); dr = ImageDraw.Draw(S)
    for j, i in enumerate(ix):
        x, y = (j % 2)*620, (j//2)*205
        S.paste(th(i, 615), (x, y+17)); dr.text((x+4, y+2), rows[i]["sample_id"], fill="black")
    S.save(O/f"drive_{k:02d}_{d}.jpg", quality=85)
rng = random.Random(16); pairs = {}
for role, quota in (("dev", (9, 18, 9, 9)), ("pool", (12, 24, 12, 12))):
    I = [i for i, r in enumerate(rows) if r["role"] == role]
    same, cross = [], []
    for a in range(len(I)):
        for b in range(a+1, len(I)):
            i, j = I[a], I[b]
            (same if rows[i]["drive"] == rows[j]["drive"] else cross).append((D[i, j], P[i, j], i, j))
    adj = [p for p in same if abs(rows[p[2]]["idx"]-rows[p[3]]["idx"]) <= rows[p[2]]["step"]]
    same_s = sorted(same, reverse=True); n = len(same_s)
    used = set(); out = []
    def take(c, q):
        c = [p for p in c if p[2:] not in used]
        for p in rng.sample(c, min(q, len(c))): used.add(p[2:]); out.append(p)
    take(adj, quota[0])
    for t in range(3): take(same_s[t*n//6:(t+1)*n//6], quota[1]//3)   # nửa giống nhất, 3 tầng
    take(same_s[n//2:], quota[2])
    take(sorted(cross, reverse=True)[:30], quota[3])                  # khác chuyến nhưng giống nhất
    rng.shuffle(out); pairs[role] = []
    for k, (_, _, i, j) in enumerate(out):
        pairs[role].append(dict(pid=f"{role}-{k+1:02d}", left=rows[i]["sample_id"], right=rows[j]["sample_id"]))
    for s in range(0, len(out), 5):
        S = Image.new("RGB", (1320, 5*216), "white"); dr = ImageDraw.Draw(S)
        for k, (_, _, i, j) in enumerate(out[s:s+5]):
            S.paste(th(i, 655), (0, k*216+15)); S.paste(th(j, 655), (660, k*216+15))
            dr.text((4, k*216+1), f"{role}-{s+k+1:02d}", fill="black")
        S.save(O/f"pairs_{role}_{s//5:02d}.jpg", quality=87)
json.dump(pairs, open(R/"data/cache/pairs_to_review.json", "w"), indent=1)
print({k: len(v) for k, v in pairs.items()})
