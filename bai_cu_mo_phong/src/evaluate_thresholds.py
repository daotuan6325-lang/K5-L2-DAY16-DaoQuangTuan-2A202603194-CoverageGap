#!/usr/bin/env python3
"""Evaluate dHash thresholds against verified scene IDs."""

from __future__ import annotations

import argparse
import csv
from itertools import combinations
from pathlib import Path


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def hamming(left: str, right: str) -> int:
    return (int(left, 16) ^ int(right, 16)).bit_count()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images_csv", type=Path)
    parser.add_argument("metadata_csv", type=Path)
    parser.add_argument("--thresholds", type=int, nargs="+", default=[3, 5, 8])
    parser.add_argument("--output", type=Path, default=Path("threshold_metrics.csv"))
    args = parser.parse_args()

    images = read_rows(args.images_csv)
    metadata = {row["relative_path"]: row["scene_id"] for row in read_rows(args.metadata_csv)}
    missing = [row["relative_path"] for row in images if row["relative_path"] not in metadata]
    if missing:
        parser.error(f"Metadata thiếu {len(missing)} ảnh")

    results = []
    for threshold in args.thresholds:
        tp = fp = fn = tn = 0
        for left, right in combinations(images, 2):
            same_scene = metadata[left["relative_path"]] == metadata[right["relative_path"]]
            predicted = (
                left["sha256"] == right["sha256"]
                or hamming(left["dhash"], right["dhash"]) <= threshold
            )
            if predicted and same_scene:
                tp += 1
            elif predicted and not same_scene:
                fp += 1
            elif not predicted and same_scene:
                fn += 1
            else:
                tn += 1
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        results.append(
            {
                "threshold": threshold,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "tn": tn,
                "precision": f"{precision:.4f}",
                "recall": f"{recall:.4f}",
                "f1": f"{f1:.4f}",
            }
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["threshold", "tp", "fp", "fn", "tn", "precision", "recall", "f1"],
        )
        writer.writeheader()
        writer.writerows(results)
    print(f"Đã ghi {len(results)} cấu hình vào {args.output}")


if __name__ == "__main__":
    main()

