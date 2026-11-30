# Kế hoạch triển khai đề D cho nhóm 4 thành viên

## Mục tiêu và tiêu chí hoàn thành

Nhóm đo lại kích thước dữ liệu theo **số cảnh khác nhau**, thay vì chỉ đếm số
ảnh. Bài hoàn thành khi có đủ bốn minh chứng sau:

1. `data_manifest.csv` ghi nguồn, quyền sử dụng, checksum, vai trò và mã nhóm
   cảnh/chuyến của từng ảnh.
2. `evidence/pairs.csv` có các cặp ứng viên đã được kiểm bằng mắt, bao gồm ít
   nhất một ca đúng và, nếu tìm thấy, một ca gộp sai.
3. `evidence/observations.csv` ánh xạ ảnh vào ô độ phủ và scene; `quota.csv`
   giữ cả các ô có mục tiêu nhưng hiện có 0 cảnh.
4. Báo cáo so sánh số ảnh trước gộp với số cảnh sau gộp và nêu kế hoạch thu bù
   cho từng ô còn thiếu.

## Phân công

| Thành viên | MSSV | Trách nhiệm chính | Đầu ra bắt buộc |
| --- | --- | --- | --- |
| Nguyễn Thanh Thản | 2A202603202 | Chọn tập con, lập manifest, kiểm license, định nghĩa các trục độ phủ | `data_manifest.csv`, mô tả dữ liệu/quyền trong README |
| Nguyễn Đại | 2A202603072 | Chạy SHA-256 và dHash ở nhiều ngưỡng, tạo ứng viên, chọn ảnh đại diện | `analysis/*`, đề xuất ngưỡng và lý do |
| Phan Thanh Hào | 2A202603165 | Chuẩn hóa metadata, lập quota, đếm scene duy nhất theo từng ô | `metadata.csv`, `evidence/observations.csv`, `evidence/quota.csv` |
| Đào Quang Tuấn (trưởng nhóm) | 2A202603194 | Lấy mẫu cặp để kiểm bằng mắt, tính precision, tổng hợp demo và ca lỗi | `evidence/pairs.csv`, bảng kết quả, slide/demo |

Trong bộ demo, cả 6 cặp ứng viên được đối chiếu bằng mắt và provenance. Khi mở
rộng sang dữ liệu thật, mỗi cặp nên được ít nhất hai người kiểm độc lập; các cặp
bất đồng được cả nhóm xem lại.

## Quy trình thực hiện

### Mốc 1 — Chốt protocol

- Chọn BDD100K hoặc KITTI và ghi đúng phiên bản/URL/license.
- Chốt hai trục độ phủ. Gợi ý dễ báo cáo: `thoi_diem × thoi_tiet`.
- Chốt đơn vị scene. Với khung hình video liên tiếp, dùng cùng scene hoặc cùng
  chuyến khi chúng không cung cấp bối cảnh mới.
- Điền phần `protocol` trong `submission.json` trước khi chạy.

### Mốc 2 — Chạy baseline và tạo ứng viên

```bash
cd Nhom_Dao_Quang_Tuan
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/analyze_coverage.py /duong/dan/toi/anh \
  --metadata metadata.csv \
  --quota evidence/quota.csv \
  --dhash-threshold 5 \
  --output analysis
```

Nếu chưa có metadata, bỏ `--metadata`; kết quả khi đó chỉ là `scene_basis=estimate`.
Thử ngưỡng dHash 3, 5 và 8 trên cùng dữ liệu, rồi chọn ngưỡng dựa trên tập cặp
được kiểm bằng mắt.

Lưu ý: thuật toán hiện so sánh từng cặp nên phù hợp cho prototype vài nghìn
ảnh. Với tập lớn, lấy mẫu hoặc thay bước tìm hàng xóm bằng FAISS/ANN.

### Mốc 3 — Kiểm bằng mắt

- Mở đường dẫn tương ứng trong `analysis/images.csv`.
- Điền `near_duplicate=true/false` và một `reference` có thể truy vết vào
  `analysis/candidate_pairs.csv`.
- Với bộ demo, kiểm toàn bộ 6 cặp. Khi mở rộng dữ liệu thật, lấy ít nhất 100 cặp,
  gồm cặp sát ngưỡng, cặp cùng video và cặp khác điều kiện ánh sáng.
- Chép các dòng đã duyệt sang `evidence/pairs.csv`, chỉ giữ đúng tiêu đề cột
  của tệp mẫu.

Các chỉ số cần báo:

- `pair precision = số cặp grouped=true và near_duplicate=true / số cặp grouped=true đã kiểm`;
- `duplicate rate = (số ảnh - số scene) / số ảnh`;
- với từng ô: `missing = max(target - số scene duy nhất, 0)`.

### Mốc 4 — Hoàn thiện hồ sơ nộp

- Chép/đối chiếu `analysis/observations.csv` sang `evidence/observations.csv`.
- Điền quota bằng **số scene mục tiêu**, không phải số ảnh mục tiêu.
- Thay dữ liệu ví dụ và các dấu ngoặc vuông trong README bằng kết quả thật.
- Chuyển `submission.json.status` thành `completed` chỉ khi tất cả bằng chứng đã
  có; nếu thiếu dữ liệu hoặc chưa kiểm cặp, dùng `partial` và ghi rõ giới hạn.
- Chạy kiểm tra cấu trúc lần cuối:

```bash
python3 src/validate_submission.py
```

`valid=true` xác nhận cấu trúc và liên kết ID hợp lệ; các cảnh báo nội dung vẫn
cần được nhóm xử lý trước khi nộp.

## Bảng kết quả tối thiểu trong báo cáo

| Chỉ số | Baseline: đếm ảnh | Đề xuất: đếm scene |
| --- | ---: | ---: |
| Tổng đơn vị | … | … |
| Đơn vị thuộc ô đã biết | … | … |
| Đơn vị thuộc ô unknown | … | … |
| Tỷ lệ dư thừa | — | …% |

Thêm một bảng `cell_id / target / scene hiện có / scene còn thiếu / hành động
thu bù`, kèm tử số và mẫu số của mọi tỷ lệ.

## Rủi ro cần nêu trong phần phân tích lỗi

- dHash có thể gộp sai hai cảnh có bố cục giống nhau và bỏ sót ảnh bị crop mạnh.
- Scene ước lượng từ ảnh không thay thế được mã video/chuyến đã xác minh.
- Metadata thiếu tạo ra ô `unknown`; không được âm thầm loại các mẫu này.
- Không chia các ảnh cùng scene sang train và test vì sẽ gây rò rỉ dữ liệu.

