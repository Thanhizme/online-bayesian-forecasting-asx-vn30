# Kim, Shephard & Chib (1998) — Stochastic Volatility: Likelihood Inference and Comparison with ARCH Models

- **Trích dẫn:** Kim, S., Shephard, N. & Chib, S. (1998). Stochastic volatility: Likelihood inference and comparison with ARCH models. *Review of Economic Studies* 65(3), 361–393. DOI: 10.1111/1467-937X.00050.
- **Link:** bản chính thức (paywall) — ghi trong `manual_download/online_bayes.md`. Đã đọc **working paper 1996** cùng tên: https://econwpa.ub.uni-muenchen.de/econ-wp/em/papers/9610/9610002.pdf — lưu tại `papers/online_bayes/kim_shephard_chib_1996_sv_wp.pdf`. File text trích xuất chỉ đến Mục 5.2.
- **Mức đọc:** đọc Mục 1–3 (mô hình, QML, offset mixture), Mục 5.1–5.2 (filtering bằng mô phỏng, diagnostics); không đọc được phần so sánh GARCH cuối (bị cắt trong bản WP trích xuất). Kết luận so sánh SV–GARCH lấy từ phần giới thiệu.

## Ý tưởng chính
Khung **likelihood/Bayes thống nhất cho mô hình SV** dựa trên MCMC: (1) biến đổi `log y_t² = h_t + log ε_t²` thành mô hình tuyến tính trong log-volatility; (2) xấp xỉ phân phối `log χ²_1` bằng **hỗn hợp 7 Normal** (offset mixture, bảng trọng số/mean/variance cố định — Table 4) → mô hình trở thành **conditionally Gaussian state-space** với chỉ số thành phần rời rạc; lấy mẫu **toàn bộ** log-volatility trong một khối bằng simulation smoother; (3) **reweighting** để sửa sai số xấp xỉ → posterior chính xác. Thêm: **particle filter** cho filtering, likelihood và diagnostics; Bayes factor so sánh SV vs GARCH.

## Mô hình
- SV cơ bản: `y_t = β exp(h_t/2) ε_t`, `h_{t+1} = μ + φ(h_t − μ) + σ_η η_t`, ε, η ~ N(0,1) độc lập. Tham số (φ, σ_η, β).
- `log(y_t² + c) = h_t + z_t`, c = 0.001 (offset tránh log 0 khi return = 0 — **quan trọng với VN vì nhiều ngày return = 0 do thanh khoản/trần sàn**), `z_t | ω = i ~ N(m_i − 1.2704, v_i²)`, K = 7.
- QML (Harvey–Ruiz–Shephard 1994): Kalman filter trên `log y_t²` với Var(log ε²) = 4.93 — rẻ nhưng không hiệu quả.

## Filtering bằng mô phỏng (Mục 5)
- Tham số cố định (đặt bằng ước lượng posterior/ML) — **không học online**.
- Thuật toán (lời): giữ M mẫu `h_{t-1}^j`; xấp xỉ `f(h_t | Y_t) ∝ f(y_t|h_t) · (1/M) Σ_j f(h_t | h_{t-1}^j)`; dùng **khai triển Taylor bậc 1** của `log f(y_t|h_t)` quanh dự báo trung bình → proposal Gauss cho từng thành phần; chọn thành phần theo trọng số rồi **accept–reject** để sửa xấp xỉ. Đây là một dạng **auxiliary particle filter** (đặc biệt của gợi ý Pitt 1995, tiền thân Pitt–Shephard 1999).
- Ứng dụng: tỷ giá Sterling/Dollar ngày, M = 2.500 (M = 1.000 vẫn ổn, nhỏ hơn thì thiên lệch đáng kể). Ước lượng posterior φ ≈ 0.976.
- **Diagnostics:** từ filter → phân phối dự báo một bước → **probability integral transform** `u_t = F(y_t | Y_{t-1})` → kiểm tra uniform/normal hóa, correlogram của innovation chuẩn hóa — công cụ đánh giá mô hình online rất hữu ích.

## Kết quả (theo phần đã đọc)
Offset mixture sampler hiệu quả hơn nhiều so với single-move Gibbs; MCEM cho ML kém hiệu quả hơn Bayes; **SV đơn giản fit tương đương GARCH nhiều tham số hơn** (theo tóm tắt ở phần Introduction).

## Hạn chế
MCMC batch (không online); filter cần tham số biết trước; mô hình không leverage, không đuôi dày (có phần mở rộng ở Mục 6 — chưa đọc).

## Áp dụng cho trading dữ liệu ngày VN/Úc
- SV là "bản Bayes/state-space của GARCH" — cầu nối tự nhiên với nền tảng của Thanh. Thí nghiệm gợi ý: **SV + particle filter vs GARCH(1,1)** cho dự báo volatility ngày VN-Index/ASX200, đánh giá bằng predictive log score và hiệu quả volatility targeting.
- Offset c và mixture-of-normals là then chốt cho dữ liệu VN (nhiều return bằng 0).
- Mixture 7 thành phần biến SV thành CDLM → dùng được **Particle Learning** / mixture Kalman filter để học tham số (xem note Carvalho et al. 2010).

## Kiến thức tiên quyết
Gibbs sampling, Kalman filter/simulation smoother, mixture of normals, Bayes factor.

## Code/package công khai
R `stochvol` (Kastner — dùng ASIS + mixture KSC; chưa xác minh chi tiết phiên bản), `particles` (ví dụ SV có sẵn trong tài liệu), PyMC/Stan cho batch SV.
