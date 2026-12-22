# Đề tài 10: Phân khúc khách hàng dựa trên dữ liệu giao dịch

Phân khúc khách xem phim hành động chiếu rạp bằng RFM (Recency, Frequency, Monetary) và K-Means.

## Dữ liệu

`ve_phim_hanh_dong_chieu_rap.csv`: 3.366 giao dịch, 500 khách hàng, từ 12/01/2024 đến 31/12/2025.

Đây là **dữ liệu mô phỏng**. Tên phim là thật, còn khách hàng, giao dịch, suất chiếu và giá vé là giả định (do chương trình tự sinh). Không phải dữ liệu của rạp nào.

| Cột | Ý nghĩa |
|---|---|
| TransactionID | Mã giao dịch |
| CustomerID | Mã khách hàng |
| InvoiceDate | Ngày giao dịch |
| ShowTime | Giờ chiếu |
| MovieTitle | Tên phim |
| Format | 2D, 3D hoặc IMAX |
| Quantity | Số vé |
| TicketPrice | Giá một vé (VND) |
| SnackAmount | Tiền bắp nước (VND) |
| TotalAmount | Quantity x TicketPrice + SnackAmount (VND) |
| Channel | Quầy hoặc Ứng dụng/Web |
| City | Thành phố |
| PaymentMethod | Cách thanh toán |

## Các file

| File | Công dụng |
|---|---|
| `ve_phim_hanh_dong_chieu_rap.csv` | Dữ liệu giao dịch |
| `rfm_co_ban.py` | Code phân tích (pandas, NumPy, matplotlib), khoảng 200 dòng |
| `rfm_colab.ipynb` | Cùng code, dành cho Google Colab |
| `rfm_sinh_vien.py` | Bản ngắn hơn, dùng phép tính NumPy gộp |
| `rfm_web.html` | Trang web chạy trên trình duyệt, nhấp đúp để mở |
| `tao_du_lieu.py` | Code sinh dữ liệu mô phỏng |

## Cách chạy

**Trên máy:** đặt `rfm_co_ban.py` cùng thư mục với file CSV, rồi chạy:

```
pip install pandas numpy matplotlib
python rfm_co_ban.py
```

**Trên Google Colab:** tải `rfm_colab.ipynb` lên Colab, chọn Runtime, Run all, rồi tải file CSV lên khi có yêu cầu.

**Trang web:** mở `rfm_web.html` bằng Chrome hoặc Edge. Có thể nạp file CSV khác (cần cột CustomerID, TransactionID hoặc Invoice, InvoiceDate, TotalAmount).

Chạy xong có `rfm_ket_qua.csv`, `so_sanh_nhom.csv` và `bieu_do.png`.

## Các bước phân tích

1. Đọc, kiểm tra và làm sạch dữ liệu (bỏ dòng trùng, dòng thiếu, tiền không dương).
2. Tính RFM cho từng khách, mốc tính là ngày sau giao dịch cuối cùng:
   - Recency: số ngày từ lần mua gần nhất đến mốc.
   - Frequency: số giao dịch.
   - Monetary: tổng tiền chi.
3. Lấy log (`log1p`) rồi chuẩn hoá về trung bình 0, độ lệch chuẩn 1.
4. Phân nhóm bằng K-Means tự viết với NumPy, thử k từ 2 đến 8.
5. Chọn k theo biểu đồ Elbow và điểm Silhouette cao nhất.
6. So sánh các nhóm và vẽ biểu đồ.

## Kết quả (k = 4, Silhouette = 0,49)

| Nhóm | Số khách | Recency (ngày) | Frequency | Monetary (VND) | % doanh thu | Đặt tên gợi ý |
|---|---|---|---|---|---|---|
| 1 | 96 | 31,1 | 15,3 | 4.452.917 | 48,9% | Khách trung thành |
| 2 | 183 | 203,6 | 8,0 | 1.978.306 | 41,4% | Có nguy cơ rời bỏ |
| 3 | 75 | 414,1 | 1,9 | 385.667 | 3,3% | Đã ngủ đông |
| 4 | 146 | 31,3 | 1,9 | 381.918 | 6,4% | Khách mới, ít mua |

Số thứ tự nhóm do K-Means gán nên có thể khác nhau giữa các lần chạy và giữa code với trang web. Hãy đặt tên theo số liệu của từng nhóm, không theo số thứ tự.

## Nhận xét

- Nhóm 1 chỉ chiếm khoảng 19% số khách nhưng mang gần một nửa doanh thu, cần giữ chân bằng ưu đãi thành viên.
- Nhóm 2 mua nhiều nhưng đã lâu chưa quay lại, nên gửi ưu đãi nhắc quay lại sớm.
- Nhóm 4 mới mua gần đây, cần khuyến khích mua lần thứ hai.
- Nhóm 3 giá trị thấp, chỉ nên chăm sóc với chi phí nhỏ.

Kết quả đến từ dữ liệu mô phỏng nên chỉ dùng để minh hoạ phương pháp.
