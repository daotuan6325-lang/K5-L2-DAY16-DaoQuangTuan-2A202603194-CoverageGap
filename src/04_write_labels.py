"""Nhãn bằng mắt, ghi trước khi xem điểm thuật toán. strict = định nghĩa chính (PROTOCOL mục 5).
loose = chỉ cần cùng điểm nhìn/nền (phân tích độ nhạy)."""
import csv
import json
import pathlib

R = pathlib.Path(__file__).resolve().parents[1]
P = json.load(open(R / "data/cache/pairs_to_review.json"))
STRICT = {"dev": [2, 3, 4, 5, 7, 8, 9, 10, 15, 17, 18, 20, 31, 37, 39, 40, 42],
          "pool": [3, 5, 11, 19, 28, 32, 34, 40, 45, 49]}
LOOSE_ADD = {"dev": [6, 11, 19, 21, 26, 30, 33, 34, 36, 44],
             "pool": [1, 2, 4, 6, 12, 15, 16, 20, 23, 24, 27, 29, 30, 31, 36, 37, 43, 47, 48, 50,
                      51, 52, 53, 54, 55, 56, 58, 59, 60]}
with open(R / "evidence/details/pair_labels.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["pid", "role", "left_id", "right_id", "near_duplicate_strict", "near_duplicate_loose"])
    for role in P:
        for k, p in enumerate(P[role], 1):
            s = k in STRICT[role]
            l = s or k in LOOSE_ADD[role]
            w.writerow([p["pid"], role, p["left"], p["right"], str(s).lower(), str(l).lower()])
