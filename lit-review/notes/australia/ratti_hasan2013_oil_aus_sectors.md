# Ratti & Hasan (2013) — Oil Price Shocks and Volatility in Australian Stock Returns

- **Trích dẫn:** Ratti, R. A., & Hasan, M. Z. (2013). Oil Price Shocks and Volatility in Australian Stock Returns. *Economic Record*, 89 (S1), 67–83 (doi:10.1111/1475-4932.12034 — số trang theo trí nhớ, **chưa xác minh**). Bản working paper: MPRA Paper No. 49043 (01/2013).
- **Link:** https://mpra.ub.uni-muenchen.de/49043/ ; local `lit-review/papers/australia/ratti_hasan_2013_oil_sectors_mpra.pdf`
- **Mức đọc:** Abstract, dữ liệu, kết quả (GFC, tỷ giá), kết luận.

## Câu hỏi
Cú sốc giá dầu (lợi suất và biến động) ảnh hưởng thế nào tới lợi suất và biến động của 10 ngành GICS trên thị trường Úc?

## Dữ liệu & giai đoạn
- Chỉ số ngành S&P/ASX 200 GICS ngày (XEJ energy, XMJ materials, XNJ, XDJ, XSJ, XHJ, XFJ financials, XIJ, XTJ, XUJ) và S&P/ASX 200; **31/03/2001–31/12/2010, 2.543 quan sát**; Datastream. Dầu: hợp đồng tương lai WTI 1 tháng. Lãi suất phi rủi ro: bank bill 90 ngày. Biến kiểm soát gồm tỷ giá USD/AUD.
- Thống kê: lợi suất thị trường ≈ 3,84%/năm; energy 15,24%/năm, materials 13,94%/năm (cao nhất); lợi suất ngành lệch âm, đuôi dày.

## Phương pháp
**GARCH-M** từng ngành với lợi suất dầu, biến động dầu trong phương trình trung bình và phương sai; biến giả GFC (từ 15/09/2008 v.v.); kiểm định Bai–Perron.

## Kết quả chính
- Thị trường chung: dầu tăng → **lợi suất ASX giảm** (có ý nghĩa); biến động dầu tăng → biến động thị trường giảm.
- **8/10 ngành** đi ngược giá dầu; riêng **energy và materials** tăng khi dầu tăng.
- Ngành tài chính bất thường: biến động dầu tăng → biến động ngân hàng tăng (kênh cho vay/trái phiếu doanh nghiệp liên quan dầu).
- Tỷ giá USD/AUD: tác động lên ngành tài chính không có ý nghĩa (phòng hộ FX rộng rãi).
- **Gãy cấu trúc GFC: Bai–Perron xác định 03/10/2008** (khoảng tin cậy 95%: 26/09–17/10/2008); kết quả về dầu không đổi khi thêm biến giả GFC.
- Đánh đổi rủi ro–lợi suất khác nhau theo ngành (dương: energy, staples; âm: materials, health, utilities).

## Hạn chế
- Hồi quy **cùng ngày lịch** giữa WTI (đóng cửa New York) và ASX (đóng cửa trước đó nhiều giờ) → phần "đồng thời" thực chất là dầu **sau** giờ ASX đóng cửa; cần căn chỉnh thời gian (dùng WTI ngày t−1 cho ASX ngày t) nếu muốn dự báo. Tác giả không bàn vấn đề này.
- Chỉ đến 2010; không có quặng sắt/than (hàng hóa xuất khẩu chính của Úc).

## Liên quan tới dự án
- Xác nhận **dị biệt ngành**: tài nguyên (energy, materials) có độ nhạy hàng hóa ngược dấu với phần còn lại → hệ số covariate hàng hóa phải **theo ngành** và có thể thay đổi theo thời gian.
- Ngày gãy GFC 03/10/2008 là điểm kiểm tra (sanity check) cho mô hình changepoint online trên dữ liệu ASX.
- Cảnh báo căn chỉnh múi giờ áp dụng cho mọi covariate Mỹ/hàng hóa trong dự án.
