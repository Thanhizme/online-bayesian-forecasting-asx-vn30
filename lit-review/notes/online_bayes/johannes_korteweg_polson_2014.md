# Johannes, Korteweg & Polson (2014) — Sequential Learning, Predictability, and Optimal Portfolio Returns

- **Trích dẫn:** Johannes, M., Korteweg, A. & Polson, N. (2014). Sequential learning, predictability, and optimal portfolio returns. *Journal of Finance* 69(2), 611–644. DOI: 10.1111/jofi.12121. (Đọc bản working paper trên trang Columbia Business School.)
- **Link WP:** https://business.columbia.edu/sites/default/files-efs/pubfiles/4774/sequential%20learning.pdf — lưu tại `papers/online_bayes/johannes_korteweg_polson_2014_sequential_learning_wp.pdf`
- **Mức đọc:** đọc abstract, giới thiệu (tóm tắt kết quả), mục phương pháp (particle filter, tối ưu danh mục, đo lường out-of-sample), kết luận; lướt bảng.

## Ý tưởng chính
Nhà đầu tư Bayes **học tuần tự** tham số, trạng thái (volatility ẩn) và **mô hình** bằng **particle filter** (mở rộng Johannes–Polson 2006, Carvalho et al. 2010 — tức Particle Learning), rồi tại mỗi tháng tối đa hóa expected utility (power/CRRA) theo **phân phối dự báo** (tự động tính estimation risk). Câu hỏi: dự báo được return có tạo lợi ích danh mục out-of-sample không? (Goyal & Welch 2008 nói không.)

## Mô hình
Hồi quy dự báo excess return tháng của thị trường Mỹ với predictor **cash dividend yield** hoặc **net payout yield** (Boudoukh et al. 2007), các biến thể: (i) mean & variance hằng; (ii) mean hằng + **SV**; (iii) mean dự báo được + variance hằng; (iv) mean dự báo được + SV. Tham số không biết, học online. Trọng số danh mục bị chặn (−2 đến ...), horizon 1 tháng – 2 năm, rebalance hằng năm cho horizon dài.

## Đánh giá
Chuỗi return **hoàn toàn out-of-sample** (~80 năm dữ liệu tháng); metric: **certainty equivalent (CE) return** (phù hợp hơn Sharpe với power utility) và Sharpe; kiểm định ý nghĩa bằng **mô phỏng dưới mô hình null** (mean/variance hằng).

## Kết quả
- Mô hình **volatility hằng**: không có cải thiện có ý nghĩa thống kê (khớp Goyal–Welch) — "chỉ là Bayes (tính estimation risk)" không đủ.
- **Net payout yield + SV + estimation risk**: cải thiện CE và Sharpe có ý nghĩa 5% ở mọi mức risk aversion và horizon. Ví dụ γ = 4: mô hình hằng CE 4,77%/năm, Sharpe năm ~0,31; mô hình đầy đủ CE 6,85%, Sharpe năm ~0,54 (+70%).
- Niềm tin về tham số và xác suất mô hình **thay đổi mạnh theo thời gian**; metric kinh tế (return OOS) và thống kê (predictive likelihood / Bayes factor tuần tự) **đồng thuận**.

## Giả định / Hạn chế
Dữ liệu tháng; không phí giao dịch chi tiết (cần kiểm tra bản JF); predictor payout yield không có sẵn cho VN theo ngày; PF "không tổng quát/robust bằng MCMC" (tác giả tự nhận).

## Áp dụng cho trading dữ liệu ngày VN/Úc
- **Bài mẫu quan trọng nhất cho thiết kế nghiên cứu**: (1) học tuần tự bằng PF/PL; (2) danh mục tối ưu theo predictive distribution; (3) đánh giá bằng CE + kiểm định mô phỏng dưới null; (4) song song metric thống kê và kinh tế.
- Thông điệp then chốt cho Thanh: **thành phần SV (volatility timing) là nguồn lợi ích chính** — nhất quán với Johannes–Polson–Stroud (volatility timing thắng market timing, S&P 500 1980–2000; working paper đã tải). Với dữ liệu ngày, volatility dự báo tốt hơn nhiều so với mean → đề tài nên tập trung vào **regime/volatility** thay vì dự báo return.

## Kiến thức tiên quyết
Particle learning, SV, expected utility/CRRA, predictive distribution.

## Code
Không có code công khai được xác minh (internet appendix mô tả thuật toán).
