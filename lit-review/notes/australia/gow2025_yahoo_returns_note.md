# Gow (2025) — Stock returns on Yahoo Finance (ghi chú kỹ thuật về dữ liệu)

- **Trích dẫn:** Gow, I. D. (2025, 26/02). *Stock returns on Yahoo Finance.* Ghi chú công bố trên trang cá nhân (University of Melbourne). Không peer-reviewed.
- **Link:** https://iangow.github.io/notes/published/yahoo-returns.pdf ; local `lit-review/papers/australia/gow_yahoo_returns_note.pdf`
- **Mức đọc:** Đọc phần tóm tắt và phần phân tích chính (một phần mã R trong PDF bị lỗi font khi trích văn bản).

## Câu hỏi
Cột "Adj Close" của Yahoo Finance được tính thế nào và có cho lợi suất tổng (total return) chuẩn không?

## Phát hiện chính
- Yahoo cung cấp `close` (chỉ điều chỉnh split) và `adjusted` (điều chỉnh split + cổ tức/phân phối lãi vốn).
- Lợi suất từ `adjusted` **không** phải công thức chuẩn r_t = (c_t + d_t)/c_{t−1} − 1, mà tương đương **r_t = c_t/(c_{t−1} − d_t) − 1** (trừ cổ tức khỏi giá hôm trước). Tác giả gọi là "không chính thống" hơn là sai; chênh lệch **nhỏ** nhưng có hệ thống trong ngày giao dịch không hưởng quyền.
- Bài học chung: dữ liệu miễn phí ít được tài liệu hóa; cần **kiểm tra dữ liệu khớp với mô tả**.
- Ticker là định danh công ty kém (thay đổi theo thời gian, bị tái sử dụng; Yahoo thêm hậu tố sàn như `.AX`).

## Liên quan tới dự án (dữ liệu Úc)
- Với cổ phiếu Úc, cổ tức lớn (ngân hàng, BHP; lợi suất cổ tức cao + nửa năm/lần) → ngày giao dịch không hưởng quyền có biến động giá lớn; nên **tự tính total return** từ `close` + chuỗi cổ tức (`yfinance` `actions`) và đối chiếu với `Adj Close`.
- Yahoo **không** chứa franking credits → total return trên Yahoo là "gross" theo kiểu chỉ số accumulation (không franking).
- Không có dữ liệu mã đã hủy niêm yết → survivorship bias (xem Henker et al. 2011).
- Ticker `.AX` có thể bị tái sử dụng/đổi mã sau sáp nhập → cần map định danh cẩn thận khi dựng lịch sử thành phần ASX200.
