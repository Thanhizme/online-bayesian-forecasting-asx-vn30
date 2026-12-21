# Johannes, Korteweg & Polson (2014) — Sequential Learning, Predictability, and Optimal Portfolio Returns

- **Trích dẫn:** Johannes, M., Korteweg, A. & Polson, N. (2014). Sequential learning, predictability, and optimal portfolio returns. *Journal of Finance*, 69(2), 611–644. DOI 10.1111/jofi.12121.
- **Link:** bản WP trên trang Columbia Business School (PDF: `papers/regime_backtest/johannes_korteweg_polson_2014.pdf`)
- **Mức đọc:** đọc tóm tắt và giới thiệu (kết quả chính); chưa đọc mô hình chi tiết và thuật toán particle filter. (Liên quan trực tiếp nhánh Bayes online/SMC (xem `topics/online_bayes_synthesis.md`) — ghi ở đây vì là bằng chứng về **giá trị kinh tế OOS** đối lập với Welch & Goyal.)

## Ý chính
- Nhà đầu tư Bayes học **tuần tự** (particle filter) về tham số, biến trạng thái (stochastic volatility) và mô hình khi dữ liệu mới đến; danh mục tối ưu (CRRA) tính trên phân phối dự báo posterior → **tính đến estimation risk**.
- Kết luận: khả năng dự báo lợi suất **có giá trị OOS có ý nghĩa thống kê và kinh tế** nếu kết hợp đồng thời (i) dự báo mean bằng net payout yield (gồm mua lại/phát hành cổ phiếu), (ii) **stochastic volatility**, (iii) estimation risk. Thiếu các yếu tố này (cách tiếp cận chuẩn) → không có lợi ích, nhất quán với Welch & Goyal.
- Số liệu (dữ liệu Mỹ ~80 năm, tháng, hệ số ngại rủi ro 4): mô hình mean & variance hằng: CE 4.77%/năm, Sharpe năm ~0.31; mô hình net payout yield + SV: CE 6.85%, Sharpe ~0.54 (>70% cao hơn). Mô hình **mean hằng + volatility thay đổi** không có cải thiện có ý nghĩa → "không có bằng chứng cho pure volatility timing" trên chỉ số tổng hợp (tương phản với Moreira & Muir 2017 — khác thiết kế: CRRA, estimation risk, dữ liệu tháng).
- Drifting coefficients không tốt hơn hệ số dự báo hằng. Việc học tham số diễn ra **chậm** (persistence cao).

## Áp dụng
- Mẫu tham khảo cho cách đánh giá chiến lược Bayes online: **certainty equivalent** + Sharpe, kiểm định ý nghĩa so với mô hình hằng; báo cáo quá trình học posterior theo thời gian.
- Cho VN: lịch sử ngắn → estimation risk lớn → lợi ích của cách tiếp cận Bayes (tích hợp bất định tham số) có thể rõ hơn.
