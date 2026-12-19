# Diebold (2015) — Comparing Predictive Accuracy, Twenty Years Later: A Personal Perspective on the Use and Abuse of Diebold–Mariano Tests

- **Trích dẫn:** Diebold, F. X. (2015). Comparing predictive accuracy, twenty years later: A personal perspective on the use and abuse of Diebold–Mariano tests. *Journal of Business & Economic Statistics*, 33(1), 1–9. DOI 10.1080/07350015.2014.983236. NBER WP 18391.
- **Bài gốc (chưa truy cập):** Diebold, F. X. & Mariano, R. S. (1995). Comparing predictive accuracy. *JBES*, 13(3), 253–263.
- **Link:** https://www.nber.org/papers/w18391 (PDF: `papers/regime_backtest/diebold_2015_dm.pdf`)
- **Mức đọc:** đọc tóm tắt, Mục 2 (giả định DM & thống kê), lướt Mục 3–4, kết luận.

## Ý chính
- **DM test:** cho hai chuỗi dự báo, loss differential d_t = L(e_{1t}) − L(e_{2t}). **Assumption DM:** d_t dừng hiệp phương sai (mean, autocov không đổi, var hữu hạn). H0: E(d_t) = 0. DM = d̄ / σ̂_{d̄} → N(0,1), với σ̂_{d̄} tính **robust với tự tương quan** (HAC / ước lượng phổ tại tần số 0). Thực chất chỉ là z-test cho trung bình của chuỗi d_t.
- Giả định đặt trên **dự báo**, không trên **mô hình** → hợp lệ cho mọi loss function, dự báo từ bất kỳ nguồn nào.
- **"Abuse":** dùng DM để **so sánh mô hình** trong môi trường pseudo-out-of-sample (West 1996; Clark & McCracken 2001 — phức tạp: phụ thuộc nested/non-nested, sơ đồ ước lượng fixed/rolling/recursive…). Với mục tiêu so mô hình, các thủ tục **toàn mẫu** (LR/Wald/LM, AIC/SIC, marginal likelihood Bayes) đơn giản và mạnh hơn.
- Nhận định quan trọng: niềm tin rằng pseudo-OOS là cách "duy nhất/tốt nhất" để chống overfitting **phần lớn là sai** — vì nhà nghiên cứu vẫn có thể thử nhiều lần trên phần OOS (data mining vẫn xảy ra). Tuy vậy, pseudo-OOS **hữu ích để học về hiệu quả dự báo lịch sử theo giai đoạn**, và có giá trị khi có bất ổn cấu trúc (dẫn Giacomini & Rossi 2010). So sánh real-time đúng nghĩa cần dữ liệu "vintage".

## Áp dụng cho dự án
- Với **dự báo** (volatility, xác suất regime, mật độ lợi suất) giữa các phương pháp trên VN/ASX: DM test với loss = squared error / QLIKE (vol) hoặc −log score (mật độ), HAC SE (Newey–West, lag ~ h−1 hoặc theo quy tắc).
- Trong báo cáo, phân biệt rõ: "so sánh dự báo OOS" (DM/GW hợp lệ) vs "chứng minh mô hình đúng" (cần kiểm định toàn mẫu).
- Với trading trong thị trường có thay đổi cấu trúc, pseudo-OOS vẫn là thước đo trung thực nhất của trải nghiệm nhà đầu tư — nhưng phải kèm nhật ký số lần thử (Diebold nhắc rằng OOS không miễn nhiễm data mining).

## Code/package
Tự cài đặt (vài dòng) hoặc `arch` (HAC), `statsmodels` (Newey–West). R `forecast::dm.test`.
