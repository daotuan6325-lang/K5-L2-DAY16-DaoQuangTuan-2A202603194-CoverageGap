# Day 16 · Đề D · Tìm lỗ hổng độ phủ do ảnh gần trùng

> Bản báo cáo cuối để nộp: [`BAO_CAO.md`](BAO_CAO.md). Checklist đóng gói:
> [`CHECKLIST_NOP_BAI.md`](CHECKLIST_NOP_BAI.md).

Repository bài nộp:
https://github.com/daotuan6325-lang/K5-L2-DAY16-DaoQuangTuan-2A202603194-CoverageGap

So sánh số ảnh trước khi gộp với số cảnh khác nhau sau khi gộp. Tìm các điều kiện còn thiếu và đề xuất thu bù. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề D. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Khai báo các trục trong `protocol.coverage_axes`, ví dụ thời điểm × thời tiết. Trong `evidence/quota.csv`, mỗi dòng ghi một ô cần đo (`cell_id`) và số cảnh mục tiêu (`target`, số nguyên dương). Giữ cả ô có chỉ tiêu nhưng chưa có ảnh.
- Trong `evidence/observations.csv`, điền một dòng cho mỗi cặp mẫu và ô. Ghi `cell_id=unknown` nếu chưa biết điều kiện, hoặc `scene_id=unknown` nếu chưa biết cảnh. Đặt chỉ tiêu cho các ô đã định nghĩa.
- Dùng `scene_basis=verified` khi đã xác minh cảnh. Khi cả `scene_id` và `group_id` của manifest cùng chỉ một cảnh, dùng cùng mã. Dùng `scene_basis=estimate` nếu chỉ có cụm ảnh ước lượng và nêu giới hạn.
- Trong `evidence/pairs.csv`, `grouped` cho biết thuật toán đã gộp cặp hay chưa. `near_duplicate` cho biết kết quả kiểm bằng mắt. Một ca gộp sai có `grouped=true` và `near_duplicate=false`. Nếu chưa gặp ca này, ghi số cặp đã kiểm và giới hạn.
- Báo số ảnh trước gộp, số cảnh sau gộp, số cảnh thiếu từng ô và kế hoạch thu bù. Nếu một cảnh thuộc nhiều ô, tổng thiếu tính theo lượt cảnh trong ô.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "D",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "scene",
    "baseline": {
      "name": "Đếm ảnh trước khi gộp",
      "seed": null
    },
    "proposed": {
      "name": "Đếm cảnh sau khi gộp",
      "seed": null
    },
    "split_rule": "So sánh hai cách đếm trên cùng tập ảnh và cùng các ô.",
    "verification_rule": "Đối chiếu mã cảnh và xem lại cặp ảnh gần trùng.",
    "scene_basis": "verified",
    "coverage_axes": [
      "thoi_diem",
      "thoi_tiet"
    ],
    "grouping_rule": "Dùng mã cảnh đã xác minh để gộp."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/quota.csv`

```csv
cell_id,target
dem_mua,2
dem_suong,1
```

`evidence/observations.csv`

```csv
sample_id,cell_id,scene_id
img-01,dem_mua,scene-01
img-02,dem_mua,scene-01
img-03,unknown,unknown
```

`evidence/pairs.csv`

```csv
left_id,right_id,grouped,near_duplicate,reference
img-01,img-02,true,true,README.md
```

Ô `dem_mua` có 2 ảnh thuộc 1 cảnh, còn thiếu 1 cảnh. Ô `dem_suong` có 0 ảnh, còn thiếu 1 cảnh. `unknown` được báo riêng.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

Prototype kiểm tra giả thuyết: số lượng tệp ảnh có thể phóng đại độ phủ vì nhiều
tệp chỉ là biến thể của cùng một scene. Phạm vi gồm 9 ảnh mô phỏng thuộc hai
trục `thoi_diem × thoi_tiet`. SHA-256 được dùng để phát hiện bản sao chính xác;
dHash 64 bit và khoảng cách Hamming được dùng để tạo ứng viên gần trùng.

Tài liệu kỹ thuật đã đối chiếu:

- NIST FIPS 180-4, Secure Hash Standard:
  https://csrc.nist.gov/pubs/fips/180-4/upd1/final
- Pillow Image API, gồm phép resize và bộ lọc LANCZOS:
  https://pillow.readthedocs.io/en/stable/reference/Image.html

dHash được chọn cho prototype vì nhẹ, dễ giải thích và đủ để phát hiện các biến
thể resize, nén, sáng tối nhẹ. Nó không được xem là nhãn cuối; mọi cặp đưa vào
minh chứng đều phải kiểm lại bằng mắt/provenance.

### Dữ liệu và quyền sử dụng

Bộ demo gồm 9 ảnh được tạo từ một contact sheet ImageGen có 4 cảnh giao thông.
Các biến thể gồm sao chép chính xác, resize/nén JPEG, đổi sáng, crop và đổi tương
phản. Tất cả ảnh có vai trò `pool`; mã scene đã biết từ quá trình sinh dữ liệu.
Nguồn, biến đổi, checksum SHA-256 và quyền sử dụng được ghi theo từng mẫu trong
`data_manifest.csv`; prompt và giới hạn nằm tại `dataset/PROVENANCE.md`.

Đây là dữ liệu mô phỏng để kiểm thử luồng xử lý, không đại diện cho phân bố thật
của KITTI hoặc BDD100K. Kết quả không được suy rộng thành đánh giá hai tập chuẩn.

### Cài đặt và chạy lại

Môi trường đã kiểm thử: Python 3.15.2 và Pillow 12.3.0. Chạy lại từ thư mục
`Nhom_Dao_Quang_Tuan`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/build_demo_dataset.py dataset/source/road_contact_sheet.png dataset
.venv/bin/python src/analyze_coverage.py dataset/images \
  --metadata metadata.csv --quota evidence/quota.csv \
  --dhash-threshold 5 --output analysis
.venv/bin/python src/evaluate_thresholds.py analysis/images.csv metadata.csv \
  --thresholds 3 5 8 --output analysis/threshold_metrics.csv
python3 src/validate_submission.py
```

