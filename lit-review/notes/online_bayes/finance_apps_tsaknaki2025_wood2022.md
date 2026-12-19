# Ứng dụng tài chính của changepoint online: Tsaknaki–Lillo–Mazzarisi và Wood–Roberts–Zohren

## 1. Tsaknaki, Lillo & Mazzarisi — Bayesian Autoregressive Online Change-Point Detection with Time-Varying Parameters
- **Trích dẫn:** Tsaknaki, I.-Y., Lillo, F. & Mazzarisi, P. *Bayesian autoregressive online change-point detection with time-varying parameters*. arXiv:2407.16376 (v2, 29/09/2025). (Chưa xác minh nơi đăng chính thức.) Bài liên quan cùng nhóm, đã xác minh qua RePEc: Tsaknaki, Lillo & Mazzarisi, "Online learning of order flow and market impact with Bayesian change-point detection methods", *Quantitative Finance* 25(2):307–322 (2025), arXiv:2307.02375 — chưa đọc.
- **Link:** https://arxiv.org/abs/2407.16376 — lưu tại `papers/online_bayes/bocpd_autoregressive_2407.16376.pdf`
- **Mức đọc:** abstract, giới thiệu, kết luận và phần mô tả thực nghiệm; bỏ qua đạo hàm closed-form.

### Ý tưởng & mô hình
Khắc phục giả định **i.i.d. trong mỗi regime** của BOCPD: (i) **MBO(q)** — trong mỗi regime dữ liệu là AR(q) quanh mean của regime, có **UPM (underlying predictive model) dạng đóng với mọi q**; (ii) **Score-Driven MBO(1)** — phương sai và hệ số tự tương quan trong regime thay đổi theo **score-driven / GAS dynamics** (Creal–Koopman–Lucas 2013; Blasques–Koopman–Lucas 2014), giống cách GARCH cập nhật phương sai. Changepoint phát hiện qua posterior run length như Adams–MacKay.

### Kết quả
- Mô phỏng: MBO(1) thắng BOCPD gốc về dự báo và phát hiện CP khi dữ liệu có tự tương quan, kể cả khi động học tham số bị đặc tả sai.
- Bee waggle dance: Score-Driven MBO(1) dự báo tốt nhất (1%); US GNP: so với Markov switching của Hamilton (1989) — nhận diện được các giai đoạn suy thoái, không cần cố định số trạng thái; **order flow NASDAQ (TSLA, MSFT, Δt = 4 phút)**: Score-Driven MBO(1) thắng BOCPD gốc và ARMA về dự báo (kiểm định Diebold–Mariano, 5%).

### Ý nghĩa cho đề tài
Mô hình "regime + GARCH-like trong regime" là cầu nối hoàn hảo cho nền tảng GARCH của Thanh: **BOCPD với GAS/GARCH trong đoạn** cho returns ngày VN/Úc (thay vì i.i.d.). Dùng kiểm định Diebold–Mariano cho so sánh dự báo.

## 2. Wood, Roberts & Zohren — Slow Momentum with Fast Reversion: A Trading Strategy Using Deep Learning and Changepoint Detection
- **Trích dẫn:** Wood, K., Roberts, S. & Zohren, S. (2022). Slow momentum with fast reversion: A trading strategy using deep learning and changepoint detection. *The Journal of Financial Data Science* 4(1), 111–129. DOI: 10.3905/jfds.2021.1.081 (đã xác minh qua Crossref; online 12/2021). arXiv:2105.13727.
- **Link:** https://arxiv.org/abs/2105.13727 — lưu tại `papers/online_bayes/wood_roberts_zohren_2105.13727.pdf`
- **Mức đọc:** abstract, phương pháp CPD module (khái quát), thiết lập backtest, kết quả, kết luận.

### Ý tưởng & phương pháp
Chèn một **module changepoint online dựa trên Gaussian Process** (GP với kernel changepoint, fit trên cửa sổ lookback ngắn) vào **Deep Momentum Network** (LSTM học đồng thời ước lượng trend và position sizing, tối ưu trực tiếp Sharpe). Module xuất **vị trí changepoint và "severity score"** làm feature cho LSTM → mô hình học cách cân bằng **slow momentum** (trend dài) và **fast mean-reversion** quanh các điểm đảo chiều (Correction/Rebound phases).

### Thiết lập & kết quả
- ~50 hợp đồng futures thanh khoản (hàng hóa, cổ phiếu, trái phiếu, FX), dữ liệu Pinnacle CLC 1990–2020; backtest out-of-sample theo cửa sổ 5 năm, **1995–2020**.
- Thêm module CPD → **Sharpe tăng ~1/3** so với DMN không có CPD (và cao hơn nhiều so với TSMOM/MACD cổ điển); lợi ích lớn nhất giai đoạn bất ổn (2015–2020); lookback CPD < 2 tuần đã có lợi ích.
- **Phí giao dịch không đưa vào kết quả chính** (chỉ phân tích thêm ở Appendix C) — hạn chế quan trọng.

### Ý nghĩa cho đề tài
- Tiền lệ rõ ràng nhất cho "**changepoint score → feature/tín hiệu giao dịch**" có backtest. Với dự án Thanh (Bayes, diễn giải được), thay GP-CPD bằng **BOCPD** (rẻ hơn, có xác suất run length) và thay LSTM bằng quy tắc đơn giản (vd. giảm trọng số momentum khi `P(r_t < k)` cao) → câu hỏi nghiên cứu: "phát hiện changepoint Bayes online có cải thiện time-series momentum trên VN30/ASX200 sau phí?".
- Cảnh báo: rủi ro overfitting (deep learning, nhiều hyperparameter) — dự án Thanh nên giữ mô hình ít tham số và ghi lại mọi lần thử.

## Kiến thức tiên quyết
BOCPD; GAS/score-driven models (cho bài 1); time-series momentum, GP regression (cho bài 2).

## Code
Bài 2: tác giả có repo công khai (chưa xác minh link trong phiên này). Bài 1: chưa thấy.
