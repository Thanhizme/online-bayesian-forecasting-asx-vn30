# Adams & MacKay (2007) — Bayesian Online Changepoint Detection (BOCPD)

- **Trích dẫn:** Adams, R. P. & MacKay, D. J. C. (2007). *Bayesian Online Changepoint Detection*. arXiv:0710.3742 [stat.ML] (technical report, Cavendish Laboratory, Cambridge).
- **Link:** https://arxiv.org/abs/0710.3742 — PDF lưu tại `lit-review/papers/online_bayes/adams_mackay_2007_bocpd.pdf`
- **Mức đọc:** đọc full (bài ngắn ~7 trang).

## Ý tưởng chính
Thay vì phân đoạn hồi cứu (retrospective segmentation), bài toán được đặt dưới dạng **lọc dự báo nhân quả (causal predictive filtering)**: tính phân phối hậu nghiệm của **run length** `r_t` = số bước kể từ changepoint gần nhất, chỉ dùng dữ liệu đến `t`. Dữ liệu được giả định chia thành các đoạn (product partition), trong mỗi đoạn i.i.d. với tham số `η_ρ`, các tham số giữa các đoạn độc lập.

## Mô hình & thuật toán
- Dự báo biên: `P(x_{t+1} | x_{1:t}) = Σ_{r_t} P(x_{t+1} | r_t, x_t^{(r)}) P(r_t | x_{1:t})`.
- Đệ quy: `P(r_t, x_{1:t}) = Σ_{r_{t-1}} P(r_t | r_{t-1}) P(x_t | r_{t-1}, x_t^{(r)}) P(r_{t-1}, x_{1:t-1})`.
- Prior chuyển trạng thái chỉ có 2 khả năng: `r_t = r_{t-1}+1` với xác suất `1 − H(r_{t-1}+1)`, hoặc `r_t = 0` với xác suất `H(r_{t-1}+1)`; `H` là **hazard function**. Nếu khoảng cách giữa các changepoint là hình học với thang thời gian λ thì `H = 1/λ` (hằng số, không nhớ).
- Với mô hình **conjugate-exponential**, mỗi giả thuyết run length chỉ cần lưu sufficient statistics `(ν, χ)`; cập nhật: `ν^{(r+1)} = ν^{(r)} + 1`, `χ^{(r+1)} = χ^{(r)} + u(x_t)`. Predictive cho Normal–Gamma là Student-t.
- **Pseudo-code bằng lời:** (1) khởi tạo `P(r_0=0)=1`; (2) nhận `x_t`; (3) với mỗi giả thuyết run length, tính xác suất dự báo `π_t^{(r)}` của `x_t` (Student-t); (4) "growth": nhân khối xác suất cũ với `π·(1−H)`, dịch lên run length +1; (5) "changepoint": cộng tất cả `khối·π·H` dồn về `r_t = 0`; (6) chuẩn hóa → `P(r_t | x_{1:t})`, đồng thời có evidence `P(x_{1:t})`; (7) cập nhật sufficient statistics, thêm giả thuyết mới từ prior; (8) dự báo `x_{t+1}` bằng hỗn hợp theo `P(r_t|x_{1:t})`.
- **Chi phí:** O(t) bộ nhớ và thời gian mỗi bước (O(T²) tổng); cắt bỏ đuôi có khối < 1e-4 → trung bình O(E[r]) mỗi bước.

## Giả định
- Tham số trước/sau changepoint độc lập (không có "nhớ" regime cũ — khác HMM có regime lặp lại).
- Trong một đoạn dữ liệu i.i.d. (không có tự tương quan, không có GARCH trong đoạn).
- Hazard cố định và hyperparameter của prior đã biết (bài không học chúng).

## Kết quả
- Well-log (4050 điểm, đổi mean), **Dow Jones daily returns 1972–1975** (mean 0, phương sai từng khúc — đúng dạng bài toán volatility regime; prior Gamma(1, 1e-4) cho precision, λ_gap = 250), coal mine disasters (Poisson). Kết quả là định tính: run length giảm về 0 gần các sự kiện (Watergate, OPEC embargo, Nixon từ chức). Không có đánh giá định lượng / backtest.

## Hạn chế
- Nhạy với hazard rate và prior (không học online trong bài gốc — xem Wilson et al. 2010, Turner et al. 2009, Knoblauch & Damoulas 2018).
- Không robust với outlier: một return đuôi dày có thể kích hoạt changepoint giả (xem Knoblauch, Jewson & Damoulas 2018; Altamirano et al. 2023).
- Giả định i.i.d. trong đoạn bỏ qua volatility clustering; với returns ngày, thực chất đây là mô hình "volatility hằng từng khúc".

## Áp dụng cho trading dữ liệu ngày VN/Úc
- Rất phù hợp làm **baseline đầu tiên**: mô hình Normal với mean 0 và precision Gamma trên log-return ngày VN-Index/ASX200 → xác suất `P(r_t < k | x_{1:t})` (changepoint gần đây) hoặc phương sai dự báo → tín hiệu giảm exposure (volatility targeting có điều kiện regime).
- ~2.500–6.000 quan sát: chi phí O(T²) không đáng kể, kể cả không cắt đuôi.
- Với VN: biên độ giá ±7% (HOSE) làm returns bị kiểm duyệt — cần lưu ý giả định Normal/Student-t.
- Có thể đặt mô hình hồi quy Bayes (Normal–Inverse-Gamma) trong mỗi đoạn để có "BOCPD cho hồi quy" (beta thị trường thay đổi).

## Kiến thức tiên quyết
Conjugate prior (Normal–Gamma, Student-t predictive), exponential family, xác suất có điều kiện, khái niệm hazard function.

## Code/package công khai
- `bayesian_changepoint_detection` (Python, J. Kulick) và nhiều repo tham chiếu; mã MATLAB gốc của Adams trên trang tác giả (chưa kiểm tra lại link). R: `ocp` package (CRAN). Thuật toán đủ đơn giản để tự viết ~50 dòng.
