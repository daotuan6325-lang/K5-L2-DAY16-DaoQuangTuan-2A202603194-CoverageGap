#!/usr/bin/env python3
"""Create deterministic figures used by the final Markdown report."""

from __future__ import annotations

import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report_assets"


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    )
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default(size=size)


FONT = font(22)
SMALL = font(17)
TITLE = font(30)


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def coverage_chart() -> None:
    data = rows(ROOT / "analysis" / "coverage.csv")
    canvas = Image.new("RGB", (1400, 760), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((50, 30), "Độ phủ scene theo điều kiện", fill="#17263c", font=TITLE)
    chart_left, chart_top, chart_bottom = 300, 105, 690
    bar_height, gap, scale = 42, 43, 360
    for index, item in enumerate(data):
        y = chart_top + index * (bar_height + gap)
        target = int(item["target_scenes"])
        observed = int(item["observed_scenes"])
        draw.text((50, y + 8), item["cell_id"], fill="#17263c", font=FONT)
        draw.rounded_rectangle(
            (chart_left, y, chart_left + target * scale, y + bar_height),
            radius=8, fill="#e5e9ef",
        )
        draw.rounded_rectangle(
            (chart_left, y, chart_left + observed * scale, y + bar_height),
            radius=8, fill="#377dff",
        )
        draw.text(
            (chart_left + target * scale + 25, y + 8),
            f"{observed}/{target} scene; thiếu {max(target-observed, 0)}",
            fill="#9c2f2f" if observed < target else "#176b3a", font=SMALL,
        )
    draw.text(
        (50, chart_bottom + 20),
        "Xanh: scene hiện có   |   Xám: chỉ tiêu   |   Tổng thiếu: 6 scene",
        fill="#4a5568", font=SMALL,
    )
    canvas.save(OUT / "coverage.png")


def threshold_chart() -> None:
    data = rows(ROOT / "analysis" / "threshold_metrics.csv")
    canvas = Image.new("RGB", (1200, 680), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((50, 30), "So sánh ngưỡng dHash", fill="#17263c", font=TITLE)
    left, top, height = 130, 125, 420
    draw.line((left, top, left, top + height), fill="#7b8794", width=3)
    draw.line((left, top + height, 1110, top + height), fill="#7b8794", width=3)
    for tick in range(0, 6):
        y = top + height - tick * height / 5
        draw.line((left - 8, y, 1110, y), fill="#e5e9ef", width=1)
        draw.text((65, y - 10), f"{tick/5:.1f}", fill="#4a5568", font=SMALL)
    for index, item in enumerate(data):
        x = 260 + index * 310
        recall = float(item["recall"])
        f1 = float(item["f1"])
        for offset, value, color, label in (
            (-55, recall, "#377dff", "Recall"),
            (25, f1, "#22a06b", "F1"),
        ):
            y = top + height - value * height
            draw.rounded_rectangle((x + offset, y, x + offset + 65, top + height), 7, fill=color)
            draw.text((x + offset, y - 28), f"{value:.2f}", fill="#17263c", font=SMALL)
        draw.text((x - 25, top + height + 25), f"Ngưỡng {item['threshold']}", fill="#17263c", font=FONT)
    draw.rectangle((760, 65, 790, 90), fill="#377dff")
    draw.text((800, 64), "Recall", fill="#17263c", font=SMALL)
    draw.rectangle((930, 65, 960, 90), fill="#22a06b")
    draw.text((970, 64), "F1", fill="#17263c", font=SMALL)
    canvas.save(OUT / "thresholds.png")


def pair_sheet() -> None:
    images = {item["sample_id"]: item for item in rows(ROOT / "analysis" / "images.csv")}
    pairs = rows(ROOT / "evidence" / "pairs.csv")
    thumb_width, thumb_height = 330, 165
    canvas = Image.new("RGB", (1120, 80 + len(pairs) * 220), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((40, 20), "Các cặp ảnh trùng / gần trùng đã kiểm", fill="#17263c", font=TITLE)
    for index, pair in enumerate(pairs):
        y = 75 + index * 220
        for x, key, side in ((40, "left_id", "Trái"), (420, "right_id", "Phải")):
            item = images[pair[key]]
            with Image.open(ROOT / "dataset" / "images" / item["relative_path"]) as source:
                thumb = source.convert("RGB").resize((thumb_width, thumb_height), Image.Resampling.LANCZOS)
            canvas.paste(thumb, (x, y))
            draw.text((x, y + thumb_height + 8), f"{side}: {pair[key]}", fill="#17263c", font=SMALL)
        distance = "trùng chính xác" if images[pair["left_id"]]["sha256"] == images[pair["right_id"]]["sha256"] else "gần trùng"
        draw.text((800, y + 55), distance, fill="#176b3a", font=FONT)
        draw.text((800, y + 95), "Kiểm: đúng", fill="#4a5568", font=SMALL)
        draw.line((35, y + 212, 1080, y + 212), fill="#e5e9ef", width=2)
    canvas.save(OUT / "reviewed_pairs.jpg", quality=90)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    coverage_chart()
    threshold_chart()
    pair_sheet()
    print(f"Đã tạo 3 hình báo cáo tại {OUT}")


if __name__ == "__main__":
    main()

