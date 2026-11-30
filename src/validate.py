"""Kiểm tra gói nộp: schema mẫu, khóa ngoại, miền giá trị, số liệu README. Thoát khác 0 nếu lỗi."""
import csv
import hashlib
import json
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[1]
E = R / "evidence"
err, warn = [], []


def ok(c, m):
    if not c:
        err.append(m)


def rd(p):
    with open(p, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


HEAD = {
    R / "data_manifest.csv": "sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id",
    E / "observations.csv": "sample_id,cell_id,scene_id",
    E / "pairs.csv": "left_id,right_id,grouped,near_duplicate,reference",
    E / "quota.csv": "cell_id,target"}
T = {}
for p, h in HEAD.items():
    f, T[p.name] = rd(p)
    ok(f == h.split(","), f"tiêu đề sai: {p.name}")
man = {r["sample_id"]: r for r in T["data_manifest.csv"]}
ok(len(man) == len(T["data_manifest.csv"]), "sample_id trùng")
for r in man.values():
    ok(r["rights_status"] in ("allowed", "review", "blocked"), "rights_status")
    ok(r["share_allowed"] in ("yes", "no", "review"), "share_allowed")
    ok(r["role"] in ("train", "dev", "pool", "test", "excluded"), "role")
    ok(r["rights_status"] == "allowed" or r["role"] == "excluded", f"chưa rõ quyền mà không loại: {r['sample_id']}")
g = {k: {r["group_id"] for r in man.values() if r["role"] == k} for k in ("dev", "pool", "test")}
ok(not (g["dev"] & g["pool"] or g["test"] & (g["dev"] | g["pool"])), "cảnh rò rỉ giữa các tập")
cells = [r["cell_id"] for r in T["quota.csv"]]
ok(len(cells) == len(set(cells)) and all(int(r["target"]) > 0 for r in T["quota.csv"]), "quota")
seen = set()
for r in T["observations.csv"]:
    ok(r["sample_id"] in man and man[r["sample_id"]]["role"] == "pool", "obs không thuộc pool")
    ok(r["cell_id"] in cells + ["unknown"], "cell lạ")
    ok(r["scene_id"] in (man[r["sample_id"]]["group_id"], "unknown"), "scene_id lệch group_id")
    ok((r["sample_id"], r["cell_id"]) not in seen, "obs lặp")
    seen.add((r["sample_id"], r["cell_id"]))
sp = set()
for r in T["pairs.csv"]:
    ok(r["left_id"] in man and r["right_id"] in man and r["left_id"] != r["right_id"], "pair khóa ngoại")
    ok(r["grouped"] in ("true", "false") and r["near_duplicate"] in ("true", "false"), "pair cờ")
    k = frozenset((r["left_id"], r["right_id"]))
    ok(k not in sp, "pair lặp")
    sp.add(k)
    ok((R / r["reference"].split("#")[0]).exists(), "reference thiếu")
s = json.load(open(R / "submission.json", encoding="utf-8"))
ok(s["schema"] == "day16-codex-v1" and s["track"] == "D", "schema/track")
for k in ("pool", "split_rule", "verification_rule", "grouping_rule", "coverage_axes"):
    ok(bool(s["protocol"][k]), f"protocol.{k} trống")
if not s["group_id"]:
    warn.append("submission.json: group_id còn trống, nhóm phải điền")
if "[ĐIỀN" in (R / "README.md").read_text(encoding="utf-8"):
    warn.append("README còn mục [ĐIỀN ...] dành cho nhóm")
import re
for m in re.findall(r"\]\(((?!http)[^)#]+)", (R / "README.md").read_text(encoding="utf-8")):
    ok((R / m).exists(), "README liên kết hỏng: " + m)
LOCK = "0e1ebc003a43e482fae6c8cb78b1d8351455d4d90769ed745703273fcbbdb43f"
ok(hashlib.sha256((E / "details/PROTOCOL_LOCKED.md").read_bytes()).hexdigest() == LOCK, "PROTOCOL đã bị sửa sau khi khóa")
# tính lại độc lập từ CSV và đối chiếu results.json
res = json.load(open(E / "details/results.json", encoding="utf-8"))
miss = 0
for c in cells:
    n = len({r["scene_id"] for r in T["observations.csv"] if r["cell_id"] == c and r["scene_id"] != "unknown"})
    miss += max(0, int(next(q["target"] for q in T["quota.csv"] if q["cell_id"] == c)) - n)
ok(miss == res["missing_total_scene_slots"], "tổng thiếu lệch results.json")
fm = sum(r["grouped"] == "true" and r["near_duplicate"] == "false" for r in T["pairs.csv"])
ok(fm == res["near_duplicate_strict"][res["chosen_on_dev"]]["pool_grouped"]["fp"], "số gộp sai lệch")
n_raw = 0
for r in rd(R / "data/controlled/truth.csv")[1]:  # bộ kiểm soát luôn có sẵn
    h = "sha256:" + hashlib.sha256((R / "data/controlled/images" / r["file"]).read_bytes()).hexdigest()
    ok(man[r["sample_id"]]["checksum"] == h and man[r["sample_id"]]["group_id"] == r["scene_id"], "bộ kiểm soát " + r["sample_id"])
    n_raw += 1
for r in (x for x in man.values() if x["role"] != "test"):  # nếu có ảnh gốc thì kiểm checksum
    day = r["source_item_id"].split("/")
    p = R / "data/raw/kitti" / day[0].replace("_sync", "") / day[-1]
    if p.exists():
        n_raw += 1
        ok("sha256:" + hashlib.sha256(p.read_bytes()).hexdigest() == r["checksum"], "checksum " + r["sample_id"])
print(f"manifest={len(man)} obs={len(T['observations.csv'])} pairs={len(sp)} gộp_sai={fm} thiếu={miss} checksum_đã_kiểm={n_raw}")
for m in warn:
    print("CẢNH BÁO:", m)
for m in sorted(set(err)):
    print("LỖI:", m)
print("KẾT QUẢ:", "FAIL" if err else "PASS")
sys.exit(bool(err))
