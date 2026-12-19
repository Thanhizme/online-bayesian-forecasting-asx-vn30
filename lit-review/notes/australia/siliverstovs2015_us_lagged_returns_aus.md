# Siliverstovs (2015) — International Stock Return Predictability: On the Role of the United States in Bad and Good Times (+ ghi chú về Rapach, Strauss & Zhou 2013)

- **Trích dẫn:** Siliverstovs, B. (2015). *International Stock Return Predictability: On the Role of the United States in Bad and Good Times.* KOF Swiss Economic Institute, ETH Zurich, working paper (10/11/2015). (Bản đã đăng: Applied Economics Letters 24(11), 2017, 771–773 — theo RePEc, chưa đối chiếu nội dung bản đăng.)
- **Link:** https://ecomod.net/system/files/StockReturnPredictabilityGoodBad_V01.pdf ; local `lit-review/papers/australia/siliverstovs2015_us_good_bad_times.pdf`
- **Bài gốc được tái lập:** Rapach, D. E., Strauss, J. K., & Zhou, G. (2013). International stock return predictability: What is the role of the United States? *Journal of Finance*, 68(4), 1633–1662 (doi:10.1111/jofi.12041) — paywalled, xem manual_download.
- **Mức đọc:** Đọc toàn văn (bài ngắn 9 trang, có bảng kết quả theo nước).

## Câu hỏi
Lợi suất Mỹ tháng trước có dự báo out-of-sample lợi suất vượt trội (excess return) của 10 nước phát triển (gồm **Úc**) không, và khả năng đó có ổn định giữa suy thoái và mở rộng của Mỹ không?

## Dữ liệu & phương pháp
- Dữ liệu của Rapach et al. (2013): lợi suất vượt trội **tháng**, **1980M2–2010M12**, 11 nước (Australia, Canada, France, Germany, Italy, Japan, Netherlands, Sweden, Switzerland, UK, US).
- Mô hình: r_i,t+1 = b0 + b_US · r_US,t + e; so với trung bình lịch sử; OLS cửa sổ mở rộng; dự báo 1985M1–2010M12; đo **R²_OS** (Campbell–Thompson) và kiểm định Clark–West; tách theo chu kỳ NBER.

## Kết quả chính (Úc)
- Cả mẫu: **R²_OS Úc = −0,685%** (thấp nhất trong 10 nước), Clark–West t = 1,489, p = 0,068.
- Suy thoái Mỹ: **R²_OS Úc = 11,005%** (p = 0,030).
- Mở rộng: **R²_OS Úc = −3,058%** (p = 0,288).
- Chung: bằng chứng dự báo của lợi suất Mỹ tập trung gần như toàn bộ vào thời kỳ suy thoái; tác giả kết luận kết quả Rapach et al. "mong manh" theo giai đoạn đánh giá.

## Hạn chế
- Tần suất **tháng** (không phải hiệu ứng qua đêm ngày); dùng ngày NBER định nghĩa ex-post (không biết real-time); chỉ hồi quy tuyến tính hệ số cố định.

## Liên quan tới dự án
- Mối quan hệ Mỹ → Úc **phụ thuộc trạng thái (state-dependent)**: mạnh trong suy thoái, gần như không có (thậm chí làm hại dự báo) trong mở rộng → động cơ trực tiếp cho **hệ số thay đổi theo thời gian / regime** được ước lượng online (Bayes, SMC) thay vì hệ số cố định.
- Lưu ý khác biệt: dự án dùng **dữ liệu ngày** và lệch múi giờ (S&P 500 đóng cửa trước khi ASX mở) — đây là kênh thông tin khác (truyền dẫn thông tin qua đêm), mạnh hơn nhiều về cơ học nhưng phần lớn phản ánh ngay vào **giá mở cửa**; câu hỏi giao dịch được là liệu có phần dư sau giá mở cửa (open-to-close) hay không.
- Wen, Li, Chen & Singh (2023, Applied Economics 55(45)) mở rộng với dữ liệu **ngày** 17 nước 1972–2022, thấy lợi suất Mỹ trễ dự báo tốt hơn lợi suất nội địa trễ nhưng **yếu đi rõ rệt thời COVID** (chỉ đọc abstract — paywalled).
