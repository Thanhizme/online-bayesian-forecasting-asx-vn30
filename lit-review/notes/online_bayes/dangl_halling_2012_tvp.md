# Dangl & Halling (2012) — Predictive Regressions with Time-Varying Coefficients

- **Trích dẫn:** Dangl, T. & Halling, M. (2012). Predictive regressions with time-varying coefficients. *Journal of Financial Economics* 106(1), 157–181. DOI: 10.1016/j.jfineco.2012.04.003. (Đọc working paper 28/10/2011.)
- **Link WP:** https://orbilu.uni.lu/bitstream/10993/57249/1/DanglHallingPaper20111028.pdf — lưu tại `papers/online_bayes/dangl_halling_2012_tvp_predictive_wp.pdf`
- **Mức đọc:** đọc abstract, Mục 2 (DLM + BMA), thiết lập, kết luận; lướt bảng kết quả.

## Ý tưởng chính
Dự báo **excess return tháng S&P 500** bằng **DLM (West & Harrison) với discount factor δ**, đồng thời **trung bình Bayes trên tập biến (2^k − 1 mô hình) và trên lưới δ**. Mọi dự báo out-of-sample tuần tự.

## Mô hình
- `r_{t+1} = X_tᵀθ_t + ν_t`, `θ_t = θ_{t-1} + ω_t`, `ω_t ~ N(0, W_t)`; W_t xác định qua **discount factor** δ (kiểu West–Harrison: `W_t = (1−δ)/δ · C_{t-1}`); δ = 1 ↔ hệ số hằng. V học bằng conjugate → predictive Student-t.
- Lưới δ ∈ {0.96, 0.98, 1.00} (kiểm tra thêm {0.96, 0.97, ..., 1.00}); kết quả không nhạy miễn lưới bao được khoảng biến thiên → d·(2^k − 1) DLM; trọng số hậu nghiệm từ predictive likelihood tích lũy.
- Prior gần như không thông tin; robustness: đặt 50% prior cho mô hình "chỉ hằng số".

## Kết quả
Dữ liệu 1937–2002 (tháng). Mô hình hệ số thay đổi **thắng rõ** cả hồi quy hệ số hằng lẫn trung bình lịch sử; mô hình hệ số hằng gần như không được dữ liệu ủng hộ. Nhà đầu tư mean-variance dùng dự báo này có **utility gain 1,8–5,8%/năm** so với dùng trung bình lịch sử. Khả năng dự báo gắn với chu kỳ kinh tế (risk premium dự báo giảm khi mở rộng, tăng khi suy thoái) và có cả trong giai đoạn mở rộng (khi dùng TVP).

## Giả định / Hạn chế
Gauss có điều kiện; dữ liệu tháng; phí giao dịch chưa được xét chi tiết trong phần đã đọc. Biến dự báo cổ điển (dividend yield...) không có sẵn tần suất ngày cho VN.

## Áp dụng cho trading dữ liệu ngày VN/Úc
- Mẫu thiết kế đánh giá: so sánh **TVP vs hệ số hằng vs historical mean**, đo bằng **utility gain / certainty-equivalent return** và predictive log score.
- Dữ liệu ngày: DLM + discount cho beta động (VN30 so với VN-Index; cổ phiếu ASX so với ASX200), hoặc dự báo return tuần/tháng. Discount cần gần 1 (0.98–0.999). Dùng thêm variance discount để có volatility động rẻ.

## Kiến thức tiên quyết
DLM, Normal–Gamma conjugate, BMA, mean-variance utility.

## Code
Không thấy code công khai được xác minh. R `dlm` (Petris) cho DLM cơ bản; discount phải tự cài.
