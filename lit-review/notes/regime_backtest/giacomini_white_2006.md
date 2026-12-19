# Giacomini & White (2006) — Tests of Conditional Predictive Ability

- **Trích dẫn:** Giacomini, R. & White, H. (2006). Tests of conditional predictive ability. *Econometrica*, 74(6), 1545–1578. DOI 10.1111/j.1468-0262.2006.00718.x. Bản đọc: UCSD working paper (04/2003, eScholarship 5jk0j5jh).
- **Link:** https://escholarship.org/uc/item/5jk0j5jh (PDF: `papers/regime_backtest/giacomini_white_2006.pdf`)
- **Mức đọc:** đọc tóm tắt, giới thiệu, thiết lập rolling window và ý tưởng test function (Mục 2–3, lướt); chưa đọc chứng minh và ứng dụng.

## Ý chính
- Khung của West (1996) kiểm định độ chính xác dự báo **vô điều kiện** của **mô hình** (tham số "thật") → không trả lời câu hỏi thực tế: *phương pháp nào sẽ dự báo tốt hơn trong tương lai*.
- GW đánh giá **forecasting method** = mô hình + **thủ tục ước lượng** (vd. cửa sổ trượt độ dài m cố định) → bất định ước lượng tham số là một phần của đối tượng được đánh giá.
- **Kiểm định có điều kiện:** H0: E[ΔL_{t+τ} | F_t] = 0. Chọn "test function" h_t (biến đo được tại t, vd. hằng số, ΔL_t trễ, chỉ báo regime/volatility) và kiểm định E[h_t ΔL_{t+τ}] = 0 bằng thống kê Wald ~ χ²(q). Với h_t = 1 → kiểm định vô điều kiện (giống DM).
- Ưu điểm: giả định **dị biệt (heterogeneity)** thay vì dừng; xử lý được **cả mô hình lồng nhau và không lồng nhau** một cách thống nhất (điều khung West không làm được) — với điều kiện dùng **rolling window kích thước hữu hạn** (không phải expanding window).
- Có thể dẫn tới **quy tắc quyết định**: dự đoán phương pháp nào sẽ thắng ở kỳ sau dựa trên h_t.

## Áp dụng cho dự án
- Rất phù hợp câu hỏi "**phương pháp regime/Bayes có dự báo tốt hơn GARCH đơn giản *trong trạng thái biến động cao* không?**": dùng h_t = (1, chỉ báo vol cao_t) → kiểm định điều kiện theo regime.
- Lưu ý thiết kế: nếu muốn dùng GW chuẩn, ước lượng bằng **rolling window** (phù hợp với walk-forward rolling).

## Code/package
Tự cài đặt (hồi quy ΔL_{t+τ} lên h_t + Wald với HAC). R: `forecast`/`multDM` (chưa kiểm tra); MATLAB code của tác giả (chưa kiểm tra).
