# BÁO CÁO ĐỀ D — ĐỘ PHỦ VÀ ẢNH TRÙNG

## Thông tin nhóm

| Thành viên | MSSV | Phụ trách |
| --- | --- | --- |
| Nguyễn Thanh Thản | 2A202603202 | Dữ liệu, nguồn gốc, quyền sử dụng và manifest |
| Nguyễn Đại | 2A202603072 | SHA-256, dHash, gom nhóm và đánh giá ngưỡng |
| Phan Thanh Hào | 2A202603165 | Metadata, quota và phân tích lỗ hổng độ phủ |
| Đào Quang Tuấn | 2A202603194 | Trưởng nhóm; kiểm định, tổng hợp báo cáo và demo |

Mã nhóm trong hồ sơ: `NHOM-D-DAO-QUANG-TUAN`.

Repository bài nộp:
https://github.com/daotuan6325-lang/K5-L2-DAY16-DaoQuangTuan-2A202603194-CoverageGap

## 1. Tóm tắt

Bài thực nghiệm kiểm tra hiện tượng tập dữ liệu có nhiều tệp ảnh nhưng số cảnh
thực sự khác biệt thấp. Nhóm xây dựng một bộ demo có kiểm soát gồm 9 ảnh từ 4
cảnh giao thông, trong đó có bản sao chính xác và các biến thể resize, JPEG,
crop, độ sáng và tương phản. Baseline đếm 9 ảnh; phương pháp đề xuất dùng
SHA-256 và dHash gom còn 4 scene. Như vậy 5/9 ảnh (55,56%) không làm tăng độ
phủ scene. So với quota 10 lượt scene theo sáu điều kiện, dữ liệu còn thiếu 6.

## 2. Câu hỏi nghiên cứu

1. Có bao nhiêu ảnh trùng hoàn toàn và gần trùng?
2. Kích thước hiệu dụng thay đổi thế nào khi đếm scene thay vì đếm tệp?
3. Những ô `thời điểm × thời tiết` nào chưa đạt chỉ tiêu?
4. Ngưỡng dHash nào phù hợp nhất trên bộ dữ liệu kiểm soát?

Giả thuyết: đếm ảnh làm độ phủ có vẻ lớn hơn thực tế, đặc biệt khi dữ liệu chứa
khung hình liên tiếp hoặc ảnh đã resize/nén lại.

## 3. Dữ liệu và quyền sử dụng

Bộ dữ liệu là dữ liệu mô phỏng được tạo bằng ImageGen ngày 2026-11-30. Ảnh
nguồn gồm bốn panel: ngày nắng đô thị, ngày mưa cao tốc, đêm quang đô thị và
đêm mưa tại giao lộ. Từ bốn panel, pipeline tạo các biến thể tất định để kiểm
thử phát hiện trùng.

Nguồn, phép biến đổi, checksum và quyền sử dụng của từng mẫu được ghi trong
`data_manifest.csv`; prompt và giới hạn sử dụng nằm trong
`dataset/PROVENANCE.md`. Bộ dữ liệu không chứa người ở cự ly gần hoặc biển số
đọc được. Đây là dữ liệu demo, không được trình bày như đánh giá KITTI/BDD100K.

## 4. Phương pháp

### 4.1 Ảnh trùng chính xác

Tính SHA-256 trên toàn bộ byte của từng tệp. Hai tệp có cùng digest được đánh
dấu là trùng chính xác. Tham khảo: NIST FIPS 180-4,
https://csrc.nist.gov/pubs/fips/180-4/upd1/final.

### 4.2 Ảnh gần trùng

Mỗi ảnh được chuyển grayscale, resize thành 9×8 bằng LANCZOS rồi so sánh từng
cặp pixel liền kề để tạo dHash 64 bit. Khoảng cách giữa hai hash là số bit khác
nhau. Cặp có Hamming distance không lớn hơn ngưỡng được đưa vào danh sách kiểm.
Tài liệu API resize: https://pillow.readthedocs.io/en/stable/reference/Image.html.

### 4.3 Scene và độ phủ

Các cặp ứng viên được gom bằng connected components. Scene cuối được xác minh
bằng provenance. Hai trục độ phủ là `thoi_diem × thoi_tiet`; mỗi ô được so sánh
với quota theo công thức:

`missing = max(target − số scene duy nhất, 0)`.

## 5. Thiết lập thực nghiệm

- Python 3.15.2; Pillow 12.3.0.
- Ngưỡng khảo sát: 3, 5 và 8.
- Tổng số cặp có thể có: C(9,2) = 36.
- Nhãn thật: hai ảnh là gần trùng khi có cùng `scene_id` đã xác minh.
- Sáu cặp thuật toán gộp tại ngưỡng 5 đã được đối chiếu bằng mắt và provenance.

