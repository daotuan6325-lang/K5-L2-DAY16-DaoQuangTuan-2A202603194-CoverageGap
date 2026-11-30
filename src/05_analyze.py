"""Chọn ngưỡng trên dev -> gộp pool -> ma trận độ phủ -> xuất CSV/JSON nộp bài."""
import csv
import itertools
import json
import math
import pathlib

import numpy as np

R = pathlib.Path(__file__).resolve().parents[1]
E = R / "evidence"
rows = json.load(open(R / "data/cache/index.json", encoding="utf8"))
ID = {r["sample_id"]: i for i, r in enumerate(rows)}
Z = np.load(R / "data/cache/features.npz")
assert list(Z["ids"]) == [r["sample_id"] for r in rows]
COS = Z["dino"] @ Z["dino"].T
HAM = (Z["phash"][:, None] != Z["phash"][None]).sum(-1)
SIM = {"phash": -HAM.astype(float), "dinov2": COS.astype(float)}
lab = list(csv.DictReader(open(E / "details/pair_labels.csv", encoding="utf-8")))
pool = [i for i, r in enumerate(rows) if r["role"] == "pool"]


def prf(y, p):
    tp = sum(a and b for a, b in zip(y, p))
    fp = sum(b and not a for a, b in zip(y, p))
    fn = sum(a and not b for a, b in zip(y, p))
    pr = tp / (tp + fp) if tp + fp else 0.0
    rc = tp / (tp + fn) if tp + fn else 0.0
    return dict(tp=int(tp), fp=int(fp), fn=int(fn), tn=int(len(y) - tp - fp - fn), precision=round(pr, 3),
                recall=round(rc, 3), f1=round(2 * pr * rc / (pr + rc), 3) if pr + rc else 0.0)


def get(role, key):
    return [(ID[r["left_id"]], ID[r["right_id"]], r[key] == "true") for r in lab if r["role"] == role]


def tune(sim, key):
    d = get("dev", key)
    y = [t for *_, t in d]
    s = [sim[i, j] for i, j, _ in d]
    best = None
    for t in sorted(set(s)):
        m = prf(y, [v >= t for v in s])
        if best is None or (m["f1"], m["precision"], t) > (best[1]["f1"], best[1]["precision"], best[0]):
            best = (t, m)
    return best


def components(sim, t):
    par = {i: i for i in pool}

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for i, j in itertools.combinations(pool, 2):
        if sim[i, j] >= t:
            par[f(i)] = f(j)
    return {i: f(i) for i in pool}


def dist(a, b):
    return 111320 * math.hypot(a["lat"] - b["lat"], (a["lon"] - b["lon"]) * math.cos(math.radians(49)))


# --- cảnh đã xác minh: mã chuyến chính thức, gộp thêm nếu GPS < 50 m
drives = list(dict.fromkeys(r["drive"] for r in rows))
by = {d: [r for r in rows if r["drive"] == d] for d in drives}
scene = {d: "S-" + d[5:10].replace("_", "") + "-" + d[-4:] for d in drives}
geo, merged = [], []
for a, b in itertools.combinations(drives, 2):
    m = min(dist(x, y) for x in by[a] for y in by[b])
    geo.append(dict(a=a, b=b, min_m=round(m, 1)))
    if m < 50:
        scene[b] = scene[a]
        merged.append([a, b, round(m, 1)])
truth = {i: scene[rows[i]["drive"]] for i in pool}
res = dict(n_pool=len(pool), n_dev=len(rows) - len(pool),
           exact_dupes_sha256=len(rows) - len({r["sha256"] for r in rows}),
           pool_drives=len({rows[i]["drive"] for i in pool}), pool_scenes_verified=len(set(truth.values())),
           merged_by_gps=merged,
           dev_pool_min_distance_m=min(g["min_m"] for g in geo if by[g["a"]][0]["role"] != by[g["b"]][0]["role"]),
           pairs_total={k: sum(r["role"] == k for r in lab) for k in ("dev", "pool")})
allp = list(itertools.combinations(pool, 2))
same_scene = [truth[i] == truth[j] for i, j in allp]
for key in ("near_duplicate_strict", "near_duplicate_loose"):
    res[key] = {}
    for n, s in SIM.items():
        t, dm = tune(s, key)
        c = components(s, t)
        d = get("pool", key)
        y = [x for *_, x in d]
        res[key][n] = dict(
            threshold=float(-t) if n == "phash" else round(float(t), 4), dev=dm,
            pool_direct=prf(y, [bool(s[i, j] >= t) for i, j, _ in d]),
            pool_grouped=prf(y, [c[i] == c[j] for i, j, _ in d]), pool_groups=len(set(c.values())),
            vs_verified_scene=prf(same_scene, [c[i] == c[j] for i, j in allp]),
            cross_drive_merges=sum(c[i] == c[j] and rows[i]["drive"] != rows[j]["drive"] for i, j in allp),
            cross_scene_merges=sum(c[i] == c[j] and truth[i] != truth[j] for i, j in allp))
