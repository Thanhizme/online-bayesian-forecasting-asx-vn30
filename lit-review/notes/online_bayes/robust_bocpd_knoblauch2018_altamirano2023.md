# Robust BOCPD: Knoblauch, Jewson & Damoulas (2018) và Altamirano, Briol & Knoblauch (2023)

## 1. Knoblauch, Jewson & Damoulas (2018) — Doubly Robust Bayesian Inference for Non-Stationary Streaming Data with β-Divergences
- **Trích dẫn:** Knoblauch, J., Jewson, J. & Damoulas, T. (2018). Doubly robust Bayesian inference for non-stationary streaming data with β-divergences. *Advances in Neural Information Processing Systems 31 (NeurIPS 2018)*. arXiv:1806.02261.
- **Link:** https://arxiv.org/abs/1806.02261 — lưu tại `papers/online_bayes/knoblauch_jewson_damoulas_2018_robust_bocpd.pdf`
- **Mức đọc:** đọc phần chính (Mục 1–5, kết luận); bỏ qua phụ lục dài (chứng minh, chi tiết SVI).

### Ý tưởng chính
BOCPD chuẩn dùng posterior Bayes (tương đương tối thiểu hóa KL-divergence) → **một outlier đủ lớn luôn bị coi là changepoint** (ảnh hưởng của quan sát không bị chặn). Thay bằng **General Bayesian Inference (GBI)** với **β-divergence**: "posterior" ∝ prior × exp(−loss_β), trong đó ảnh hưởng của một quan sát tăng rồi **giảm** khi nó đi xa trung bình hậu nghiệm → outlier bị giảm trọng số. "Doubly robust": robust cả cho posterior tham số và posterior changepoint (run length + model).

### Thuật toán / chi tiết
- Áp dụng cho mô hình exponential family, minh họa với Bayesian Linear Regression (BLR) và VAR, trong khung BOCPDMS (Knoblauch & Damoulas 2018).
- Posterior β-D không có dạng đóng → **Structural Variational Inference** (exact khi β → 0), mở rộng bằng SGD giảm phương sai; chi phí tuyến tính theo thời gian, bộ nhớ hằng.
- **Chọn β:** khởi tạo có nguyên tắc trước khi chạy, rồi **tinh chỉnh online bằng tối thiểu hóa predictive loss** — có thể chứng minh một outlier đơn lẻ không bao giờ gây khai báo CP sai (điều không thể dưới KLD).
- Hyperparameter: tối ưu online (Caron et al. 2012); pruning run length.

### Kết quả
- Well-log (giữ nguyên outlier): BOCPD chuẩn có run length MAP = 0 tới 145 lần → **FDR > 90%**; ngay cả MAP segmentation vẫn gán nhầm 8 outlier là CP (FDR > 40%); robust BOCPD: **FDR 0%** (không gán nhầm outlier).
- NOx London (M-open, mô hình sai): BOCPD chuẩn hỏng, β-D cho suy luận hữu ích (phát hiện quanh thời điểm áp dụng phí tắc nghẽn 17/02/2003).
- Code: https://github.com/alan-turing-institute/rbocpdms/ (nêu trong bài, có reproducibility award).

## 2. Altamirano, Briol & Knoblauch (2023) — Robust and Scalable Bayesian Online Changepoint Detection (DSM-BOCD)
- **Trích dẫn:** Altamirano, M., Briol, F.-X. & Knoblauch, J. (2023). Robust and scalable Bayesian online changepoint detection. *Proceedings of the 40th International Conference on Machine Learning (ICML)*, PMLR 202. arXiv:2302.04759.
- **Link:** https://arxiv.org/abs/2302.04759 — lưu tại `papers/online_bayes/altamirano_briol_knoblauch_2023_robust_bocpd.pdf`
- **Mức đọc:** đọc abstract, phương pháp (khái quát), thí nghiệm chính, kết luận; bỏ qua chứng minh.

### Ý tưởng chính
Thay β-divergence bằng **diffusion score matching (DSM)** trong khung generalised Bayes: với exponential family, "posterior" DSM **conjugate, có dạng đóng** (cập nhật bằng đại số đơn giản, không cần variational) → robust **có chứng minh** và nhanh như BOCPD chuẩn; >10× nhanh hơn β-BOCPD. Độ robust điều chỉnh qua ma trận diffusion m (hàm trọng số giảm ảnh hưởng điểm xa).
- Chi phí tổng O(T(p² + d²)).
- Thí nghiệm: dữ liệu giả 600 điểm, 2% outlier, 6 CP — cùng TPR như BOCPD chuẩn nhưng ít false positive hơn nhiều; các ví dụ thực tế (Figure 1 minh họa trên chuỗi giá quanh sự kiện "Twitter Flash Crash" — chưa đọc chi tiết tần suất dữ liệu).
- Code: https://github.com/maltamiranomontero/DSM-bocd (nêu trong bài).
- Hạn chế (tác giả nêu): chưa mở rộng cho mô hình hồi quy (định nghĩa score matching hợp lệ và chứng minh robust thay đổi).

## Áp dụng cho trading dữ liệu ngày VN/Úc (chung cho cả hai)
- Returns ngày có đuôi dày + ngày "sốc" đơn lẻ (tin tức, giới hạn biên độ VN ±7%, ngày đáo hạn phái sinh) → BOCPD chuẩn sẽ báo changepoint giả, gây **turnover và chi phí giao dịch vô ích** nếu tín hiệu dựa trên run length. Robust BOCPD là cải tiến có động cơ kinh tế rõ: **ít changepoint giả → ít giao dịch → chi phí thấp hơn**.
- Thí nghiệm đề xuất: so sánh BOCPD chuẩn (Gauss), BOCPD với likelihood Student-t (cách "mô hình hóa đuôi"), β-BOCPD, DSM-BOCPD về: số CP, độ trễ phát hiện quanh sự kiện đã biết (COVID 3/2020, VN 2022), và hiệu quả chiến lược sau phí.
- Lưu ý: "outlier" trong tài chính có thể là thông tin (đầu một cuộc khủng hoảng) — robust quá mức sẽ **chậm phát hiện** regime mới; β/m là đánh đổi giữa false positive và detection delay → chọn bằng predictive loss trên cửa sổ train.

## Kiến thức tiên quyết
BOCPD, KL-divergence, generalised Bayes (Bissiri, Holmes & Walker 2016), variational inference cơ bản, score matching (cho bài 2023).