## 6. Kết quả

### 6.1 Ảnh trùng và kích thước hiệu dụng

| Chỉ số | Kết quả |
| --- | ---: |
| Ảnh đọc thành công | 9/9 |
| Ảnh trùng chính xác | 1/9 (11,11%) |
| Cặp gần trùng tại ngưỡng 5 | 6 |
| Cặp đúng sau kiểm | 6/6 (100%) |
| Scene duy nhất | 4 |
| Ảnh dư thừa ước lượng | 5/9 (55,56%) |

![Các cặp ảnh đã kiểm](report_assets/reviewed_pairs.jpg)

### 6.2 Lựa chọn ngưỡng

| Ngưỡng | TP | FP | FN | TN | Precision | Recall | F1 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 4 | 0 | 2 | 30 | 1,0000 | 0,6667 | 0,8000 |
| 5 | 6 | 0 | 0 | 30 | 1,0000 | 1,0000 | 1,0000 |
| 8 | 6 | 0 | 0 | 30 | 1,0000 | 1,0000 | 1,0000 |

Ngưỡng 5 được chọn vì là ngưỡng nhỏ nhất đạt recall 100% trên bộ demo.

![So sánh ngưỡng](report_assets/thresholds.png)

### 6.3 Độ phủ

| Ô độ phủ | Target | Scene hiện có | Còn thiếu | Tỷ lệ đạt |
| --- | ---: | ---: | ---: | ---: |
| dem_mua | 2 | 1 | 1 | 50% |
| dem_quang | 2 | 1 | 1 | 50% |
| dem_suong | 1 | 0 | 1 | 0% |
| ngay_mua | 2 | 1 | 1 | 50% |
| ngay_nang | 2 | 1 | 1 | 50% |
| ngay_suong | 1 | 0 | 1 | 0% |

![Biểu đồ độ phủ](report_assets/coverage.png)

Hai ô sương mù có chỉ tiêu nhưng chưa có scene. Đây là lỗ hổng ưu tiên thu bù.
Tổng chỉ tiêu là 10 lượt scene, hiện có 4 và còn thiếu 6.

## 7. Phân tích lỗi và giới hạn

Không quan sát false positive trong bộ demo. Tuy nhiên kết quả 100% không được
suy rộng vì dữ liệu nhỏ và provenance được biết trước. dHash có thể gộp sai hai
cảnh có bố cục tương tự; ngược lại, crop mạnh hoặc thay đổi phối cảnh có thể làm
khoảng cách vượt ngưỡng. Connected components cũng có nguy cơ gộp dây chuyền
qua một ảnh trung gian.

Bước tiếp theo với dữ liệu thật là dùng ít nhất hai người gán nhãn độc lập cho
các cặp sát ngưỡng, bổ sung cặp âm khó và so sánh dHash với embedding ảnh. Các
ảnh cùng scene phải nằm trong cùng split để tránh rò rỉ train/test.

## 8. Kế hoạch thu bù

1. Thu trước một scene `ngay_suong` và một scene `dem_suong`.
2. Bổ sung một scene độc lập cho bốn ô đang đạt 50%.
3. Kiểm quyền và checksum ngay khi nhập dữ liệu.
4. Chạy lại pipeline và chỉ cập nhật `status=completed` khi các bằng chứng mới
   đã được kiểm.

## 9. Khả năng chạy lại

```bash
cd Nhom_Dao_Quang_Tuan
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/build_demo_dataset.py dataset/source/road_contact_sheet.png dataset
.venv/bin/python src/analyze_coverage.py dataset/images \
  --metadata metadata.csv --quota evidence/quota.csv \
  --dhash-threshold 5 --output analysis
.venv/bin/python src/evaluate_thresholds.py analysis/images.csv metadata.csv \
  --thresholds 3 5 8 --output analysis/threshold_metrics.csv
.venv/bin/python src/build_report_assets.py
python3 src/validate_submission.py
```

Kết quả chi tiết nằm trong `analysis/`; bằng chứng theo schema nằm trong
`evidence/`. Validator cuối cùng phải trả về `valid: true` và không có cảnh báo.

## 10. Kết luận

Đếm tệp cho kết quả 9 ảnh, nhưng sau khi gộp chỉ có 4 scene khác nhau. Bài thực
nghiệm cho thấy số ảnh không đồng nghĩa với độ đa dạng và việc giữ quota cho cả
ô chưa có dữ liệu giúp lỗ hổng được thể hiện rõ. Trên bộ demo, dHash ngưỡng 5
là cấu hình phù hợp nhất; SHA-256 vẫn cần thiết để xác nhận bản sao chính xác.

