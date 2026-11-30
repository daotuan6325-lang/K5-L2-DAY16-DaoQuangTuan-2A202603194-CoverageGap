# Nguồn gốc bộ ảnh kiểm thử có kiểm soát

- Ảnh nguồn được tạo bằng công cụ ImageGen tích hợp ngày 2026-11-30.
- Prompt yêu cầu contact sheet 2×2 gồm bốn cảnh dashcam: ngày nắng đô thị,
  ngày mưa cao tốc, đêm quang đô thị và đêm mưa tại giao lộ.
- Không sử dụng ảnh KITTI hoặc BDD100K thật. Đây là dữ liệu mô phỏng phục vụ
  chạy thử pipeline, không được trình bày như kết quả đại diện cho tập chuẩn.
- `source/road_contact_sheet.png` là ảnh nguồn; `images/` chứa các crop và biến
  thể tất định được tạo bởi `src/build_controlled_set.py`.

Prompt cuối:

> Create a single 2-by-2 contact sheet containing four clearly different
> dashcam road scenes: daytime sunny urban, daytime rainy highway, clear night
> city street, and rainy night urban intersection. Realistic dashcam
> photography; no readable plates, text, labels, logos, or watermark.

