# Doucet, Pitt, Deligiannidis & Kohn (2015) — Số particle cho pseudo-marginal MCMC

- **Trích dẫn:** Doucet, A., Pitt, M. K., Deligiannidis, G. & Kohn, R. (2015). Efficient implementation of Markov chain Monte Carlo when using an unbiased likelihood estimator. *Biometrika* 102(2), 295–313. arXiv:1210.1871.
  - Tập/số/trang Biometrika ghi theo hiểu biết của tôi, **chưa đối chiếu bản ghi thư mục** trong phiên này. Bản đọc là arXiv v4 (13/9/2014).
- **File:** `papers/round5/doucet_etal_2015_1210.1871.pdf` (arXiv, open access).
- **Mức đọc:** đọc toàn văn §1–3 (kết quả và thảo luận), §4 (ứng dụng SV trên S&P 500), phụ lục Table 1 và supplement F (AR(1)+nhiễu). Lướt các chứng minh (§3.2–3.4, phụ lục B–D).

## Bài toán và giả định
- Pseudo-marginal MH: thay likelihood bằng ước lượng không chệch $\hat p_N(y\mid\theta)$ (ví dụ particle filter N hạt). Nhiễu log $Z = \log\hat p_N - \log p$.
- **Assumption 1:** phân phối của Z không phụ thuộc θ. **Assumption 2:** $Z\sim N(-\sigma^2/2, \sigma^2)$ với $\sigma^2 \propto 1/N$ (khớp kết quả CLT của Bérard et al. khi N tỷ lệ với T).
- Mục tiêu: chọn σ (tức N) để cực tiểu **thời gian tính tương đối** $RCT = RIF(\sigma)/\sigma^2$ (chi phí ∝ N ∝ 1/σ²). Vì không tính chính xác được, tối thiểu các **cận trên** dựa trên kernel bao $Q^*$ (Peskun ordering).

## Kết quả chính (số liệu)
- **Khuyến nghị:** chọn N sao cho **độ lệch chuẩn của log-likelihood ước lượng ≈ 1,0** khi MH với likelihood chính xác hiệu quả; **≈ 1,7** khi nó kém hiệu quả; **≈ 1,2** khi không biết (thường gặp).
- Hai kịch bản cực: proposal hoàn hảo $q=\pi$ → $\sigma_{opt} = 0{,}92$ (RCT min 5,36); proposal rất kém → $\sigma_{opt} = 1{,}68$ (RCT min 1,51). Chọn sai: dùng 1,68 trong kịch bản 1 làm RCT tăng 5,36 → 12,73; dùng 0,92 trong kịch bản 2 làm RCT tăng 1,51 → 2,29. Chọn **σ = 1,2**: RCT kịch bản 1 tăng 5,36 → 6,10, kịch bản 2 tăng 1,51 → 1,75 (phạt nhỏ cả hai phía).
- Proposition 5 (supplement): khi IF(h, Q_ex) = 1, $\sigma_{opt} = 0{,}92$; khi IF → ∞ (ở cận uRCT2), $\sigma_{opt}$ tăng tới 1,02. Table 1: khoảng chứa $\sigma_{opt}$ thu hẹp về (1,607; 1,730) khi IF(h/ϱ_ex) lớn.
- **SV hai nhân tố (Chernov et al. 2003 / Huang–Tauchen) trên lợi suất ngày S&P 500**, θ 9 chiều, bootstrap PF: với T = 40, 300, 2700 thì N ≈ 4, 80, 700 cho Var(Z) ≈ 1 (theo chú thích Fig. 2); giả định Gauss của Z chính xác với T = 300 và 2700, lệch đuôi trái với T = 40. Với T = 300, σ tối ưu thực nghiệm **1,2–1,5** (N = 40–60).
- AR(1)+nhiễu (supplement F, T = 300, Kalman cho likelihood đúng): proposal độc lập (ρ = 0) → N tối ưu 43–60 (σ = 1,11 và 0,92); proposal bền (ρ = 0,9) → N ≈ 31 (σ = 1,34).

## Hệ quả cụ thể cho AU-A / VN-A / VN-B
1. **VN-B (bắt buộc):** nếu dùng PMMH để ước lượng (φ, τ, ν, h̄) của SV có giá ẩn, chọn N sao cho sd(log p̂) ≈ **1,2** tại posterior mean (đo bằng ≥ 100 lần chạy PF độc lập ở cùng θ). Ghi trong PREREG: "σ mục tiêu 1,2, chấp nhận 1,0–1,7". Vì N cần tăng **tỷ lệ với T** để giữ σ cố định, với T ≈ 3.000 ngày/mã thì N cỡ vài trăm đến ~1.000 với bootstrap PF (dựa theo T = 2700 → N ≈ 700 cho mô hình SV phức tạp hơn; với SV một nhân tố có thể ít hơn — cần đo).
2. **Censoring làm tăng phương sai Z**: những ngày chạm biên có likelihood dạng xác suất khoảng; bootstrap PF có thể cho trọng số rất lệch. Cần đo σ riêng cho mã có nhiều ngày chạm biên; cân nhắc APF hoặc proposal có điều kiện theo biên (Pitt–Shephard 1999 đã có note).
3. **SMC² (Chopin et al. 2013)** dùng cùng logic: số particle θ-trong cần tăng khi ESS/acceptance của bước PMMH-move giảm. Áp cùng ngưỡng σ ≈ 1–1,7 làm tiêu chí tăng N_x.
4. **AU-A:** không dùng pseudo-marginal (likelihood tính được trong IBIS). Không có hệ quả trực tiếp trừ khi tầng (c) dùng biến ẩn (scale mixture Student-t) — khi đó Gibbs trên biến ẩn, không cần pseudo-marginal.
5. Giả định σ độc lập θ (Assumption 1) có thể vỡ khi θ ở vùng τ lớn; nên báo cáo σ tại vài điểm posterior, không chỉ posterior mean (như Fig. 2 bài làm).