S = res["near_duplicate_strict"]
algo = max(S, key=lambda n: (S[n]["dev"]["f1"], S[n]["dev"]["precision"]))  # chỉ nhìn dev
res["chosen_on_dev"] = algo
t, _ = tune(SIM[algo], "near_duplicate_strict")
comp = components(SIM[algo], t)

DO_THI = {"0001", "0002", "0005", "0017", "0018", "0057", "0060"}
DUONG = {"0015", "0027", "0070"}


def cell(r):
    """Nhãn mắt theo khung. 0019, 0034 và phần cuối 0035: không đủ căn cứ gán bối cảnh -> unknown."""
    day, n, k = r["drive"][5:10], r["drive"][-4:], r["idx"]
    if day == "09_28":
        return "khu_di_bo__nang" if n == "0016" else "unknown"
    if n in DO_THI:
        return "do_thi__nang"
    if n in DUONG:
        return "duong_truong__nang"
    if n == "0064" or (n == "0035" and k <= 48):
        return "dan_cu__nang"
    return "unknown"


cells = [f"{a}__{b}" for a in ("do_thi", "dan_cu", "duong_truong", "khu_di_bo") for b in ("nang", "diu", "dem")]
tab = []
for c in cells + ["unknown"]:
    ix = [i for i in pool if cell(rows[i]) == c]
    ns = len({truth[i] for i in ix})
    q = c != "unknown"
    tab.append(dict(cell=c, images=len(ix), near_dup_groups=len({comp[i] for i in ix}),
                    drives=len({rows[i]["drive"] for i in ix}), scenes=ns,
                    image_quota_ok=(len(ix) >= 10) if q else None, scene_target=2 if q else None,
                    missing_scenes=max(0, 2 - ns) if q else None))
core = tab[:-1]
res["coverage"] = tab
res["missing_total_scene_slots"] = sum(x["missing_scenes"] for x in core)
res["cells_ok_by_images"] = sum(x["image_quota_ok"] for x in core)
res["cells_ok_by_scenes"] = sum(x["missing_scenes"] == 0 for x in core)
res["sensitivity"] = {**{f"image>={q}": sum(x["images"] >= q for x in core) for q in (10, 20)},
                      **{f"scene>={q}": sum(x["scenes"] >= q for x in core) for q in (1, 2, 3)}}
pd_ = [d for d in drives if by[d][0]["role"] == "pool"]
gpd = {d: len({comp[ID[r["sample_id"]]] for r in by[d]}) for d in pd_}
st = [d for d in pd_ if dist(by[d][0], by[d][-1]) < 1]
res["groups_per_drive"] = gpd
res["stationary"] = dict(drives=len(st), images=10 * len(st), scenes=len({scene[d] for d in st}), list=st)


def w(p, head, data):
    with open(p, "w", newline="", encoding="utf-8") as f:
        x = csv.writer(f)
        x.writerow(head.split(","))
        x.writerows(data)


w(E / "quota.csv", "cell_id,target", [[c, 2] for c in cells])
w(E / "observations.csv", "sample_id,cell_id,scene_id", [[rows[i]["sample_id"], cell(rows[i]), truth[i]] for i in pool])
w(E / "pairs.csv", "left_id,right_id,grouped,near_duplicate,reference",
  [[r["left_id"], r["right_id"], str(comp[ID[r["left_id"]]] == comp[ID[r["right_id"]]]).lower(),
    r["near_duplicate_strict"], "evidence/details/pair_labels.csv#" + r["pid"]] for r in lab if r["role"] == "pool"])
w(E / "details/gps_scene_check.csv", "drive_a,drive_b,min_distance_m,merged",
  [[g["a"], g["b"], g["min_m"], str(g["min_m"] < 50).lower()] for g in sorted(geo, key=lambda g: g["min_m"])])
w(R / "data_manifest.csv",
  "sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,"
  "rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id",
  [[r["sample_id"], "KITTI Raw (synced+rectified) image_02", "https://registry.opendata.aws/kitti/",
    "s3://avg-kitti/raw_data (sync)", r["source_item_id"], "2026-11-30", "CC BY-NC-SA 3.0", "allowed",
    "lab hoc tap phi thuong mai", "2026-11-30", "Claude Code (AI) - nhom can xac nhan", "yes",
    "none", "sha256:" + r["sha256"], r["role"], scene[r["drive"]]] for r in rows]
  + [list(r.values()) for r in csv.DictReader(open(R / "data/controlled/manifest_rows.csv", encoding="utf-8"))])
json.dump(res, open(E / "details/results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({rows[i]["sample_id"]: rows[comp[i]]["sample_id"] for i in pool},
          open(E / "details/near_dup_groups.json", "w"), indent=0)
print(json.dumps(res, indent=1))
