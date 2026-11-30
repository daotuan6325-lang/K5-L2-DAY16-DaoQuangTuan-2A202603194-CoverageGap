#!/usr/bin/env python3
"""Build a small, reproducible demo set from a 2x2 road-scene contact sheet."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from PIL import Image, ImageEnhance


SCENES = [
    ("day_clear", "scene-001", (0, 0)),
    ("day_rain", "scene-002", (1, 0)),
    ("night_clear", "scene-003", (0, 1)),
    ("night_rain", "scene-004", (1, 1)),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_sheet", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    if not args.source_sheet.is_file():
        parser.error(f"Không tìm thấy ảnh nguồn: {args.source_sheet}")

    images_dir = args.output_dir / "images"
    source_dir = args.output_dir / "source"
    images_dir.mkdir(parents=True, exist_ok=True)
    source_dir.mkdir(parents=True, exist_ok=True)
    saved_source = source_dir / "road_contact_sheet.png"
    if args.source_sheet.resolve() != saved_source.resolve():
        shutil.copy2(args.source_sheet, saved_source)

    with Image.open(args.source_sheet) as sheet:
        sheet = sheet.convert("RGB")
        panel_width, panel_height = sheet.width // 2, sheet.height // 2
        for label, scene_id, (column, row) in SCENES:
            left, top = column * panel_width, row * panel_height
            panel = sheet.crop((left, top, left + panel_width, top + panel_height))
            original = images_dir / f"{label}_{scene_id}_a.png"
            panel.save(original)

            if label == "day_clear":
                shutil.copy2(original, images_dir / f"{label}_{scene_id}_exact.png")
                panel.resize((panel_width // 2, panel_height // 2)).save(
                    images_dir / f"{label}_{scene_id}_resized.jpg", quality=88
                )
            elif label == "day_rain":
                ImageEnhance.Brightness(panel).enhance(0.94).save(
                    images_dir / f"{label}_{scene_id}_darker.jpg", quality=90
                )
            elif label == "night_clear":
                margin_x, margin_y = panel_width // 40, panel_height // 40
                panel.crop(
                    (margin_x, margin_y, panel_width - margin_x, panel_height - margin_y)
                ).resize((panel_width, panel_height)).save(
                    images_dir / f"{label}_{scene_id}_crop.jpg", quality=90
                )
            elif label == "night_rain":
                ImageEnhance.Contrast(panel).enhance(1.05).save(
                    images_dir / f"{label}_{scene_id}_contrast.jpg", quality=90
                )

    print(f"Đã tạo {len(list(images_dir.glob('*')))} ảnh tại {images_dir}")


if __name__ == "__main__":
    main()

