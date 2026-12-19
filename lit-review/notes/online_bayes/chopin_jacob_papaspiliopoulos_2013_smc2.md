# Chopin, Jacob & Papaspiliopoulos (2013) — SMC²: an efficient algorithm for sequential analysis of state-space models

- **Trích dẫn:** Chopin, N., Jacob, P. E. & Papaspiliopoulos, O. (2013). SMC²: an efficient algorithm for sequential analysis of state space models. *Journal of the Royal Statistical Society: Series B* 75(3), 397–426. DOI: 10.1111/j.1467-9868.2012.01046.x. arXiv:1101.1528.
- **Link:** https://arxiv.org/abs/1101.1528 — lưu tại `papers/online_bayes/chopin_jacob_papaspiliopoulos_2013_smc2.pdf`
- **Mức đọc:** đọc Mục 1 (đầy đủ), Mục 3 (thuật toán, độ phức tạp, tự hiệu chỉnh N_x), Mục 4.1 (ứng dụng S&P 500); lướt phần chứng minh và Supplement.

## Ý tưởng chính
"SMC lồng SMC": một SMC trên không gian tham số θ (N_θ particle, giống **IBIS** của Chopin 2002), mỗi θ-particle mang theo **một particle filter riêng** (N_x particle) trên trạng thái x. PF cho ước lượng **không chệch** của tăng likelihood `p̂(y_t | y_{1:t-1}, θ)` → trọng số θ-particle hợp lệ (random-weight / pseudo-marginal). Khi ESS của θ-particle giảm, làm **resample-move** bằng một bước **PMMH** (Andrieu, Doucet & Holenstein 2010) để làm mới θ → không bị suy biến tham số như filter "nhét θ vào trạng thái". Là "exact approximation": hội tụ đến đúng `p(θ, x_{1:t} | y_{1:t})` khi N_θ → ∞ với bất kỳ N_x ≥ 1 cố định.

## Thuật toán (lời)
Với mỗi t:
1. Với mỗi θ_m: chạy một bước PF (N_x particle) trên y_t → `p̂(y_t | y_{1:t-1}, θ_m)`.
2. Cập nhật trọng số θ_m: `ω_m ← ω_m · p̂(y_t | y_{1:t-1}, θ_m)`.
3. Nếu ESS(ω) < ngưỡng (vd. N_θ/2): resample θ-particle (kèm PF của chúng), rồi **move** mỗi θ bằng PMMH: đề xuất θ* (random walk Gauss khớp moment của quần thể θ hiện tại), chạy lại **toàn bộ PF từ t = 1 đến t** cho θ* → `p̂(y_{1:t}|θ*)`, chấp nhận theo tỉ số MH.
4. **Tự hiệu chỉnh N_x:** nếu tỷ lệ chấp nhận PMMH quá thấp (phương sai log-likelihood ước lượng quá lớn), tăng gấp đôi N_x qua bước "exchange" (sinh PF mới với N_x lớn hơn và đổi trọng số).
- Sản phẩm phụ: evidence `p(y_{1:t})` → **so sánh mô hình tuần tự** (Bayes factor theo thời gian).

## Chi phí
- Bộ nhớ O(N_θ N_x). Bước rejuvenation tại thời điểm t tốn O(t N_θ N_x). Dưới điều kiện hợp lý, rejuvenation xảy ra với tần suất giảm dần, và cần N_x = O(t) → tổng chi phí cỡ **O(N_θ t²)** (so với O(N_θ t) cho IBIS lý tưởng). Bài nói rõ: **"SMC² is a sequential but not an on-line algorithm"** — chi phí tăng theo t. Tác giả cho rằng phân tích online thật sự (sai số MC hằng, chi phí CPU hằng cho mọi thành phần (x_{1:t}, θ)) "may well be an unattainable goal"; các phương pháp sufficient statistics (Storvik, Fearnhead 2002, PL) có bằng chứng số cho thấy cũng suy biến, chỉ chậm hơn.

## Kết quả thực nghiệm
- SV mô phỏng (Lévy-driven SV): SOPF (Kitagawa, nhét θ vào trạng thái) với N = 10⁵ sụp còn 1 particle ở t ≈ 700. Liu–West với N = 2×10⁵, h = 0.1 cho **thiên lệch đáng kể** trên posterior của ξ (trung bình volatility) sau cú nhảy volatility; SMC² chính xác. Mỗi lần chạy 1,5–7 giờ bằng Python thuần trên 1 lõi CPU 2008 (tác giả ước tính tăng tốc 100× khả thi với song song hóa).
- **S&P 500 (03/01/2005–21/12/2007, ~750 ngày)**, log-returns ×10^{5/2}: so sánh SV một nhân tố, đa nhân tố, đa nhân tố + leverage (5 chiều trạng thái, 9 tham số), N_θ = 2000, N_x khởi đầu 100 tăng dần. Log-evidence tuần tự cho thấy **bằng chứng ủng hộ mô hình thay đổi sau cú nhảy volatility (t ≈ 550)** — minh họa trực tiếp ý tưởng "mô hình tốt nhất thay đổi theo regime".

## Giả định
Chỉ cần mô phỏng được `f_θ(x_t|x_{t-1})` và tính được `g_θ(y_t|x_t)` (plug-and-play). Prior hợp lý cho θ.

## Hạn chế
- Không online thật; T = 5.000 ngày có thể tốn hàng giờ–ngày nếu mô hình phức tạp (nhưng với SV 1 nhân tố và code vector hóa/`particles` thì khả thi).
- Nhiều tuning (ngưỡng ESS, proposal PMMH, N_x).

## Áp dụng cho trading dữ liệu ngày VN/Úc
- **"Gold standard" tham chiếu** để kiểm tra các phương pháp rẻ hơn (Liu–West, PL) — tức là một thí nghiệm nghiên cứu có giá trị: "các filter học tham số rẻ có thiên lệch bao nhiêu trên dữ liệu VN-Index/ASX200, và thiên lệch đó có làm hỏng tín hiệu giao dịch không?".
- Dùng log-evidence tuần tự để chọn giữa SV thường, SV + Student-t, SV + leverage, MSSV theo thời gian — liên hệ với Dynamic Model Averaging.
- Walk-forward tự nhiên: posterior tại t chỉ dùng y_{1:t}.

## Kiến thức tiên quyết
Particle filter, importance sampling, MCMC Metropolis–Hastings, ý tưởng pseudo-marginal/PMCMC.

## Code/package công khai
`particles` (Python, Chopin) có module `particles.smc_samplers` cài đặt IBIS và **SMC²** (theo tài liệu thư viện) — nên dùng trực tiếp. R: chưa xác minh.
