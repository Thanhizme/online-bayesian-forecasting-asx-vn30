# Welch & Goyal (2008) — A Comprehensive Look at the Empirical Performance of Equity Premium Prediction

- **Trích dẫn:** Welch, I. & Goyal, A. (2008). A comprehensive look at the empirical performance of equity premium prediction. *Review of Financial Studies*, 21(4), 1455–1508. DOI 10.1093/rfs/hhm014.
- **Link:** bản tạp chí (trang J. Cochrane): `papers/regime_backtest/welch_goyal_2008.pdf`
- **Cập nhật sau (chưa đọc):** Goyal, Welch & Zafirov (2024), "A Comprehensive 2022 Look at the Empirical Performance of Equity Premium Prediction", *RFS* 37(11), 3490–3557.
- **Mức đọc:** đọc tóm tắt, giới thiệu (tóm tắt kết quả), mô tả dữ liệu và định nghĩa OOS R²/ΔRMSE; lướt các bảng.

## Ý chính
- Hồi quy dự báo EP(t) = γ0 + γ1·x(t−1) + ε(t) với các biến nổi tiếng (D/P, D/Y, E/P, payout, lãi suất & spread, lạm phát, B/M, volatility, I/K, cay, net equity issuance, "kitchen sink" gộp tất cả). S&P 500 1926–2005 (năm từ 1871).
- Kết luận: phần lớn mô hình **không ổn định, thậm chí giả**; nhiều mô hình không còn ý nghĩa ngay cả in-sample; ý nghĩa trước đây thường đến **chủ yếu từ giai đoạn Oil Shock 1973–1975**. OOS kém, và kém **ở cuối mẫu** (không chỉ do power thấp). So với **trung bình lịch sử (prevailing mean)** — benchmark đơn giản — hầu như không biến nào giúp nhà đầu tư market-timing có lãi.
- Công cụ chẩn đoán: OOS R² = 1 − MSE_model/MSE_mean; đồ thị **chênh lệch tổng bình phương sai số tích luỹ (cumulative SSE difference)** theo thời gian để thấy giai đoạn nào mô hình thắng/thua.

## Áp dụng cho dự án
- **Benchmark bắt buộc** cho mọi dự báo lợi suất: trung bình lịch sử (expanding mean); báo cáo OOS R² (Campbell–Thompson) và đồ thị cumulative SSE difference.
- Kỳ vọng thực tế: dự báo **mean** của lợi suất chỉ số là rất khó → đề tài nên đặt trọng tâm vào **dự báo rủi ro/volatility/regime** (nơi có khả năng dự báo thật) và giá trị kinh tế qua điều chỉnh exposure.
- Với VN (thị trường mới nổi, có thể kém hiệu quả hơn), khả năng dự báo có thể khác — nhưng phải chứng minh OOS với cùng tiêu chuẩn.
