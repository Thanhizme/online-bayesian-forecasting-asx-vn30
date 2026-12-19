# Knoblauch & Damoulas (2018) — Spatio-temporal Bayesian On-line Changepoint Detection with Model Selection (BOCPDMS)

- **Trích dẫn:** Knoblauch, J. & Damoulas, T. (2018). Spatio-temporal Bayesian on-line changepoint detection with model selection. *Proceedings of the 35th International Conference on Machine Learning (ICML)*, PMLR 80, 2718–2727. arXiv:1805.05383.
- **Link:** https://arxiv.org/abs/1805.05383 ; https://proceedings.mlr.press/v80/knoblauch18a.html — lưu tại `papers/online_bayes/knoblauch_damoulas_2018_st_bocpd_ms.pdf`
- **Mức đọc:** đọc Mục 1–2 (BOCPDMS), 4 (hyperparameter, pruning, độ phức tạp), 6 (thực nghiệm, kể cả 30 Portfolio và khủng hoảng 2007–08), kết luận; bỏ qua chứng minh Thm. 1.

## Ý tưởng chính
Hợp nhất **Adams–MacKay (AM)** (dự báo một bước, 1 mô hình) và **Fearnhead–Liu (FL)** (nhiều mô hình giữa các changepoint, MAP segmentation) thành **BOCPD with Model Selection**: tại mỗi changepoint, mô hình của đoạn mới được chọn từ một "model universe" M (vd. Bayesian AR với các lag khác nhau, BVAR, spatially structured BVAR). Thuật toán chạy online: dự báo, phân đoạn MAP và xác suất mô hình `p(m_t | y_{1:t})`.

## Mô hình & thuật toán
- Prior: `p(r_t | r_{t-1})` như AM (hazard H); `q(m_t | m_{t-1}, r_t) = 1{m_t = m_{t-1}}` nếu run tiếp tục, `= q(m_t)` nếu r_t = 0.
- Mỗi mô hình m có trí nhớ hữu hạn L (lag) và predictive conjugate (BAR/BVAR Normal–Inverse-Gamma) → đệ quy chính xác tương tự AM cho joint `p(y_{1:t}, r_t, m_t)`.
- **Hyperparameter:** type-II ML online — gradient của evidence `∇p(y_{1:t}, r_t | θ_m)` tính đệ quy (Turner et al. 2009), cập nhật gradient descent online (theo Caron, Doucet & Gottardo 2012). Thay thế: thêm tầng hierarchical (Wilson et al. 2010).
- **Pruning:** giữ R_max run length có xác suất cao nhất (hoặc Stratified Rejection Control của FL) → chi phí **O(T·R_max)**, bộ nhớ hằng.
- Phương sai nhiễu được đưa vào hierarchy Bayes (không cố định như các mô hình GP) → predictive rộng hơn, **robust hơn với outlier**.

## Kết quả
- So với GP-BOCPD (Saatçi, Turner & Rasmussen 2010): MSE/NLL tốt hơn trên dữ liệu đa biến; nhanh hơn >60× mỗi tham số (>270× trên 30 Portfolio).
- **30 Industry Portfolios, return ngày 1975–2008**: tìm lại các changepoint "ground truth" (Asia crisis, dot-com, 9/11...) và thêm nhiều changepoint trong **khủng hoảng 2007–2008** khớp với các sự kiện (BNP Paribas, Bear Stearns, Lehman...); GP-BOCPD chỉ tìm 2. MAP chọn SSBVAR với láng giềng theo tương quan (không chọn láng giềng theo mã ngành SIC).

## Giả định
Conjugate trong mỗi đoạn, hazard hằng, model universe định trước, tham số độc lập giữa các đoạn.

## Hạn chế
Đánh giá changepoint bằng "sự kiện tin tức" là định tính; không có backtest giao dịch. Model universe lớn → chi phí tăng tuyến tính.

## Áp dụng cho trading dữ liệu ngày VN/Úc
- Mở rộng tự nhiên của baseline BOCPD: model universe = {Normal mean 0 phương sai đổi, AR(1), AR(5), hồi quy theo thị trường (beta)} → vừa phát hiện regime vừa biết **cấu trúc nào đang đúng** (vd. giai đoạn momentum ngắn hạn/AR dương ở VN — thị trường nhiều nhà đầu tư cá nhân).
- Đa biến: VN30 constituents hoặc ASX200 sectors → SSBVAR với láng giềng theo tương quan.

## Kiến thức tiên quyết
BOCPD (Adams–MacKay), Bayesian VAR conjugate, type-II ML.

## Code
Tác giả nói code tái lập có trên website tác giả thứ nhất (repo GitHub `alan-turing-institute/bocpdms` — chưa xác minh trực tiếp trong phiên này).
