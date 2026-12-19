# Aydınhan, Kolm, Mulvey & Shu (2024) — Identifying Patterns in Financial Markets: Extending the Statistical Jump Model for Regime Identification

- **Trích dẫn:** Aydınhan, A. O., Kolm, P. N., Mulvey, J. M. & Shu, Y. (2024). Identifying patterns in financial markets: extending the statistical jump model for regime identification. *Annals of Operations Research*. DOI 10.1007/s10479-024-06035-z. SSRN 4556048.
- **Mức đọc:** **chỉ đọc abstract** (qua bản ghi Princeton và kết quả tìm kiếm); Springer yêu cầu đăng nhập, SSRN chặn tải tự động (xem manual_download). Thêm thông tin thứ cấp từ Shu, Yu & Mulvey (2024).

## Ý chính
- **Continuous statistical jump model (CJM):** tổng quát hoá biến trạng thái rời rạc thành **vector xác suất** trên các regime (trạng thái "mềm") → chuyển regime mượt và được cho là bền hơn JM rời rạc.
- Thêm số hạng phạt mới, **"mode loss"**, đẩy ước lượng xác suất về các đỉnh của simplex (tránh xác suất lưng chừng kéo dài).
- Tác giả báo cáo vượt các mô hình regime-switching truyền thống trong thử nghiệm mô phỏng và thực tế (chi tiết số liệu chưa xác minh).
- Theo Shu et al. (2024): với chiến lược 0/1 (rời rạc), JM và CJM không khác biệt đáng kể; CJM chọn λ theo tiêu chí thống kê (độ chính xác phân loại) trong khi Shu et al. chọn theo Sharpe validation.

## Áp dụng
- Xác suất regime từ CJM cho phép **exposure liên tục** (w_t = P(bull)), so sánh trực tiếp với **xác suất posterior** từ HMM Bayes / particle filter — đây là cầu nối tự nhiên giữa nhánh "jump model" và nhánh "Bayes online" của dự án.
- Cài đặt có trong `jumpmodels` (`ContinuousJumpModel` — tên lớp theo README, chưa kiểm tra API).
