# Day 16 · Đề D · Tìm lỗ hổng độ phủ bị che bởi ảnh gần trùng

## Kết quả trong 1 phút

| Câu hỏi | Trước khi gộp (đếm ảnh) | Sau khi gộp (đếm cảnh đã xác minh) |
|---|---|---|
| Quy mô kho | 150 ảnh, 15 mã chuyến | **14 cảnh** (hai mã chuyến là cùng một giao lộ) |
| Ô đạt chỉ tiêu (trên 12 ô) | 4/12 (mốc ≥ 10 ảnh) | **3/12** (mốc ≥ 2 cảnh) |
| `khu_di_bo × nang` | 10 ảnh, "đủ" | **1 cảnh, thiếu 1** (xe đứng yên, 10 khung gần như một điểm nhìn) |
| Tổng thiếu | Không thấy được | **17 lượt cảnh trong ô** |
| Trùng tuyệt đối (SHA-256, cả 200 ảnh) | 0 | 0: kiểm hàm băm tệp **không** phát hiện được vấn đề này |

Ba điều rút ra:

1. Mã chuyến khác nhau chưa chắc là cảnh khác nhau: `0017` và `0018` cách **0,1 m**, 31 giây, cùng hướng nhìn.
2. Trong 150 ảnh, **60 ảnh (40%)** đến từ 6 chuyến xe gần như đứng yên (dịch chuyển dưới 1 m), chỉ là 5 cảnh.
3. Cụm đặc trưng **không** thay được số cảnh: DINOv2 cho 64 cụm, pHash cho 85 cụm, trong khi cảnh đã xác minh là 14. Vì vậy nhóm không dùng số cụm để kết luận độ phủ.

## Vấn đề và nghiên cứu

**Câu hỏi:** sau khi gộp ảnh gần trùng và đếm theo cảnh, điều kiện nào thực sự còn thiếu?

**Giả thuyết (H1):** đếm ảnh làm ít nhất một ô trông đủ trong khi số cảnh độc lập chưa đạt. **Kết quả:** đúng ở 1 ô (`khu_di_bo × nang`). Ba ô khác có ảnh vẫn đạt theo cả hai cách. Tám ô còn lại trống theo cả hai cách.

**Tài liệu đã đọc** (trang tóm tắt, ngày 2026-11-30):

