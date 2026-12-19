# Allen, McAleer, Powell & Singh (2012) — Volatility Spillovers from the US to Australia and China across the GFC

- **Trích dẫn:** Allen, D. E., McAleer, M., Powell, R. J., & Singh, A. K. (2012). *Volatility spillovers from the US to Australia and China across the GFC.* KIER Discussion Paper No. 838, Kyoto Institute of Economic Research (12/2012). Edith Cowan University / Erasmus. (Có bản Complutense WP 1230; bản đăng tạp chí — chưa xác minh.)
- **Link:** https://www.kier.kyoto-u.ac.jp/wp/wp-content/uploads/2021/03/DP838.pdf ; local `lit-review/papers/australia/allen_kier838.pdf` (PDF mã hóa, đọc bằng trình xem PDF).
- **Mức đọc:** Đọc toàn văn (17 trang). Phần kết luận trong bản WP **bị bỏ trống** (chỉ có tiêu đề).

## Câu hỏi
Có lan tỏa (mean & volatility) từ S&P 500 sang S&P/ASX 200 không, có regime biến động ở Úc không, tương quan thay đổi thế nào qua GFC, vai trò Trung Quốc (Hang Seng)?

## Dữ liệu & giai đoạn
- Datastream, chỉ số ngày S&P 500, S&P/ASX 200, Hang Seng, **12/09/2002–09/09/2012**; lợi suất log.
- Thống kê: ASX 200 mean 0,037%/ngày, sd 1,69%, skew −0,92, excess kurtosis 9,08, min −16,0% (ngày).
- Tương quan **cùng ngày** US–AUS ≈ **−0,034** (do lệch múi giờ), AUS–Hang Seng **0,61** (cùng múi giờ châu Á).

## Phương pháp
GARCH(1,1) có thêm cú sốc US trễ trong phương trình phương sai; **Markov-switching GARCH(-M)** 2 trạng thái (Gray 1996); EWMA; VARMA-GARCH; **Cholesky-GARCH 3 biến** (thứ tự US → AUS → HK) với lợi suất US trễ 1 ngày trong phương trình trung bình; tương quan trượt 120 ngày.

## Kết quả chính (có số)
- **Lan tỏa trung bình:** hệ số lợi suất S&P 500 ngày t−1 lên ASX 200 ngày t: **P21 = 0,2307 (t = 10,07)**; lên Hang Seng 0,152 (t = 5,52); lợi suất AUS trễ của chính nó không có ý nghĩa (−0,009, t = −0,53).
- GARCH Úc: α = 0,063, β = 0,922 (độ bền cao); cú sốc bình phương US trễ có ý nghĩa nhưng hệ số rất nhỏ (−0,0000847, t = −7,57 — dấu âm, khó diễn giải).
- **MS-GARCH:** 2 regime; regime biến động cao có độ bền lớn hơn (β ≈ 0,951 vs 0,871) và có thể không dừng; hình xác suất regime cho thấy Úc ở **regime biến động cao phần lớn thời gian từ 2007 đến 2012**, với các đợt ngắn 2006, 2010, 2011.
- Tương quan động US–AUS (Cholesky) tăng trong và sau GFC; AUS–HK dao động ~0,4–0,8.

## Hạn chế
- Working paper chưa hoàn thiện (thiếu kết luận, vài lỗi đánh số bảng); hồi quy cùng-ngày-lịch giữa các thị trường lệch múi giờ khiến tương quan cùng ngày gần 0 — tác giả xử lý một phần bằng biến trễ US; không đánh giá dự báo out-of-sample.

## Liên quan tới dự án
- **Bằng chứng định lượng trực tiếp cho covariate "S&P 500 đêm trước":** β ≈ 0,23 (close-to-close) ở 2002–2012. Đây là điểm khởi đầu (prior) cho β_t trong mô hình hồi quy Bayes động. Lưu ý: phần lớn hiệu ứng này nằm ở **khoảng close→open** của ASX, nên khi giao dịch tại giá mở cửa thì lợi nhuận khai thác được nhỏ hơn nhiều — câu hỏi nghiên cứu chính là phần dư open→close và tính ổn định theo regime.
- Xác nhận regime biến động kéo dài ở Úc (2007–2012) → mô hình 2–3 regime hợp lý; regime biến động cao có độ bền lớn.
- Lý do kỹ thuật: khi ước lượng tương quan Úc–Mỹ phải căn chỉnh ngày (dùng S&P 500 ngày t−1), nếu không sẽ ra tương quan ≈ 0 sai lệch.
