"""Phép thử có kiểm soát: 9 ảnh mô phỏng đã biết đáp án, dùng NGƯỠNG ĐÃ KHÓA (không chỉnh lại)."""
import csv
import hashlib
import itertools
import json
import pathlib

import imagehash
import numpy as np
from PIL import Image

R = pathlib.Path(__file__).resolve().parents[1]
C = R / "data/controlled"
rows = list(csv.DictReader(open(C / "truth.csv", encoding="utf-8")))
im = [Image.open(C / "images" / r["file"]).convert("RGB") for r in rows]
sha = [hashlib.sha256((C / "images" / r["file"]).read_bytes()).hexdigest() for r in rows]
ph = np.array([imagehash.phash(x).hash.flatten() for x in im])
dh = np.array([imagehash.dhash(x).hash.flatten() for x in im])
cache = R / "data/cache/controlled_dino.npy"
if not cache.exists():
    import torch
    from transformers import AutoImageProcessor, AutoModel
    pr = AutoImageProcessor.from_pretrained("facebook/dinov2-small", use_fast=False)
    m = AutoModel.from_pretrained("facebook/dinov2-small").eval()
    e = []
    with torch.no_grad():
        for x in im:
            t = pr(images=x.resize((448, 224), Image.BICUBIC), do_resize=False, do_center_crop=False, return_tensors="pt")
            e.append(torch.nn.functional.normalize(m(**t).last_hidden_state[:, 0], dim=1)[0].numpy())
    np.save(cache, np.array(e))
E = np.load(cache)
lock = json.load(open(R / "evidence/details/results.json", encoding="utf-8"))["near_duplicate_strict"]
tp_, td = lock["phash"]["threshold"], lock["dinov2"]["threshold"]
METHODS = {"sha256": lambda i, j: sha[i] == sha[j],
           "dhash<=5": lambda i, j: (dh[i] != dh[j]).sum() <= 5,
           f"phash<={tp_:g}": lambda i, j: (ph[i] != ph[j]).sum() <= tp_,
           f"dinov2>={td:g}": lambda i, j: E[i] @ E[j] >= td}
out, bad = [], []
for n, f in METHODS.items():
    c = dict(tp=0, fp=0, fn=0, tn=0)
    for i, j in itertools.combinations(range(len(rows)), 2):
        t, p = rows[i]["scene_id"] == rows[j]["scene_id"], bool(f(i, j))
        k = ("t" if t == p else "f") + ("p" if p else "n")
        c[k] += 1
        if t != p:
            bad.append([n, k, rows[i]["sample_id"], rows[j]["sample_id"], rows[j]["transformation"]])
    out.append([n, *c.values()])
for name, head, data in (("controlled_test.csv", "method,tp,fp,fn,tn", out),
                         ("controlled_errors.csv", "method,type,left_id,right_id,right_transformation", bad)):
    with open(R / "evidence/details" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(head.split(","))
        w.writerows(data)
for r in out + bad:
    print(r)
