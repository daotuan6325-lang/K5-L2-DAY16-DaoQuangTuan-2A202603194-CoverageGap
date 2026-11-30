#!/usr/bin/env python3
"""Validate the required Track D submission files without changing them."""

from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_HEADERS = {
    "data_manifest.csv": [
        "sample_id", "source_name", "source_url", "source_version",
        "source_item_id", "access_date", "license_ref", "rights_status",
        "approved_use", "rights_checked_on", "rights_checked_by",
        "share_allowed", "transformations", "checksum", "role", "group_id",
    ],
    "evidence/observations.csv": ["sample_id", "cell_id", "scene_id"],
    "evidence/quota.csv": ["cell_id", "target"],
    "evidence/pairs.csv": [
        "left_id", "right_id", "grouped", "near_duplicate", "reference",
    ],
}


def read_csv(relative_path: str, errors: list[str]) -> list[dict[str, str]]:
    path = ROOT / relative_path
    if not path.exists():
        errors.append(f"Thiếu tệp {relative_path}")
        return []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        actual = reader.fieldnames or []
        if actual != EXPECTED_HEADERS[relative_path]:
            errors.append(
                f"Sai header {relative_path}: cần {EXPECTED_HEADERS[relative_path]}, nhận {actual}"
            )
        return list(reader)


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    submission_path = ROOT / "submission.json"
    try:
        submission = json.loads(submission_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        submission = {}
        errors.append(f"Không đọc được submission.json: {error}")

    if submission.get("schema") != "day16-codex-v1":
        errors.append("submission.json: schema phải là day16-codex-v1")
    if submission.get("track") != "D":
        errors.append("submission.json: track phải là D")
    if submission.get("status") not in {"draft", "partial", "completed"}:
        errors.append("submission.json: status không hợp lệ")
    if not submission.get("group_id"):
        warnings.append("Chưa điền mã nhóm trong submission.json")
    protocol = submission.get("protocol") or {}
    for key in ("pool", "split_rule", "verification_rule", "grouping_rule"):
        if not protocol.get(key):
            warnings.append(f"protocol.{key} đang trống")
    if not protocol.get("coverage_axes"):
        warnings.append("protocol.coverage_axes đang trống")

    manifest = read_csv("data_manifest.csv", errors)
    observations = read_csv("evidence/observations.csv", errors)
    quotas = read_csv("evidence/quota.csv", errors)
    pairs = read_csv("evidence/pairs.csv", errors)
    samples = {row.get("sample_id", "") for row in manifest}

    if not manifest:
        warnings.append("data_manifest.csv chưa có dữ liệu")
    if not observations:
        warnings.append("evidence/observations.csv chưa có dữ liệu")
    if not quotas:
        warnings.append("evidence/quota.csv chưa có dữ liệu")
    if not pairs:
        warnings.append("evidence/pairs.csv chưa có dữ liệu")

    duplicate_ids = len(manifest) - len(samples)
    if duplicate_ids:
        errors.append(f"Manifest có {duplicate_ids} sample_id bị lặp")
    for row_number, row in enumerate(observations, start=2):
        if row.get("sample_id") not in samples:
            errors.append(
                f"observations dòng {row_number}: sample_id không có trong manifest"
            )
        if not row.get("cell_id") or not row.get("scene_id"):
            errors.append(f"observations dòng {row_number}: cell_id/scene_id không được trống")
    for row_number, row in enumerate(pairs, start=2):
        if row.get("left_id") not in samples or row.get("right_id") not in samples:
            errors.append(f"pairs dòng {row_number}: ID không có trong manifest")
        if row.get("grouped") not in {"true", "false"}:
            errors.append(f"pairs dòng {row_number}: grouped phải là true/false")
        if row.get("near_duplicate") not in {"true", "false"}:
            errors.append(f"pairs dòng {row_number}: near_duplicate phải là true/false")
    for row_number, row in enumerate(quotas, start=2):
        try:
            if int(row.get("target", "")) <= 0:
                raise ValueError
        except ValueError:
            errors.append(f"quota dòng {row_number}: target phải là số nguyên dương")

    report = {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "counts": {
            "manifest_samples": len(manifest),
            "observations": len(observations),
            "quota_cells": len(quotas),
            "reviewed_pairs": len(pairs),
        },
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

