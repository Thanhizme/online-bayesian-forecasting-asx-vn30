# Kantas, Doucet, Singh, Maciejowski & Chopin (2015) — On Particle Methods for Parameter Estimation in State-Space Models

- **Trích dẫn:** Kantas, N., Doucet, A., Singh, S. S., Maciejowski, J. & Chopin, N. (2015). On particle methods for parameter estimation in state-space models. *Statistical Science* 30(3), 328–351. DOI: 10.1214/14-STS511. arXiv:1412.8695.
- **Link:** https://arxiv.org/abs/1412.8695 — lưu tại `papers/online_bayes/kantas_etal_2015_parameter_estimation.pdf`
- **Mức đọc:** đọc abstract, intro, cấu trúc phân loại, mục artificial dynamics, thí nghiệm (Fig. 4–7) và kết luận; lướt các mục ML offline (gradient/EM) chi tiết.

## Ý tưởng chính
Review hệ thống các phương pháp particle để ước lượng **tham số tĩnh θ** trong state-space model, chia theo hai trục: **Bayes vs Maximum Likelihood** và **offline (batch) vs online**. Thông điệp: PF chuẩn hoạt động tốt cho trạng thái nhưng **thất bại với θ** vì path degeneracy; cần thuật toán chuyên biệt, và **online Bayes cho θ vẫn là bài toán mở**.

## Taxonomy (tóm tắt)
| | Offline / batch | Online |
|---|---|---|
| **ML** | Gradient ascent với score ước lượng bằng particle smoother; EM với particle smoother (forward filtering–backward smoothing, two-filter; O(N²T) hoặc O(NT) với kỹ thuật đặc biệt) | Online gradient (recursive ML) dùng forward smoothing O(N²)/bước; online EM — hội tụ chậm, hợp dữ liệu lớn |
| **Bayes** | **PMCMC** (PMMH, particle Gibbs — Andrieu et al. 2010): chính xác, đắt (PMMH hiệu quả cỡ O(T²)/iteration) | (i) **artificial dynamics** `θ_{n+1} = θ_n + ε_{n+1}` (Kitagawa), **kernel shrinkage** (Liu–West) — thiên lệch khó định lượng; (ii) **particle + MCMC moves dùng sufficient statistics** (Gilks–Berzuini, Fearnhead 2002, Storvik 2002, PL) — vẫn suy biến; (iii) SMC² (sequential nhưng không online) |

## Kết quả thực nghiệm quan trọng
- Mô hình đơn giản (linear Gaussian / AR(1)+noise, ground truth tính bằng Kalman trên lưới): **particle method với MCMC moves dùng sufficient statistics** (loại Storvik/PL), N = 5000, 50–100 lần chạy độc lập: posterior của ρ **sai lệch nhất quán**, của σ² tốt hơn nhưng **phương sai giữa các lần chạy tăng khi T tăng** (Fig. 4–5 đến n = 50.000). Ngay cả N = 7,5×10⁴–6×10⁵ với T = 1000 vẫn không bằng particle Gibbs (N = 50, vài nghìn vòng).
- Kết luận nguyên văn ý: các phương pháp online Bayes hiện có "should not be ruled out, but should be used cautiously, as they can provide unreliable results even in simple scenarios".

## Giả định
SSM Markov bậc 1, có thể mô phỏng/đánh giá mật độ; mô hình "forgetting" để PF ổn định.

## Hạn chế
Thí nghiệm chủ yếu trên mô hình đồ chơi; không có ứng dụng tài chính thực. Viết năm 2015 (trước các tiến bộ như nested/online SMC², particle filter có differentiable resampling...).

## Áp dụng cho trading dữ liệu ngày VN/Úc
- **Hệ quả thiết kế đề tài:** với ~5.000 quan sát ngày, hướng an toàn là (a) mô hình có lọc **chính xác** (BOCPD, DLM/Kalman với discount, HMM rời rạc) + học hyperparameter bằng tối đa hóa evidence trên cửa sổ huấn luyện; hoặc (b) PF cho trạng thái + θ ước lượng **offline** trên cửa sổ train (PMMH/SMC²), cập nhật lại định kỳ (re-fit hàng tháng/quý) — tức là "online theo trạng thái, batch theo tham số" trong walk-forward. Đây là cách đúng với nguyên tắc chống look-ahead.
- Nếu muốn nghiên cứu học θ online (Liu–West/PL), **phải** có thí nghiệm kiểm tra sai lệch so với SMC²/PMCMC trên cùng dữ liệu — chính là một đóng góp nghiên cứu nhỏ có giá trị.
- Thực tế tài chính: tham số không thực sự tĩnh → "artificial dynamics"/discount có thể được diễn giải như **mô hình tham số thay đổi chậm** (đổi thiên lệch lấy khả năng thích nghi) — liên hệ DLM discount factor và DMA forgetting.

## Kiến thức tiên quyết
PF, MCMC, EM, score function/Fisher identity, smoothing.

## Code/package công khai
`particles` (PMMH, particle Gibbs, SMC², smoothing); R `pomp` (iterated filtering/IF2, PMCMC); `nimbleSMC`.
