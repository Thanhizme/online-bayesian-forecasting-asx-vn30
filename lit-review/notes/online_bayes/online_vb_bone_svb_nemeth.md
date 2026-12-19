# Xấp xỉ online & học tham số trong môi trường thay đổi: BONE (2025), Streaming VB (2013), Nemeth–Fearnhead–Mihaylova (2014)

## 1. Duran-Martin, Sánchez-Betancourt, Shestopaloff & Murphy (2025) — BONE
- **Trích dẫn:** Duran-Martin, G., Sánchez-Betancourt, L., Shestopaloff, A. Y. & Murphy, K. (2025). A unifying framework for generalised Bayesian online learning in non-stationary environments. *Transactions on Machine Learning Research* (03/2025). arXiv:2411.10153 (tác giả đã đối chiếu với trang arXiv).
- **Link:** https://arxiv.org/abs/2411.10153 — lưu tại `papers/online_bayes/duranmartin_etal_2025_bone.pdf`
- **Mức đọc:** đọc Mục 1–2 (framework, các lựa chọn M.1–M.3, A.1–A.2), Mục 3 (bảng phân loại), Mục 4 (thí nghiệm, lướt), kết luận.

### Ý tưởng
Khung thống nhất cho **học Bayes online trong môi trường không dừng**: mô hình phân cấp hai tầng với biến phụ ψ_t mô tả tính không dừng. Ba lựa chọn mô hình: (M.1) mô hình đo `p(y_t | θ_t, x_t)` (hồi quy tuyến tính, neural net...); (M.2) **biến phụ** — RL (run length, như BOCPD), RLCC (run length + số changepoint, Wilson et al. 2010), CPL/CPV (vị trí/xác suất thành viên changepoint), hằng (C)...; (M.3) **prior có điều kiện** — prior reset (PR, "quên hết" khi có changepoint), OU (co về prior — trôi dần), LSSM (Kalman), moment-matched reset... Hai lựa chọn thuật toán: (A.1) posterior θ | ψ (conjugate, linear-Gaussian/EKF, VB); (A.2) trọng số trên ψ (rời rạc, liên tục).
- Dự báo: `ŷ_{t+1} = Σ_ψ p(ψ_t | D_{1:t}) ∫ h(θ_t, x_{t+1}) p(θ_t | ψ_t, D_{1:t}) dθ_t`.
- BOCPD = RL + PR + conjugate; Kalman với nhiễu trạng thái = C + LSSM; DMA ≈ hỗn hợp nhiều mô hình với forgetting (khung tương tự).
- Phương pháp mới **RL[1]-OUPR\***: chỉ giữ 1 giả thuyết run length, kết hợp OU (thay đổi dần) và prior reset (thay đổi đột ngột) — xử lý cả drift lẫn jump với chi phí rất thấp.
- Thí nghiệm: dự báo tải điện theo giờ quanh lockdown COVID (3/2020), phân loại có drift tuần hoàn/jump, bandit, hồi quy đuôi dày. Không có thí nghiệm return cổ phiếu (chỉ ví dụ minh họa trong văn bản). Hyperparameter chọn trên 300 quan sát đầu (warm-up) — một mẫu walk-forward đơn giản.
- Code: thư viện Jax https://github.com/gerdm/BONE (nêu trong bài).

### Áp dụng
Bản đồ khái niệm rất tốt cho phần taxonomy của Thanh: mọi phương pháp trong lit review này (BOCPD, DLM-discount, DMA, MSSV) đều đặt được vào trục (M.2, M.3). Gợi ý thí nghiệm rẻ: **so sánh RL-PR (BOCPD) vs C-LSSM (DLM discount) vs RL-OUPR cho beta/volatility động** trên VN30/ASX200.

## 2. Broderick, Boyd, Wibisono, Wilson & Jordan (2013) — Streaming Variational Bayes
- **Trích dẫn:** Broderick, T., Boyd, N., Wibisono, A., Wilson, A. C. & Jordan, M. I. (2013). Streaming variational Bayes. *Advances in Neural Information Processing Systems 26 (NIPS 2013)*. arXiv:1307.6769.
- **Link:** https://arxiv.org/abs/1307.6769 — lưu tại `papers/online_bayes/broderick_etal_2013_streaming_vb.pdf`
- **Mức đọc:** abstract, ý tưởng chính (Mục 2), discussion; lướt thí nghiệm LDA.
- **Ý tưởng:** SDA-Bayes — cập nhật posterior tuần tự theo batch: `p(θ | C_1..C_b) ∝ p(C_b | θ) p(θ | C_1..C_{b-1})`, mỗi bước xấp xỉ bằng một "primitive" (vd. mean-field VB) và **dùng posterior xấp xỉ làm prior cho batch kế tiếp**; với exponential family, phân tán/bất đồng bộ được bằng cộng natural parameters. Khác SVI (cần biết trước kích thước dữ liệu). Thí nghiệm: LDA trên Wikipedia, Nature.
- **Hạn chế cho đề tài:** giả định dữ liệu **dừng/exchangeable** (posterior co lại theo thời gian, không "quên") → không phát hiện regime nếu không thêm forgetting/power prior. Liên quan đến hướng Menictas–Oates–Wand (online semiparametric regression) nhưng ứng dụng tài chính cần kết hợp với cơ chế thay đổi (BONE M.3).

## 3. Nemeth, Fearnhead & Mihaylova (2014) — SMC for State and Parameter Estimation in Abruptly Changing Environments
- **Trích dẫn:** Nemeth, C., Fearnhead, P. & Mihaylova, L. (2014). Sequential Monte Carlo methods for state and parameter estimation in abruptly changing environments. *IEEE Transactions on Signal Processing* 62(5), 1245–1255. DOI: 10.1109/TSP.2013.2296278 (đã xác minh qua Crossref). arXiv:1510.02604.
- **Link:** https://arxiv.org/abs/1510.02604 — lưu tại `papers/online_bayes/nemeth_fearnhead_mihaylova_2014_abrupt.pdf`
- **Mức đọc:** abstract và kết luận.
- **Ý tưởng:** kết hợp phương pháp changepoint Bayes với học tham số tĩnh trong SMC (particle learning) → tham số "tĩnh từng khúc" được học lại nhanh sau mỗi changepoint, từ prior không thông tin. So với Interacting Multiple Model (IMM) filter trong bài toán bám mục tiêu cơ động: tránh bùng nổ tổ hợp mô hình. Hạn chế PL: cần cấu trúc conjugate (gợi ý extended parameter filter).
- **Áp dụng:** khung "tham số tĩnh từng khúc + học online" đúng với regime thị trường (tham số SV đổi sau khủng hoảng); là ý tưởng kết hợp BOCPD × PL cho SV.

## Kiến thức tiên quyết chung
Variational inference (ELBO, mean-field), exponential family/natural parameters, Kalman filter, PL.
