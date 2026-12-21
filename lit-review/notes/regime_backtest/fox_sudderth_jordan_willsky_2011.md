# Fox, Sudderth, Jordan & Willsky (2011) — A Sticky HDP-HMM with Application to Speaker Diarization

- **Trích dẫn:** Fox, E. B., Sudderth, E. B., Jordan, M. I. & Willsky, A. S. (2011). A sticky HDP-HMM with application to speaker diarization. *The Annals of Applied Statistics*, 5(2A), 1020–1056. DOI 10.1214/10-AOAS395. arXiv:0905.2592.
- **Link:** https://arxiv.org/abs/0905.2592 (PDF: `papers/regime_backtest/fox_2011_stickyhdp.pdf`)
- **Mức đọc:** đọc một phần (Giới thiệu, Mục 5 mô hình sticky, phần thiết lập prior & kết quả Mục 8, Thảo luận Mục 9); chưa đọc chi tiết các bước Gibbs sampler (Mục 6–7).

## Ý chính
- **HDP-HMM** (Teh et al. 2006): HMM Bayes phi tham số với số trạng thái **không giới hạn**, prior hierarchical Dirichlet process trên các hàng ma trận chuyển → học số regime từ dữ liệu.
- Vấn đề: HDP-HMM gốc **over-segment** — tạo nhiều trạng thái thừa và chuyển qua lại rất nhanh, vì prior không phân biệt tự-chuyển (self-transition) với chuyển sang trạng thái khác.
- **Sticky HDP-HMM:** thêm tham số κ > 0 cộng vào trọng số tự-chuyển: β ~ GEM(γ); π_j ~ DP(α + κ, (αβ + κδ_j)/(α + κ)) → E[π_jk] = (αβ_k + κδ(j,k))/(α + κ). κ = 0 → HDP-HMM gốc. Đặt prior trên ρ = κ/(α+κ) (vd. Beta(500,5) → kỳ vọng tự-chuyển rất cao).
- Nhờ stickiness, có thể dùng **phân phối phát xạ phi tham số** (DP mixture of Gaussians) mà không bị phân mảnh trạng thái.
- Suy luận: **blocked Gibbs sampler** với xấp xỉ cắt cụt (truncation L, vd. L = 15–20) + forward–backward để lấy mẫu toàn bộ chuỗi trạng thái → mixing tốt hơn nhiều so với direct-assignment sampler.
- Xử lý **label switching** khi tóm tắt posterior: chọn mẫu có kỳ vọng Hamming distance nhỏ nhất (label-invariant).

## Kết quả (speaker diarization, NIST RT 2004–2007, 21 cuộc họp)
- Sticky HDP-HMM + DP emissions đạt DER tương đương thuật toán ICSI tốt nhất NIST 2007 (DER 18.37%), trong khi HDP-HMM gốc kém hơn rõ. Khi lấy mẫu tốt nhất trong 5 mẫu khả dĩ nhất mỗi cuộc họp, DER tổng 14.61% (không dùng được trong đánh giá NIST vì yêu cầu 1 segmentation).
- Thừa nhận khó mixing (cuộc họp 16 không hội tụ sau 100,000 vòng lặp).

## Giả định
Chuỗi Markov bậc 1 (thời lượng regime hình học); mức "dính" κ giống nhau giữa các trạng thái; phát xạ độc lập có điều kiện.

## Hạn chế cho tài chính
- **MCMC batch (offline)**, tốn tính toán; nếu refit hằng ngày trong walk-forward thì rất chậm → cần SMC/particle filter hoặc refit định kỳ + filtering (liên quan phần Bayes online, xem `topics/online_bayes_synthesis.md`).
- Mixing kém trong không gian cao chiều; kết quả nhạy với prior (γ, α+κ, ρ, base measure).
- Không phải ứng dụng tài chính — bằng chứng thực nghiệm tài chính phải tìm ở tài liệu khác (vd. các ứng dụng infinite HMM cho lợi suất; chưa xác minh trong review này).

## Áp dụng VN/Úc
- Ứng viên **phương pháp Bayes** tự nhiên: (i) không phải cố định K = 2; (ii) stickiness ↔ jump penalty λ của jump model (cả hai đều là prior/penalty cho persistence) → câu hỏi nghiên cứu: "prior stickiness Bayes có cho tín hiệu bền vững tương đương jump penalty được tune bằng CV không?"
- Phiên bản truncated (L nhỏ, vd. 5) + Gibbs refit hàng tháng + forward filtering hàng ngày là thiết kế khả thi cho dữ liệu ngày VN/ASX.
- Đầu ra posterior (xác suất regime, số regime) cho phép chiến lược tỉ lệ exposure theo xác suất, và đánh giá bằng predictive log score.

## Kiến thức tiên quyết
Dirichlet process (stick-breaking/GEM, Chinese restaurant), HMM forward–backward, Gibbs sampling, label switching. Với nền tảng của Thanh: cần học MCMC cơ bản trước (tham khảo Kim & Nelson 1999; Frühwirth-Schnatter 2006 "Finite Mixture and Markov Switching Models").

## Code/package
Không có package Python "chuẩn" duy trì tốt cho sticky HDP-HMM (các repo nghiên cứu cũ như `pyhsmm` của M. Johnson — chưa kiểm tra tình trạng bảo trì). Bản Bayesian HMM hữu hạn có thể viết bằng `PyMC`/`numpyro` (marginalise trạng thái bằng forward algorithm) hoặc Gibbs tự viết.