| Nguồn | Điều dùng trong bài |
|---|---|
| Barz & Denzler, *Do We Train on Test Data? Purging CIFAR of Near-Duplicates*, J. Imaging 2020 ([arXiv:1902.00423](https://arxiv.org/abs/1902.00423)) | 3,3% và 10% ảnh test CIFAR-10/100 có bản gần trùng trong train; phải kiểm bằng mắt, không chỉ so tệp |
| Abbas et al., *SemDeDup* ([arXiv:2303.09540](https://arxiv.org/abs/2303.09540)) | Trùng ngữ nghĩa: giống nhau nhưng không giống hệt, tìm bằng embedding |
| Oquab et al., *DINOv2* ([arXiv:2304.07193](https://arxiv.org/abs/2304.07193)) | Đặc trưng tự giám sát dùng làm embedding |
| Krawetz, *Looks Like It* (2011) ([bài viết](https://www.hackerfactor.com/blog/index.php?/archives/432-Looks-Like-It.html)) | Cách tính pHash 64 bit bằng DCT |

**Vì sao chọn cách này:** SHA-256 chỉ bắt bản sao y hệt. pHash và DINOv2 tìm ứng viên gần trùng. Nhưng câu hỏi là "bao nhiêu cảnh độc lập", nên quyết định cuối dựa trên bằng chứng bên ngoài ảnh: mã chuyến chính thức, GPS và thời gian.

## Dữ liệu và quyền sử dụng

| | Pool | Dev |
|---|---|---|
| Chuyến / ảnh | 15 / 150 | 5 / 50 |
| Cách lấy | 10 khung liên tiếp, nhịp 0,5 s, điểm đầu ngẫu nhiên seed 16 | Như pool (chuyến `0928-0045` ngắn nên nhịp 0,4 s) |
| Vai trò | Đếm độ phủ và kiểm chứng | Chỉ để chọn ngưỡng |

- **Nguồn:** KITTI Raw synced, camera màu trái, lấy từ [AWS Open Data](https://registry.opendata.aws/kitti/). Trang này ghi không cần tài khoản AWS.
- **Giấy phép:** CC BY-NC-SA 3.0; trang KITTI ghi chỉ dùng cho mục đích học thuật. Mục đích ở đây là lab học tập, phi thương mại.
- **Ghi nguồn:** Geiger, Lenz, Stiller, Urtasun, *Vision meets Robotics: The KITTI Dataset*, IJRR 2013.
- **Riêng tư:** ảnh gốc có người và biển số. Bài nộp không kèm ảnh gốc (`data/`, `work/sheets/` nằm trong `.gitignore`). Ảnh minh họa thu nhỏ còn 420 px và ghi nguồn. `share_allowed=yes` nghĩa là được chia sẻ theo đúng giấy phép, gồm ghi nguồn, phi thương mại và chia sẻ tương tự.
- **Mô hình:** `facebook/dinov2-small`, dùng để suy luận, không huấn luyện lại. Nhóm xem lại giấy phép trên model card trước khi dùng ngoài lab.
- **Tách dev/pool:** không chung chuyến; khoảng cách GPS nhỏ nhất giữa hai tập là 76,4 m.

**Nguồn đã cân nhắc và loại:** nuScenes (cần tài khoản và đồng ý điều khoản, nhóm chưa làm nên không dùng); video YouTube của buổi trước và Data-VF (chưa rõ quyền). Phần nuScenes tải dở đã bị dừng và xóa, không có trong thử nghiệm.

**Giới hạn:** 15 chuyến do người làm chọn, không phải mẫu ngẫu nhiên của toàn bộ KITTI. Kết luận độ phủ chỉ áp dụng cho kho 150 ảnh này. Các chuyến đều ở ban ngày.

## Cài đặt và chạy lại

Python 3.13.5; numpy 2.1.3, Pillow 11.1.0, torch 2.13.0 (CPU), transformers 4.57.1, ImageHash 4.3.2. Không cần GPU.

```bash
export PYTHONUTF8=1
pip install -r requirements.txt
python scripts/01_fetch_kitti.py     # tải 200 ảnh + GPS (khoảng 25-30 phút)
python scripts/02_features.py        # pHash + DINOv2
python scripts/03_make_sheets.py     # ảnh ghép để nhìn, không hiện điểm
python scripts/04_labels.py          # nhãn mắt
python scripts/05_analyze.py         # chọn ngưỡng trên dev, gộp, ma trận, xuất CSV
python scripts/06_figures.py         # ảnh minh họa
python scripts/validate.py           # kiểm gói nộp
```

**Bước demo (vài giây, không cần tải ảnh):** `work/index.json` và `work/features.npz` đã nộp kèm, nên chạy thẳng `05_analyze.py` rồi `validate.py`.

Chống sửa sau khi xem kết quả: [PROTOCOL_LOCKED.md](evidence/PROTOCOL_LOCKED.md) được ghi trước khi xem ảnh, SHA-256 `0e1ebc00…bdb43f`; `validate.py` kiểm lại hash này. Hash chứng minh tệp không đổi so với giá trị đã ghi, nó không phải dấu thời gian của bên thứ ba.

## Đối chứng và kết quả

Hai cách đếm dùng **cùng 150 ảnh, cùng 12 ô**. Đơn vị: ảnh (đối chứng) và cảnh (đề xuất).

### Ma trận trước và sau khi gộp

Mỗi ô ghi: **ảnh → cảnh** (chỉ tiêu 2 cảnh).

| Bối cảnh | nắng | dịu (u ám) | đêm |
|---|---|---|---|
| đô thị | 70 → 6 ✅ | 0 → 0, thiếu 2 | 0 → 0, thiếu 2 |
| dân cư | 14 → 2 ✅ | 0 → 0, thiếu 2 | 0 → 0, thiếu 2 |
| đường trường | 30 → 3 ✅ | 0 → 0, thiếu 2 | 0 → 0, thiếu 2 |
| khu đi bộ | **10 → 1 ⚠️ thiếu 1** | 0 → 0, thiếu 2 | 0 → 0, thiếu 2 |

`unknown`: 26 ảnh, 3 cảnh, báo riêng và không tính vào ô nào (chuyến `0019`, `0928-0034` và phần cuối `0035` không đủ căn cứ gán bối cảnh).

Cột "Cụm" dưới đây chỉ là **ước lượng** bằng DINOv2, không phải số cảnh:

| Ô có ảnh | Ảnh | Cụm (ước lượng) | Mã chuyến | Cảnh đã xác minh |
|---|---:|---:|---:|---:|
| đô thị × nắng | 70 | 24 | 7 | 6 |
| dân cư × nắng | 14 | 14 | 2 | 2 |
| đường trường × nắng | 30 | 9 | 3 | 3 |
| khu đi bộ × nắng | 10 | 1 | 1 | 1 |

Cụm sai theo **cả hai chiều**: `dân cư` có 14 cụm nhưng chỉ 2 cảnh (tách quá mức khi xe chạy), còn chuyến `0015` đi 74,7 m lại bị dồn thành 1 cụm.

### Độ nhạy theo mốc chỉ tiêu

| Mốc | Số ô đạt (trên 12) |
|---|---:|
| ≥ 10 ảnh / ≥ 20 ảnh | 4 / 2 |
| ≥ 1 / ≥ 2 / ≥ 3 cảnh | 4 / 3 / 2 |

Chênh lệch giữa hai cách phụ thuộc mốc: với ≥ 20 ảnh, cách đếm ảnh còn nghiêm hơn mốc 2 cảnh vì nó loại cả ô `dân cư` (14 ảnh, 2 cảnh). Kết luận không phụ thuộc mốc là 8 ô `dịu` và `đêm` trống hoàn toàn. Nếu nâng ngưỡng GPS từ 50 m lên 110 m, `0001` và `0002` (100,7 m) nhập làm một; đô thị còn 5 cảnh, tổng thiếu vẫn là 17.

### Thuật toán gộp gần trùng

Ngưỡng chọn trên 45 cặp dev, đo một lần trên 60 cặp pool. Cặp lấy mẫu phân tầng, ưu tiên cặp giống nhau, nên đây không phải tỷ lệ của toàn kho.

| Thuật toán | Ngưỡng | F1 dev | Pool: gộp đúng / gộp sai / bỏ sót | Precision pool | Recall pool |
|---|---|---:|---|---:|---:|
| **DINOv2 (chọn trên dev)** | cosine ≥ 0,9434 | 0,773 | 7 / **33** / 3 | 7/40 = 17,5% | 7/10 = 70% |
| pHash | Hamming ≤ 8 | 0,727 | 9 / 30 / 1 | 9/39 = 23,1% | 9/10 = 90% |

Trên pool, pHash tốt hơn, nhưng nhóm **không đổi lựa chọn sau khi thấy pool**.

So với cảnh đã xác minh trên toàn bộ 11.175 cặp pool: DINOv2 không gộp cặp nào khác cảnh (precision 444/444) nhưng chỉ bắt 444/775 cặp cùng cảnh (57,3%). pHash ở ngưỡng trên là 349/349 và 349/775 (45,0%). Nghĩa là cụm ảnh **không đủ để thay** mã cảnh.

### Bằng chứng

| Tệp | Nội dung |
|---|---|
| [quota.csv](evidence/quota.csv), [observations.csv](evidence/observations.csv), [pairs.csv](evidence/pairs.csv) | Bảng theo mẫu |
| [pair_labels.csv](evidence/pair_labels.csv) | Nhãn mắt 105 cặp, hai định nghĩa |
| [gps_scene_check.csv](evidence/gps_scene_check.csv) | Khoảng cách GPS của mọi cặp chuyến |
| [results.json](evidence/results.json), [near_dup_groups.json](evidence/near_dup_groups.json) | Số liệu đầy đủ, cụm |

Hai mã chuyến, một giao lộ:

![Hai chuyến cùng giao lộ](evidence/figures/hai_chuyen_cung_giao_lo.jpg)

Cặp gộp đúng:

![Gộp đúng](evidence/figures/cap_gop_dung.jpg)

## Phân tích lỗi và bước tiếp theo

**33 cặp gộp sai** chia hai loại:

| Loại | Số cặp | Ví dụ | Nguyên nhân |
|---|---:|---|---|
| Cùng điểm nhìn, vật thể động đã đổi | 28 | `pool-12` | Đặc trưng toàn ảnh bị nền chi phối |
| Xe đã chạy, tiền cảnh khác | 5 | `pool-08`, `pool-26`, `pool-35`, `pool-38`, `pool-39` | Đường/cây giống nhau và nối chuỗi: A~B, B~C nên A bị gộp với C |

![Gộp sai](evidence/figures/cap_gop_sai.jpg)

**3 cặp bỏ sót:** `pool-28`, `pool-34`, `pool-49`.

![Bỏ sót](evidence/figures/cap_bo_sot.jpg)

**Định nghĩa quyết định kết quả.** Nếu chỉ yêu cầu cùng điểm nhìn (nhãn `loose`), cùng các cụm DINOv2 đó có precision 35/40 = 87,5% và recall 35/39 = 89,7%. Kết quả chính vẫn là `strict` vì đó là định nghĩa đã khóa. Hệ quả thực tế: **không tự động xóa ảnh theo cụm**, vì có thể mất khung chứa xe hoặc người mới; chỉ dùng cụm để đếm và ưu tiên kiểm.

**Giới hạn khác**

- Nhãn mắt (cặp và ô) do **một người đánh giá là trợ lý AI** thực hiện; chưa có người thứ hai và chưa đo độ đồng thuận. Ranh giới `strict` có tính chủ quan.
- Ở dev, 2 trong 5 chuyến đứng yên hoàn toàn và tập chỉ có 5 cảnh, nên ngưỡng dễ lệch; F1 dev 0,773 tụt còn 0,28 trên pool.
- Nhãn ô được gán theo chuyến, riêng `0035` theo khung, sau khi xem 4/10 khung mỗi chuyến.
- Cảnh cách nhau trên 50 m vẫn có thể cùng buổi thu và cùng thời tiết.

### Kế hoạch thu bù (17 lượt cảnh)

| Ưu tiên | Ô | Cần | Cách thu |
|---|---|---:|---|
| 1 | 4 bối cảnh × đêm | 8 | Mỗi bối cảnh 2 tuyến, có và không có đèn đường, hai buổi khác nhau |
| 2 | 4 bối cảnh × dịu | 8 | Ngày u ám, mỗi bối cảnh 2 tuyến |
| 3 | khu đi bộ × nắng | 1 | Một địa điểm khác `0928-0016` |

Quy tắc nghiệm thu: đếm **cảnh**, không đếm ảnh; hai cảnh cách ít nhất 50 m **và** khác buổi thu; mỗi cảnh tối đa 10 khung; khi xe đứng yên chỉ giữ khung có vật thể động mới; ghi mã phiên, GPS, giờ, thời tiết lúc thu; kiểm GPS trước khi nhận lô. Tự thu cần xin phép địa điểm và che mặt, biển số.

**Kiểm chứng tiếp:** người thứ hai gán lại 60 cặp và đo Cohen's kappa; thay nối chuỗi bằng complete-linkage; thêm so khớp vật thể động (detector) bên cạnh đặc trưng nền; tăng số cảnh dev.

## Demo và đóng góp

**Demo 3 phút:** (1) chạy `05_analyze.py`; (2) chạy `validate.py`; (3) mở ma trận và ô `khu đi bộ × nắng`; (4) mở ảnh `0017`/`0018` và dòng đầu `gps_scene_check.csv`; (5) giải thích ca sai `pool-12`.

**Giải thích ca sai `pool-12`:** cùng giao lộ, đèn và đường giống hệt nên cosine cao; nhưng ảnh trái có xe đen và xe trắng, ảnh phải có xe van trắng ở xa. Xóa một ảnh sẽ mất nhãn xe.

| Thành viên | Đóng góp ở bài mô phỏng (theo BAO_CAO.md) | Phần phụ trách ở bài KITTI |
|---|---|---|
| Nguyễn Thanh Thản (2A202603202) | Dữ liệu, nguồn gốc, quyền sử dụng và manifest | Dữ liệu và quyền: `data_manifest.csv`, giấy phép, tách dev/pool |
| Nguyễn Đại (2A202603072) | SHA-256, dHash, gom nhóm và chạy các ngưỡng | Thuật toán gộp: SHA-256, pHash, DINOv2, ngưỡng trên dev |
| Phan Thanh Hào (2A202603165) | Metadata, quota, observations và bảng lỗ hổng độ phủ | Độ phủ: `quota.csv`, `observations.csv`, ma trận, kế hoạch thu bù |
| Đào Quang Tuấn (2A202603194), trưởng nhóm | Kiểm bằng mắt, validator, báo cáo và demo | Kiểm chứng: cặp gần trùng, GPS, validator, báo cáo, demo |

**Khai báo dùng AI:** Claude Code viết mã, tải dữ liệu, gán nhãn mắt lần đầu và soạn báo cáo. Nhóm kiểm lại quyền sử dụng (`rights_checked_by`), nhãn và số liệu trước khi nộp.


> Bài thử nghiệm trước của nhóm trên 9 ảnh mô phỏng được giữ nguyên trong [bai_cu_mo_phong/](bai_cu_mo_phong/); số liệu hai bài độc lập.
