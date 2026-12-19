# Nystrup, Lindström & Madsen (2020) — Learning Hidden Markov Models with Persistent States by Penalizing Jumps

- **Trích dẫn:** Nystrup, P., Lindström, E. & Madsen, H. (2020). Learning hidden Markov models with persistent states by penalizing jumps. *Expert Systems with Applications*, 150, 113307. DOI 10.1016/j.eswa.2020.113307.
- **Mức đọc:** **chỉ đọc abstract** (qua bản ghi Lund University Publications và kết quả tìm kiếm); full text chưa truy cập (xem manual_download). Nội dung thuật toán dưới đây lấy qua mô tả trong Shu, Yu & Mulvey (2024) — bài đã đọc full.

## Ý chính (abstract + mô tả thứ cấp)
- Ước lượng HMM bằng cách **gom cụm các đặc trưng theo thời gian (temporal features) đồng thời phạt mỗi lần chuyển trạng thái** (jump penalty) — học chuỗi trạng thái và tham số **cùng lúc, nhanh hơn**, và **kiểm soát trực tiếp tần suất chuyển trạng thái**.
- So sánh với spectral clustering và MLE tiêu chuẩn trên mô phỏng và dữ liệu tài chính; ít nhạy với khởi tạo hơn.
- Theo Shu et al. (2024): Nystrup et al. (2020) đưa jump model (Bemporad et al. 2018) vào tài chính, cho thấy JM vượt HMM về **độ chính xác nhận diện và persistence**; thuật toán coordinate descent (cập nhật centroid ↔ dãy trạng thái bằng DP).
- Bài liên quan cùng nhóm (chưa truy cập): Nystrup, Kolm & Lindström (2021) "Feature selection in jump models" (*ESWA* 184, sparse JM); Nystrup, Kolm & Lindström (2020) "Greedy online classification of persistent market states using realized intraday volatility features" (*J. Financial Data Science* 2(3)) — suy luận online.

## Áp dụng
Nền tảng của baseline "jump model" trong dự án; package `jumpmodels` (Python, Apache 2.0) cài đặt JM gốc, continuous JM (Aydınhan et al. 2024), sparse JM (Nystrup et al. 2021) với `predict_online()` / `predict_proba_online()` (theo README GitHub Yizhan-Oliver-Shu/jump-models).
