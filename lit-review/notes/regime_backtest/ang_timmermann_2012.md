# Ang & Timmermann (2012) — Regime Changes and Financial Markets

- **Trích dẫn:** Ang, A. & Timmermann, A. (2012). Regime Changes and Financial Markets. *Annual Review of Financial Economics*, 4, 313–337. Bản working paper: NBER WP 17182 (06/2011).
- **Link:** https://www.nber.org/papers/w17182 (PDF: `papers/regime_backtest/ang_timmermann_2012.pdf`)
- **Mức đọc:** đọc full (bản NBER WP, 34 trang gồm bảng/hình).
- **Loại:** survey — tài liệu nhập môn tốt nhất cho Markov-switching trong tài chính.

## Ý chính
- Thị trường thay đổi hành vi đột ngột và hành vi mới **kéo dài** nhiều kỳ → mô hình regime-switching (Markov-switching, MS) phù hợp.
- Regime do kinh tế lượng xác định thường trùng với thay đổi chính sách/quy định (vd. Fed 1979–82), bull/bear, giai đoạn biến động cao/thấp.
- Mixture các phân phối chuẩn có điều kiện → tái tạo fat tails, skewness, volatility clustering, tương quan tăng khi thị trường giảm (exceedance correlation kiểu Longin–Solnik — GARCH bất đối xứng không tái tạo được, theo Ang & Bekaert 2002a).
- **Phát hiện thực nghiệm then chốt (Table 1, S&P500 excess return tháng 1953–2010, 2 regime, MLE):** regime được nhận diện chủ yếu **bởi volatility**, không phải bởi mean: test µ0 = µ1 p-value = 0.106 (không bác bỏ), test σ0 = σ1 p-value = 0.016. σ ≈ 4.89%/tháng (regime biến động cao) vs 2.45%/tháng; µ ≈ 0.33% vs 0.90%/tháng; xác suất ở lại P = 0.977, Q = 0.951. Regime biến động cao có mean thấp ("bear").
- Kurtosis do mô hình tạo ra: skew −0.09, kurt 3.62; tự tương quan bậc 1 của bình phương lợi suất là 0.77 → regime tự tạo ra volatility persistence mà không cần GARCH.
- Ví dụ mô phỏng filtering (p00 = 0.95, p11 = 0.80): xác suất lọc (filtered) bám regime khá tốt nhưng **có lúc bỏ lỡ chuyển regime và có báo động giả** → nhấn mạnh độ khó khi theo dõi regime **real-time**.
- Smoothed probability Pr(s_t | I_T) dùng toàn bộ mẫu → chỉ dùng để mô tả ex post; giao dịch phải dùng filtered Pr(s_t | I_t).

## Mô hình
y_t = µ_{s_t} + φ_{s_t} y_{t−1} + σ_{s_t} ε_t, s_t là xích Markov bậc 1 với ma trận chuyển P (có thể time-varying transition probabilities, TVTP, phụ thuộc biến z_t qua logit/probit — Diebold, Lee & Weinbach 1994; Filardo 1994). Biến thể: change-point (Chib 1998) với regime không lặp lại (ma trận chuyển tam giác trên).
Ước lượng: MLE / EM (Hamilton filter) hoặc Gibbs sampling (Albert & Chib 1993; Kim & Nelson 1999).

## Giả định
Số regime cố định (thường 2); xích Markov thuần nhất; phân phối điều kiện chuẩn trong mỗi regime; tham số hằng theo thời gian.

## Hạn chế (tác giả nêu)
- Chọn số regime khó: kiểm định LR không theo χ² (tham số nuisance không định danh dưới H0 — Davies 1977, Hansen 1992, Cho & White 2007). Thực tế thường cố định k = 2.
- Mean theo regime rất khó ước lượng (ít quan sát mỗi regime).
- Bằng chứng phần lớn in-sample; khả năng dự báo của biến dự báo lợi suất suy giảm từ 1990s (dẫn Welch & Goyal 2008).

## Ứng dụng cho VN/Úc (dữ liệu ngày)
- Dữ liệu ngày → nhiều quan sát hơn mỗi regime, nhưng nhiễu lớn hơn; regime ngày thường "nhảy" quá nhiều (xem Nystrup et al. 2020 → jump model).
- Kỳ vọng: regime trên VN-Index/ASX200 cũng chủ yếu phân biệt bởi volatility; đừng kỳ vọng tách được mean. Tín hiệu giao dịch nên dựa trên **xác suất regime biến động cao** (giảm exposure), không dựa trên mean dự báo.
- Với VN: nên thử mô hình change-point (regime không lặp lại) vì thị trường thay đổi cấu trúc (biên độ dao động, T+2.5 → T+2, dòng tiền nhỏ lẻ).

## Kiến thức tiên quyết
Xích Markov, MLE, thuật toán EM / Hamilton filter (forward algorithm), Bayes rule cho filtering.

## Code/package
`statsmodels.tsa.regime_switching.MarkovRegression / MarkovAutoregression` (Python), `hmmlearn`, R `MSwM`.
