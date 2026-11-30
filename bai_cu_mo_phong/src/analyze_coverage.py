#!/usr/bin/env python3
"""Detect exact/near duplicate images and prepare evidence for track D.

The script deliberately does not decide whether a candidate pair is truly a
near duplicate. It writes candidates for a human reviewer, because pairs.csv
requires a visual judgement in addition to the algorithmic grouping result.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

from PIL import Image, UnidentifiedImageError


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}


@dataclass(frozen=True)
class ImageRecord:
    sample_id: str
    relative_path: str
    sha256: str
    dhash: str
    width: int
    height: int


class UnionFind:
    def __init__(self, items: Iterable[str]) -> None:
        self.parent = {item: item for item in items}

    def find(self, item: str) -> str:
        parent = self.parent[item]
        if parent != item:
            self.parent[item] = self.find(parent)
        return self.parent[item]

    def union(self, left: str, right: str) -> None:
        a, b = self.find(left), self.find(right)
        if a != b:
            self.parent[max(a, b)] = min(a, b)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def difference_hash(image: Image.Image, hash_size: int = 8) -> int:
    """Return a 64-bit dHash robust to resizing and light compression."""
    gray = image.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    pixels = [
        gray.getpixel((col, row))
        for row in range(hash_size)
        for col in range(hash_size + 1)
    ]
    value = 0
    for row in range(hash_size):
        offset = row * (hash_size + 1)
        for col in range(hash_size):
            value = (value << 1) | (pixels[offset + col] > pixels[offset + col + 1])
    return value


def scan_images(root: Path) -> tuple[list[ImageRecord], list[dict[str, str]]]:
    records: list[ImageRecord] = []
    failures: list[dict[str, str]] = []
    paths = sorted(
        path for path in root.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )
    for index, path in enumerate(paths, start=1):
        sample_id = f"img-{index:06d}"
        try:
            with Image.open(path) as image:
                image.load()
                width, height = image.size
                dhash = difference_hash(image)
            records.append(
                ImageRecord(
                    sample_id=sample_id,
                    relative_path=path.relative_to(root).as_posix(),
                    sha256=sha256_file(path),
                    dhash=f"{dhash:016x}",
                    width=width,
                    height=height,
                )
            )
        except (OSError, UnidentifiedImageError, ValueError) as error:
            failures.append({"relative_path": path.relative_to(root).as_posix(), "error": str(error)})
    return records, failures


def hamming(left: str, right: str) -> int:
    return (int(left, 16) ^ int(right, 16)).bit_count()


def find_candidates(
    records: list[ImageRecord], threshold: int
) -> tuple[list[dict[str, object]], UnionFind]:
    groups = UnionFind(record.sample_id for record in records)
    pairs: list[dict[str, object]] = []
    for index, left in enumerate(records):
        for right in records[index + 1:]:
            exact = left.sha256 == right.sha256
            distance = hamming(left.dhash, right.dhash)
            if exact or distance <= threshold:
                groups.union(left.sample_id, right.sample_id)
                pairs.append(
                    {
                        "left_id": left.sample_id,
                        "right_id": right.sample_id,
                        "exact_duplicate": str(exact).lower(),
                        "dhash_distance": distance,
                        "grouped": "true",
                        "near_duplicate": "",
                        "reference": "",
                    }
                )
    return pairs, groups


def read_metadata(path: Path | None) -> dict[str, tuple[str, str]]:
    if path is None:
        return {}
    result: dict[str, tuple[str, str]] = {}
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {"relative_path", "cell_id", "scene_id"}
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Metadata thiếu cột: {', '.join(sorted(missing))}")
        for row in reader:
            result[row["relative_path"]] = (
                row["cell_id"] or "unknown",
                row["scene_id"] or "unknown",
            )
    return result


def read_quota(path: Path | None) -> dict[str, int]:
    if path is None:
        return {}
    result: dict[str, int] = {}
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not {"cell_id", "target"}.issubset(reader.fieldnames or []):
            raise ValueError("Quota thiếu cột cell_id hoặc target")
        for row in reader:
            target = int(row["target"])
            if target <= 0:
                raise ValueError(f"Quota của {row['cell_id']} phải là số nguyên dương")
            result[row["cell_id"]] = target
    return result


def write_csv(path: Path, fieldnames: list[str], rows: Iterable[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image_dir", type=Path, help="Thư mục ảnh cần phân tích")
    parser.add_argument("--output", type=Path, default=Path("analysis"))
    parser.add_argument("--metadata", type=Path, help="CSV: relative_path,cell_id,scene_id")
    parser.add_argument("--quota", type=Path, help="CSV: cell_id,target")
    parser.add_argument(
        "--dhash-threshold",
        type=int,
        default=5,
        help="Khoảng cách Hamming tối đa (0-64), mặc định 5",
    )
    args = parser.parse_args()
    if not args.image_dir.is_dir():
        parser.error(f"Không tìm thấy thư mục ảnh: {args.image_dir}")
    if not 0 <= args.dhash_threshold <= 64:
        parser.error("--dhash-threshold phải nằm trong [0, 64]")

    args.output.mkdir(parents=True, exist_ok=True)
    records, failures = scan_images(args.image_dir)
    metadata = read_metadata(args.metadata)
    quotas = read_quota(args.quota)
    pairs, union_find = find_candidates(records, args.dhash_threshold)

    members: dict[str, list[str]] = defaultdict(list)
    for record in records:
        members[union_find.find(record.sample_id)].append(record.sample_id)
    scene_by_sample: dict[str, str] = {}
    for number, root in enumerate(sorted(members), start=1):
        scene_id = f"scene-{number:06d}"
        for sample_id in members[root]:
            scene_by_sample[sample_id] = scene_id

    write_csv(
        args.output / "images.csv",
        ["sample_id", "relative_path", "sha256", "dhash", "width", "height"],
        (asdict(record) for record in records),
    )
    write_csv(
        args.output / "candidate_pairs.csv",
        [
            "left_id", "right_id", "exact_duplicate", "dhash_distance",
            "grouped", "near_duplicate", "reference",
        ],
        pairs,
    )
    write_csv(
        args.output / "groups.csv",
        ["sample_id", "estimated_scene_id", "group_size"],
        (
            {
                "sample_id": record.sample_id,
                "estimated_scene_id": scene_by_sample[record.sample_id],
                "group_size": len(members[union_find.find(record.sample_id)]),
            }
            for record in records
        ),
    )

    observations = []
    cell_scenes: dict[str, set[str]] = defaultdict(set)
    for record in records:
        cell_id, verified_scene = metadata.get(record.relative_path, ("unknown", "unknown"))
        scene_id = verified_scene if verified_scene != "unknown" else scene_by_sample[record.sample_id]
        observations.append({"sample_id": record.sample_id, "cell_id": cell_id, "scene_id": scene_id})
        cell_scenes[cell_id].add(scene_id)
    write_csv(
        args.output / "observations.csv",
        ["sample_id", "cell_id", "scene_id"],
        observations,
    )
    write_csv(
        args.output / "failures.csv",
        ["relative_path", "error"],
        failures,
    )

    coverage_rows = []
    for cell_id in sorted(set(quotas) | set(cell_scenes)):
        observed = len(cell_scenes.get(cell_id, set()))
        target = quotas.get(cell_id)
        coverage_rows.append(
            {
                "cell_id": cell_id,
                "target_scenes": "" if target is None else target,
                "observed_scenes": observed,
                "missing_scenes": "" if target is None else max(target - observed, 0),
                "coverage_rate": "" if target is None else f"{min(observed / target, 1):.4f}",
            }
        )
    write_csv(
        args.output / "coverage.csv",
        ["cell_id", "target_scenes", "observed_scenes", "missing_scenes", "coverage_rate"],
        coverage_rows,
    )

    exact_duplicate_files = sum(count - 1 for count in Counter(r.sha256 for r in records).values())
    all_scenes_verified = bool(records) and all(
        metadata.get(record.relative_path, ("unknown", "unknown"))[1] != "unknown"
        for record in records
    )
    summary = {
        "image_dir": str(args.image_dir.resolve()),
        "images_read": len(records),
        "images_failed": len(failures),
        "exact_duplicate_files": exact_duplicate_files,
        "candidate_pairs": len(pairs),
        "estimated_scenes": len(members),
        "estimated_redundant_images": len(records) - len(members),
        "dhash_threshold": args.dhash_threshold,
        "scene_basis": "verified" if all_scenes_verified else "estimate",
        "unique_scenes_by_cell": {key: len(value) for key, value in sorted(cell_scenes.items())},
        "total_target_scenes_in_cells": sum(quotas.values()) if quotas else None,
        "total_missing_scenes_in_cells": sum(
            max(target - len(cell_scenes.get(cell_id, set())), 0)
            for cell_id, target in quotas.items()
        ) if quotas else None,
        "warning": "candidate_pairs.csv phải được kiểm bằng mắt trước khi chép sang evidence/pairs.csv",
    }
    (args.output / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

