"""pHash + DINOv2-small CLS cho mọi ảnh; CPU."""
import json, pathlib, numpy as np, torch, imagehash
from PIL import Image
from transformers import AutoImageProcessor, AutoModel
R = pathlib.Path(__file__).resolve().parents[1]
rows = json.load(open(R/"data/cache/index.json", encoding="utf8"))
proc = AutoImageProcessor.from_pretrained("facebook/dinov2-small", use_fast=False)
m = AutoModel.from_pretrained("facebook/dinov2-small").eval()
ph, em = [], []
with torch.no_grad():
    for r in rows:
        im = Image.open(R/r["path"]).convert("RGB")
        ph.append(imagehash.phash(im).hash.flatten())
        # giữ toàn cảnh 1242x375: ép về 448x224, không cắt giữa
        x = proc(images=im.resize((448, 224), Image.BICUBIC), do_resize=False, do_center_crop=False, return_tensors="pt")
        e = m(**x).last_hidden_state[:, 0]
        em.append(torch.nn.functional.normalize(e, dim=1)[0].numpy())
np.savez(R/"data/cache/features.npz", ids=[r["sample_id"] for r in rows], phash=np.array(ph), dino=np.array(em))
print("DONE", len(rows), "ảnh; trùng SHA:", len(rows) - len({r["sha256"] for r in rows}))
