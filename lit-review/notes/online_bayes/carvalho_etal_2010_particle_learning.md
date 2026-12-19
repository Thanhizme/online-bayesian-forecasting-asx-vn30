# Carvalho, Johannes, Lopes & Polson (2010) — Particle Learning and Smoothing

- **Trích dẫn:** Carvalho, C. M., Johannes, M. S., Lopes, H. F. & Polson, N. G. (2010). Particle learning and smoothing. *Statistical Science* 25(1), 88–106. DOI: 10.1214/10-STS325. arXiv:1011.1098.
- **Link:** https://arxiv.org/abs/1011.1098 — lưu tại `papers/online_bayes/carvalho_etal_2010_particle_learning.pdf`
- **Mức đọc:** đọc full Mục 1–6 (bỏ qua chi tiết phần so sánh với MCMC).

## Ý tưởng chính
Học **tham số tĩnh θ online** cùng với trạng thái, bằng cách đưa **sufficient statistics có điều kiện** `s_t` của θ (và nếu được, sufficient statistics của trạng thái `s_t^x` = trung bình/phương sai Kalman) vào particle, và dùng sơ đồ **resample → propagate** "fully adapted" (thay vì propagate → resample như bootstrap filter).

## Review các bộ lọc học tham số trong bài (rất hữu ích)
- **Thêm θ vào trạng thái (không có động học)**: thất bại — số atom phân biệt của θ giảm dần do resampling (particle impoverishment).
- **Liu & West (2001)**: xấp xỉ `p(θ|y^t)` bằng hỗn hợp Normal `Σ_j N(m^{(j)}, h²V_t)` với shrinkage `m^{(j)} = aθ^{(j)} + (1−a)θ̄`, `a² + h² = 1` (giữ nguyên phương sai) — dùng trong khung APF. Tham số δ (discount) thường 0.95–0.99 → `a = (3δ−1)/(2δ)`. Tổng quát nhưng có xấp xỉ (kernel) → thiên lệch.
- **Storvik (2002)**: nếu `p(θ | x^t, y^t) = p(θ | s_t)` với `s_{t+1} = S(s_t, x_{t+1}, y_{t+1})`, lưu `s_t` trong particle và rút θ từ `p(θ|s_t)` mỗi bước; vẫn là propagate–resample.
- **PL**: như Storvik nhưng resample trước bằng predictive `p(y_{t+1} | z_t)`, rồi propagate `x_{t+1} ~ p(x_{t+1} | z_t, y_{t+1})`.

## Thuật toán PL (lời)
Particle `z_t = (x_t, s_t, θ)` (hoặc `(s_t^x, s_t, θ)`):
1. **Resample** `z_t^{(i)}` với trọng số `w ∝ p(y_{t+1} | z_t^{(i)})` (predictive một bước — phải tính được giải tích).
2. **Propagate trạng thái** `x_{t+1} ~ p(x_{t+1} | z̃_t, y_{t+1})` (posterior có điều kiện — fully adapted, trọng số sau = 1).
3. **Cập nhật sufficient statistics** deterministically `s_{t+1} = S(s̃_t, x_{t+1}, y_{t+1})` (và `s^x_{t+1}` bằng Kalman update).
4. **Rút θ** `~ p(θ | s_{t+1})` (conjugate: Normal–Inverse-Gamma, Beta cho xác suất chuyển regime...).
- Ví dụ local level: `s_{t+1} = s_t + (y², y·x, x², x_{t}², x_{t+1}x_t)`; σ², τ² ~ IG.
- **CDLM (conditionally dynamic linear model)**: `y = F_λ x + N(0,V_λ)`, `x' = G_λ x + N(0,W_λ)` với λ là biến phụ (rời rạc Markov → **Markov switching**, hoặc liên tục → Student-t/scale mixture). PL tổng quát hóa **mixture Kalman filter** (Chen & Liu 2000) có học tham số.
- **Ví dụ 2 (rất gần đề tài):** dynamic factor model với loading thay đổi theo **Markov switching 2 regime**; tham số `(β1, β2, σ², τ², p, q)` học online (prior Beta cho p, q). Hình 1–2: lọc được `P(λ_t = 1 | y^t)` và hội tụ tham số.
- **Model monitoring:** `p^N(y_{t+1}|y^t) = (1/N) Σ p(y_{t+1} | (x_t, θ)^{(i)})` → marginal likelihood tuần tự → **Bayes factor tuần tự** giữa các mô hình — tức là predictive log score miễn phí.
- **Smoothing:** backward sampling kiểu Godsill–Doucet–West, O(TN²).

## Kết quả
Mô phỏng: PL tốt hơn đều so với BF, fully-adapted BF, APF (log relative MSE của quantile), và tốt hơn Liu–West (δ = 0.95, N = 2000), nhất là khi tỷ lệ signal/noise τ/σ nhỏ (đây là trường hợp của returns tài chính!). Dùng state sufficient statistics (Rao-Blackwellisation) giảm Monte Carlo error khi N nhỏ.

## Giả định
- Cần `p(y_{t+1} | z_t)` và `p(x_{t+1} | z_t, y_{t+1})` tính được giải tích, và θ có cấu trúc **conditional sufficient statistics** (conjugate). SV chuẩn không thỏa trực tiếp → cần mixture approximation (KSC 1998) để thành CDLM.

## Hạn chế (quan trọng — tự tổng hợp)
- PL vẫn là particle filter trên không gian `(x, s)`; vì `s_t` phụ thuộc toàn bộ quỹ đạo `x_{1:t}`, **path degeneracy vẫn ảnh hưởng tới p(θ|y^t)** trên chuỗi dài: Monte Carlo error tích lũy theo t. Bài thừa nhận "choice of N... depends on the speed of Monte Carlo accumulation error... has to be analyzed case-by-case". Kantas et al. (2015) và Chopin et al. (thảo luận "On particle learning", arXiv:1006.0554) chỉ ra vấn đề này. Với T = 5.000 ngày cần kiểm tra bằng nhiều lần chạy độc lập và so với MCMC/SMC².
- Mô phỏng trong bài chỉ T = 100–1.000.

## Áp dụng cho trading dữ liệu ngày VN/Úc
- Khung tự nhiên cho: (i) **TVP-regression / beta động** với σ², τ² học online; (ii) **Markov-switching mean/variance** của returns với xác suất chuyển học online → tín hiệu `P(λ_t = bear | y^t)`; (iii) SV qua mixture-of-normals (CDLM).
- Rẻ: O(N) mỗi bước; N = 5.000–20.000 × 5.000 ngày khả thi trên laptop (NumPy vector hóa).
- Kiểm tra độ ổn định: chạy 20 seed, vẽ dải posterior của θ theo thời gian.

## Kiến thức tiên quyết
Conjugate priors (Normal–Inverse-Gamma, Beta–Bernoulli), Kalman filter, APF, Markov switching.

## Code/package công khai
Chưa xác minh package Python/R chính thức cho PL. Có thể tự cài trên nền NumPy (thuật toán ngắn) hoặc dùng `particles` cho phần filter. Thảo luận phê bình đã xác minh: Chopin, Iacobucci, Marin, Mengersen, Robert, Ryder & Schäfer, "On Particle Learning", arXiv:1006.0554.
