# Tran & Tran (2025) — High-frequency dynamics of the Vietnam stock market

- **Trích dẫn**: Tran, M. H., & Tran, N. M. (2025). High-frequency dynamics of the Vietnam stock market. *VNU Journal of Economics and Business*, 5(2), 51–59. https://doi.org/10.57110/vnu-jeb.v5i2.395 (CC BY-NC)
- **Link**: https://jeb.ueb.edu.vn/index.php/jeb/article/download/395/295/2162 — file `papers/vietnam/tran_tran_2025_hf_dynamics_vn.pdf`
- **Mức đọc**: toàn bài (9 trang).

## Câu hỏi
Hiệu quả dạng yếu, quan hệ volume–giá và mẫu hình volatility trong ngày của VN-Index ở tần suất 1 phút.

## Dữ liệu
160.677 quan sát 1 phút VN-Index (FiinGroup), 2/2022–2/2025.

## Phương pháp
ACF lag 1–20; variance ratio (Lo–MacKinlay) 5/10/15 phút; VAR(2) return–Δlog volume + IRF; volatility trong ngày.

## Kết quả chính
- ACF dương lag 1–4 (lag 1 = 0,1245), âm lag 6–10 (lag 9 = −0,0325) → momentum 1–5 phút, mean reversion 6–10 phút.
- VR = 1,38 (5'), 1,42 (10'), 1,38 (15').
- VAR: AR(1) return 0,1965; volume không dự báo return (p > 0,79); return→volume yếu (p=0,053).
- Volatility trong ngày dạng U biến thể, đỉnh 13:00–14:00.
- Tác giả gán một phần cho biên độ 7% (cắt cực trị, dời điều chỉnh).

## Hạn chế (đánh giá của tôi)
Autocorrelation 1 phút của **chỉ số** phần lớn có thể do **giao dịch không đồng bộ (stale prices)** của cổ phiếu thành phần — không được kiểm soát; không có kiểm định với chi phí giao dịch; tạp chí trong nước, phương pháp mô tả. Kết luận "rejects weak-form efficiency" là quá mạnh.

## Liên quan dự án
Ít liên quan trực tiếp (dự án dùng dữ liệu ngày) nhưng cung cấp: (i) cảnh báo về autocorrelation giả do nonsynchronous trading ở chỉ số → khi dùng VN-Index ngày nên so sánh với VN30F hoặc chỉ số giao dịch được (E1VFVN30 ETF); (ii) bằng chứng kênh retail/momentum ngắn hạn.