Seed là `null` vì toàn bộ bước chọn/crop/biến đổi là tất định.

### Đối chứng và kết quả

Đối chứng đếm 9 tệp ảnh. Phương pháp đề xuất gộp trên cùng dữ liệu, cùng metadata
và ngưỡng Hamming 5, thu được 4 scene.

| Chỉ số | Kết quả |
| --- | ---: |
| Ảnh đọc thành công | 9/9 |
| Ảnh trùng chính xác | 1/9 (11,11%) |
| Cặp ứng viên gần trùng | 6 |
| Cặp đúng sau kiểm | 6/6 (100%) |
| Scene sau gộp | 4 |
| Ảnh dư thừa ước lượng | 5/9 (55,56%) |

Đánh giá trên toàn bộ 36 cặp cho thấy ngưỡng 3 bỏ sót hai cặp gần trùng, còn
ngưỡng 5 là giá trị nhỏ nhất đạt recall 100% trong demo:

| Ngưỡng dHash | TP | FP | FN | Precision | Recall | F1 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 4 | 0 | 2 | 1,0000 | 0,6667 | 0,8000 |
| 5 | 6 | 0 | 0 | 1,0000 | 1,0000 | 1,0000 |
| 8 | 6 | 0 | 0 | 1,0000 | 1,0000 | 1,0000 |

| Ô độ phủ | Target scene | Scene hiện có | Còn thiếu |
| --- | ---: | ---: | ---: |
| ngay_nang | 2 | 1 | 1 |
| ngay_mua | 2 | 1 | 1 |
| ngay_suong | 1 | 0 | 1 |
| dem_quang | 2 | 1 | 1 |
| dem_mua | 2 | 1 | 1 |
| dem_suong | 1 | 0 | 1 |

Tổng chỉ tiêu là 10 lượt scene trong ô; hiện có 4, còn thiếu 6. Bằng chứng nằm
trong `analysis/summary.json`, `evidence/observations.csv`, `evidence/quota.csv`
và `evidence/pairs.csv`.

### Phân tích lỗi và bước tiếp theo

Chưa quan sát ca gộp sai trong 6 cặp của demo vì các biến thể được tạo có chủ
đích. Đây cũng là giới hạn lớn: tập quá nhỏ và provenance đã biết trước nên
precision 100% không phản ánh dữ liệu thực. dHash có thể gộp sai hai con đường
cùng bố cục hoặc bỏ sót crop mạnh. Bước tiếp theo là thêm cặp âm khó, chạy các
ngưỡng 3/5/8 và báo precision/recall trên nhãn mù do ít nhất hai người chấm.

Kế hoạch thu bù ưu tiên `ngay_suong` và `dem_suong` vì đang có 0 scene, sau đó
thêm một scene độc lập cho mỗi ô còn lại. Các ảnh cùng scene phải nằm trong cùng
một split để tránh rò rỉ train/test.

### Demo và đóng góp

| Thành viên | MSSV | Vai trò và đóng góp |
| --- | --- | --- |
| Nguyễn Thanh Thản | 2A202603202 | Dữ liệu, provenance, quyền sử dụng và manifest |
| Nguyễn Đại | 2A202603072 | SHA-256, dHash, gom nhóm và chạy các ngưỡng |
| Phan Thanh Hào | 2A202603165 | Metadata, quota, observations và bảng lỗ hổng độ phủ |
| Đào Quang Tuấn | 2A202603194 | Trưởng nhóm; kiểm bằng mắt, validator, báo cáo và demo |

Demo chạy từ ảnh nguồn đến `analysis/summary.json`, sau đó validator kiểm header,
liên kết ID, kiểu boolean và quota. Với dữ liệu thật, cả nhóm sẽ giải thích một
ca false positive hoặc false negative; demo hiện chưa có ca sai quan sát được.

## Prototype đi kèm

Pipeline khởi đầu nằm tại `src/analyze_coverage.py`; kế hoạch triển khai, cách
chạy và phân công chi tiết nằm trong `WORKPLAN.md`. Kết quả trong thư mục
`analysis/` chỉ là ứng viên do thuật toán tạo ra. Nhóm phải kiểm bằng mắt trước
khi chuyển sang các tệp bắt buộc trong `evidence/`.
