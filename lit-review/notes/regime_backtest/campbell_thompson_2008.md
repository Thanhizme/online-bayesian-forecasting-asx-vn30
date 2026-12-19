# Campbell & Thompson (2008) — Predicting Excess Stock Returns Out of Sample: Can Anything Beat the Historical Average?

- **Trích dẫn:** Campbell, J. Y. & Thompson, S. B. (2008). Predicting excess stock returns out of sample: Can anything beat the historical average? *Review of Financial Studies*, 21(4), 1509–1531. DOI 10.1093/rfs/hhm055. Bản đọc: NBER WP 11468 (2005).
- **Link:** https://www.nber.org/papers/w11468 (PDF: `papers/regime_backtest/campbell_thompson_2008.pdf`)
- **Mức đọc:** đọc tóm tắt, giới thiệu, Mục 1–3 (định nghĩa OOS R², ràng buộc dấu, giá trị kinh tế); lướt Mục 4.

## Ý chính
- Phản hồi Goyal & Welch: khi áp **ràng buộc hợp lý** — (i) hệ số có dấu đúng theo lý thuyết (nếu sai dấu → đặt 0, tức dùng trung bình lịch sử), (ii) dự báo phần bù rủi ro không âm (cắt tại 0) — nhiều biến có **OOS R² dương**, dù nhỏ.
- **OOS R²** = 1 − Σ(r_t − r̂_t)² / Σ(r_t − r̄_t)², r̄_t = trung bình lịch sử đến t−1.
- **Giá trị kinh tế của R² nhỏ:** so R² với bình phương Sharpe ratio S². Dữ liệu tháng từ 1871: S tháng = 0.108 (năm 0.374), S² = 1.2%. Ví dụ E/P với OOS R² = 0.25% → nhà đầu tư mean-variance tăng lợi suất trung bình theo tỉ lệ ≈ 0.25/1.2 = 21%, tức ~25bp/tháng (~3%/năm) với hệ số ngại rủi ro 1, ~1%/năm với hệ số 3.
- Một biến **dự báo thật với hệ số ổn định** vẫn có thể có OOS kém trong thời gian dài → OOS kém không phải bằng chứng mạnh chống lại khả năng dự báo (power thấp).

## Áp dụng cho dự án
- Báo cáo OOS R² với benchmark trung bình lịch sử; diễn giải độ lớn bằng tỉ lệ R²/S² (với dữ liệu ngày, S² rất nhỏ → R² ngày cực nhỏ vẫn có thể có giá trị, nhưng phí giao dịch lớn hơn nhiều).
- Ràng buộc kiểu "kinh tế học" (dấu, không âm) là một dạng prior — dễ diễn đạt bằng **Bayes** (prior cắt cụt) → kết nối với nhánh Bayes của dự án.
