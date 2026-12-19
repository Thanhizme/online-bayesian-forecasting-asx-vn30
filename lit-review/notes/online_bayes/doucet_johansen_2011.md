# Doucet & Johansen (2011) — A Tutorial on Particle Filtering and Smoothing: Fifteen Years Later

- **Trích dẫn:** Doucet, A. & Johansen, A. M. (2011). A tutorial on particle filtering and smoothing: Fifteen years later. Trong D. Crisan & B. Rozovskii (eds.), *The Oxford Handbook of Nonlinear Filtering*, Oxford University Press, tr. 656–704. (Bản tác giả v1.1, 12/2008, sửa lỗi 3/2012.)
- **Link:** https://www.stats.ox.ac.uk/~doucet/doucet_johansen_tutorialPF2011.pdf — lưu tại `papers/online_bayes/doucet_johansen_2011.pdf`
- **Mức đọc:** đọc full Mục 1–4 (HMM, generic SMC, ESS/resampling, SIS/SIR, APF, giới hạn, resample-move, block sampling, Rao-Blackwellised PF); lướt Mục 5 (smoothing) và phần hội tụ.

## Ý tưởng chính
Thống nhất mọi particle filter (bootstrap/SIR, APF, resample-move, block sampling, RBPF) như trường hợp riêng của **một thuật toán SMC tổng quát** lấy mẫu có trọng số từ một chuỗi phân phối mục tiêu `π_n(x_{1:n}) = γ_n(x_{1:n}) / Z_n`. Với filtering: `γ_n = p(x_{1:n}, y_{1:n})`, `Z_n = p(y_{1:n})` (marginal likelihood — dùng cho học tham số và so sánh mô hình).

## Mô hình & thuật toán
- **State-space model / HMM tổng quát:** `X_1 ~ μ`, `X_n | X_{n-1} ~ f(·|x_{n-1})`, `Y_n | X_n ~ g(·|x_n)`. Ví dụ trong bài: HMM hữu hạn trạng thái (regime switching), linear Gaussian (Kalman), **switching linear Gaussian** (Markov switching), **stochastic volatility** `X_n = αX_{n-1} + σV_n`, `Y_n = β exp(X_n/2) W_n`.
- **Đệ quy Bayes:** predict `p(x_n|y_{1:n-1}) = ∫ f(x_n|x_{n-1}) p(x_{n-1}|y_{1:n-1}) dx_{n-1}`; update `p(x_n|y_{1:n}) ∝ g(y_n|x_n) p(x_n|y_{1:n-1})`; `p(y_n|y_{1:n-1}) = ∫ g(y_n|x_n) p(x_n|y_{1:n-1}) dx_n`.
- **SIR / bootstrap filter (lời):** với mỗi particle i, (1) đề xuất `X_n^i ~ q(x_n | y_n, X_{n-1}^i)` (bootstrap: `q = f`); (2) trọng số tăng thêm `α_n = g(y_n|x_n) f(x_n|x_{n-1}) / q(x_n|y_n,x_{n-1})` (bootstrap: `= g(y_n|x_n)`); (3) chuẩn hóa → `W_n^i`; (4) ước lượng `p(y_n|y_{1:n-1}) ≈ Σ W_{n-1}^i α_n^i`; (5) resample nếu `ESS = 1/Σ(W_n^i)^2 < N/2`, ưu tiên **systematic resampling**.
- **Optimal proposal** `p(x_n | y_n, x_{n-1})` với trọng số `p(y_n | x_{n-1})` — khi khả dụng có thể đảo thứ tự resample → sample.
- **APF** (theo Carpenter et al./Johansen–Doucet): SMC trên mục tiêu phụ `p(x_{1:n}|y_{1:n}) p̂(y_{n+1}|x_n)` — "nhìn trước" quan sát kế tiếp để chọn particle sống sót. Cảnh báo: `p̂(y_{n+1}|x_n)` phải **đuôi dày hơn** dự báo thật; dùng `g(y|μ(x_{n-1}))` (điểm ước lượng) có thể làm trọng số không bị chặn → phương sai vô hạn. Quan trọng với returns đuôi dày.
- **Resample-move:** sau resample, áp dụng kernel MCMC bất biến trên cửa sổ trễ L để "rung" particle; **block sampling:** lấy mẫu lại cả khối `x_{n-L+1:n}`.
- **RBPF:** khi một phần trạng thái tuyến tính-Gauss có điều kiện (vd. switching linear Gaussian), dùng Kalman filter cho phần đó, particle cho phần còn lại (chỉ số regime) → giảm phương sai mạnh.

## Thông điệp lý thuyết quan trọng
- **Weight degeneracy** (SIS): trong ví dụ SV với N = 1000, đến bước 50 chỉ còn 1 particle có trọng số đáng kể. Resampling giải quyết vấn đề cho phân phối biên `p(x_n|y_{1:n})`, nhưng gây **path degeneracy**: `p(x_{1:k}|y_{1:n})` với k ≪ n chỉ còn một vài particle phân biệt (Figure 6 — smoothing kém ở đầu chuỗi).
- Dưới điều kiện "quên" (mixing) của mô hình, sai số filtering biên **bị chặn đều theo n**, và phương sai tương đối của ước lượng `p(y_{1:n})` tăng **tuyến tính** theo n (so với hàm mũ của IS thuần) → PF tốt cho filtering và likelihood, nhưng **không** tốt cho ước lượng tham số tĩnh bằng cách nhét tham số vào trạng thái (không có mixing) — dẫn tới Liu–West, Storvik, PL, SMC² (xem notes tương ứng).
- Sai số thường tăng theo hàm mũ với chiều của trạng thái.

## Giả định
Tham số mô hình đã biết (bài tutorial giả định vậy suốt). Mô hình Markov bậc 1, quan sát độc lập có điều kiện.

## Kết quả
Minh họa trên SV mô phỏng (500 điểm): SIS sụp đổ; SIR filter tốt nhưng smoother kém ở đầu chuỗi.

## Hạn chế
Viết năm 2008: thiếu PMCMC (Andrieu et al. 2010), SMC², particle Gibbs, các phát triển online parameter estimation sau này (xem Kantas et al. 2015).

## Áp dụng cho trading dữ liệu ngày VN/Úc
- Khung tham chiếu cho mọi mô hình state-space: SV, Markov-switching SV, TVP-regression phi tuyến. Với ~5.000 quan sát ngày và trạng thái 1–2 chiều, N = 1.000–10.000 particle là đủ rẻ trên laptop.
- Tín hiệu: `E[exp(X_n)|y_{1:n}]` (volatility lọc) → volatility targeting; `P(regime_n = k | y_{1:n})` từ switching model → exposure.
- Dùng `log p̂(y_n | y_{1:n-1})` từng bước làm **predictive log score** cho đánh giá mô hình out-of-sample (xem synthesis).

## Kiến thức tiên quyết
Importance sampling, Monte Carlo cơ bản, Markov chain, Kalman filter (để hiểu RBPF), chút MCMC (cho resample-move).

## Code/package công khai
`particles` (Python, Chopin) cài đặt bootstrap/guided/auxiliary PF, resampling schemes, smoothing; `filterpy` (Kalman & PF cơ bản); `pomp` (R); `nimbleSMC` (R).
