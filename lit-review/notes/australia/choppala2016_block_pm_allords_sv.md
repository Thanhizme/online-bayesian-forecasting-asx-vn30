# Choppala, Gunawan, Chen, Tran & Kohn (2016/2018) — Bayesian Inference for State Space Models using Block and Correlated Pseudo Marginal Methods

- **Trích dẫn:** Choppala, P., Gunawan, D., Chen, J., Tran, M.-N., & Kohn, R. (2016, v. 04/09/2018). *Bayesian Inference for State Space Models using Block and Correlated Pseudo Marginal Methods.* arXiv:1612.07072 [stat.ME]. (UNSW Business School; University of Sydney Business School.)
- **Link:** https://arxiv.org/abs/1612.07072 ; PDF local `lit-review/papers/australia/tran_2016_block_pm_allords.pdf`
- **Mức đọc:** Đọc abstract, giới thiệu, mục 7 (ứng dụng SV cho All Ords và S&P 500), kết luận; lướt phần lý thuyết CPM/BPM.
- **Ghi chú:** Bài chủ yếu về **phương pháp** (particle MCMC); phần Úc là ví dụ ứng dụng. Nhóm tác giả ở Sydney (Kohn, Tran) — nhóm SMC/variational Bayes mạnh ở Úc, có thể là đầu mối học thuật cho Thanh.

## Câu hỏi
Làm thế nào suy luận Bayes hiệu quả cho mô hình state-space có likelihood không tính được, bằng pseudo-marginal MCMC với particle filter (giảm phương sai log-likelihood ước lượng)?

## Dữ liệu & giai đoạn
- Lợi suất log ngày ×100 của **All Ordinaries Price Index**, **26/11/2002–04/08/2016, T = 3.564** quan sát; và S&P 500 05/01/1970–22/11/2016 (T = 7.832). Nguồn: **Yahoo Finance**.

## Phương pháp
- Mô hình **stochastic volatility** (AR(4) SV theo mục 6.1 của bài) — trạng thái ẩn là log-volatility; tham số (φ, τ²).
- So sánh: PM chuẩn, correlated PM trên nhiễu (disturbance CPM), **block PM (BPM)** — trung bình G ước lượng likelihood độc lập, cập nhật từng block số ngẫu nhiên (tương quan ≈ 1 − 1/G); proposal adaptive random walk hoặc dùng gradient/Hessian.

## Kết quả chính (All Ords)
- Hậu nghiệm: **E(φ) ≈ 0,983**, **E(τ²) ≈ 0,084–0,092** (độ bền volatility rất cao; S&P 500: φ ≈ 0,975).
- Số hạt cần để Var(log L̂) ≈ 1: PM chuẩn **1.600**; disturbance CPM 230; BPM 80 (G=12 lõi).
- Hiệu quả (thời gian × IACT): BPM tốt hơn PM chuẩn **~838 lần**, hơn disturbance CPM ~33 lần; BPM dùng gradient/Hessian: ~1.540 lần.

## Hạn chế
- Batch MCMC (offline), không phải lọc online tham số; không đánh giá dự báo/giao dịch; dùng price index (không cổ tức).

## Liên quan tới dự án
- Xác nhận **volatility All Ords có tính bền cao (φ ≈ 0,98)** → mô hình SV/regime biến động là hợp lý cho Úc; prior cho φ có thể tập trung gần 0,95–0,99.
- Cung cấp benchmark tính toán: particle filter với vài trăm–vài nghìn hạt trên ~3.500 quan sát ngày là khả thi trên laptop.
- Phân biệt: dự án cần **SMC online cho cả trạng thái và tham số** (vd. Liu–West, SMC², particle learning) chứ không chỉ PMCMC batch; bài này là baseline offline để so sánh.
