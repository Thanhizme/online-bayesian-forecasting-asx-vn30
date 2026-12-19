# Ardia, Bluteau, Boudt, Catania & Trottier (2019) — Markov-Switching GARCH Models in R: The MSGARCH Package

- **Trích dẫn:** Ardia, D., Bluteau, K., Boudt, K., Catania, L. & Trottier, D.-A. (2019). Markov-switching GARCH models in R: The MSGARCH package. *Journal of Statistical Software*, 91(4), 1–38. DOI 10.18637/jss.v091.i04.
- **Link:** https://www.jstatsoft.org/article/view/v091i04 (PDF: `papers/regime_backtest/ardia_2019_msgarch.pdf`)
- **Mức đọc:** đọc phần lý thuyết (Mục 1–2) và phần minh hoạ thực nghiệm + backtest (Mục 4, 5); lướt Mục 3 (hướng dẫn code).
- **Liên quan:** Haas, Mittnik & Paolella (2004a) "A New Approach to Markov-Switching GARCH Models", *Journal of Financial Econometrics* 2(4) — CHƯA truy cập (xem manual_download). Ardia, Bluteau, Boudt & Catania (2018) "Forecasting risk with Markov-switching GARCH models: A large-scale performance study", *International Journal of Forecasting* — được bài này dẫn là bằng chứng OOS; CHƯA truy cập.

## Ý chính
- GARCH đơn regime có thể dự báo volatility sai khi có thay đổi regime trong động lực volatility (dẫn Lamoureux & Lastrapes 1990; Bauwens et al. 2014) → cho tham số GARCH đổi theo xích Markov ẩn.
- Đặc tả **Haas et al. (2004a)**: K quá trình GARCH **song song**, mỗi regime một h_{k,t} = h(y_{t−1}, h_{k,t−1}, θ_k) → **tránh path-dependency** (của Gray 1996 / Hamilton–Susmel 1994: phải xét K^T đường volatility).
- Mật độ điều kiện: f(y_t | I_{t−1}) = Σ_i Σ_j p_ij z_{i,t−1} f_D(y_t | s_t = j), z = xác suất lọc Hamilton → **likelihood và xác suất regime đều là one-step-ahead, real-time** (filtered), smoothed chỉ dùng mô tả.
- Đặc tả: sARCH, sGARCH, eGARCH, gjrGARCH, tGARCH × phân phối norm/std/ged và bản skewed (Fernández–Steel); cả "mixture of GARCH" (regime i.i.d.).
- Ước lượng: ML hoặc **Bayes MCMC** (adaptive random-walk Metropolis, prior khuếch tán có cắt theo điều kiện dừng/positivity); định danh bằng sắp xếp theo variance vô điều kiện; DIC để so mô hình. Dự báo mật độ 1 và nhiều bước, VaR, ES; PIT.

## Kết quả minh hoạ
- SMI (chỉ số Thuỵ Sĩ), 2500 quan sát ngày 1990–2000; MS2-GJR-Student-t. Smoothed probability regime 2 (variance cao) gần 1 ở đầu và cuối mẫu.
- **Backtest VaR**: 1000 quan sát OOS, VaR 1 ngày; p-value kiểm định conditional coverage (Christoffersen 1998): GJR-std 0.021 vs MS2-GJR-std 0.084; Dynamic Quantile (Engle & Manganelli 2004): 0.035 vs 0.141 → mô hình đơn regime bị bác bỏ ở mức 5%, MS thì không. (Chỉ là minh hoạ một thị trường, một giai đoạn.)

## Giả định
Mean bằng 0 (phải de-mean trước; không có GARCH-in-mean hay switching mean); xích Markov thuần nhất; K cố định.

## Hạn chế
- Không có switching trong mean → không trực tiếp cho tín hiệu bull/bear theo lợi suất; tín hiệu là **xác suất regime biến động cao** và **dự báo volatility/VaR**.
- Ước lượng có thể không ổn định (nhiều tham số: K × (4–5) + K(K−1)); MCMC phụ thuộc seed/thư viện đại số tuyến tính (tác giả ghi nhận sai khác chữ số thứ 2–3).
- Chỉ R (C++ backend); không có bản Python tương đương chính thức.

## Áp dụng VN/Úc
- Hướng tự nhiên vì Thanh đã vững GARCH: **MS-GARCH là cầu nối** từ GARCH → regime → Bayes (bản MCMC).
- Đề tài đánh giá dự báo: so GARCH vs MS-GARCH (ML) vs MS-GARCH (Bayes) về **predictive log score**, VaR backtest (Kupiec/Christoffersen/DQ), và chiến lược volatility-targeting trên VN-Index/ASX200.
- VN: biên độ giá trần/sàn cắt đuôi phân phối → cân nhắc phân phối có đuôi phù hợp hoặc ghi nhận như hạn chế.
- Số tham số lớn × dữ liệu VN ngắn → bản Bayes có prior giúp ổn định.

## Kiến thức tiên quyết
GARCH (đã có), Hamilton filter, MLE có ràng buộc, MCMC Metropolis cơ bản, VaR backtesting.

## Code/package
R `MSGARCH` (CRAN; GitHub keblu/MSGARCH), R `GAS` (BacktestVaR), R `rugarch`. Python: chưa có package MS-GARCH chuẩn (cần tự cài đặt hoặc gọi R qua `rpy2`).
