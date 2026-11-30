# Protocol chốt TRƯỚC khi xem ảnh và trước khi chạy thuật toán

1. **Kho:** 15 chuyến KITTI raw × 10 khung liên tiếp, nhịp 0,5 s = 150 ảnh (`pool`). 5 chuyến khác × 10 = 50 ảnh (`dev`). Không chuyến nào thuộc cả hai. Khung bắt đầu chọn ngẫu nhiên, seed 16.
2. **Trục:** `boi_canh` {do_thi, dan_cu, duong_truong, khu_di_bo} × `anh_sang` {nang, diu, dem} = 12 ô.
   - do_thi: phố/giao lộ có cửa hàng, tòa nhà lớn hoặc đèn tín hiệu. dan_cu: đường nhỏ giữa nhà ở. duong_truong: đường ngoài khu nhà, ít/không có nhà sát đường. khu_di_bo: khuôn viên, quảng trường hoặc phố đi bộ, xe không phải đối tượng chính.
   - nang: có bóng đổ sắc nét do nắng. diu: ban ngày, không có bóng đổ sắc nét. dem: ngoài trời tối. Không xác định được: `unknown`.
   - Mỗi khung gán một nhãn; một chuyến có thể thuộc nhiều ô.
3. **Chỉ tiêu:** mỗi ô 2 cảnh độc lập. Mốc đếm ảnh để so (cách báo cáo cũ): mỗi ô 10 ảnh. Báo thêm độ nhạy với mốc 10/20 ảnh và 1/2/3 cảnh.
4. **Cảnh `verified`:** mã chuyến chính thức của KITTI. GPS/thời gian kiểm hai chuyến có trùng nơi (<50 m) hay không.
5. **Gần trùng (bằng mắt):** hai khung cùng nơi, cùng hướng nhìn, cùng các vật thể chính; chỉ khác dịch chuyển nhỏ, gán nhãn khung thứ hai gần như không thêm thông tin. Xe tiến đủ xa để vật thể/cấu trúc chính ở tiền cảnh thay đổi → KHÔNG gần trùng.
6. **Thuật toán gộp:** SHA-256, pHash 64 bit, DINOv2-small (cosine). Ngưỡng chọn trên `dev` bằng cặp đã nhìn, tối đa F1. Nhóm = thành phần liên thông trong cùng kho. Ảnh ghép dùng để nhìn KHÔNG hiện điểm số.
7. **Mẫu kiểm:** dev 45 cặp, pool 60 cặp, phân tầng theo điểm, gồm cặp khác chuyến (thử gộp sai).
