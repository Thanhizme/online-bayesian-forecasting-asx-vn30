# Daniel & Moskowitz (2016) — Momentum Crashes

- **Trích dẫn:** Daniel, K. & Moskowitz, T. J. (2016). Momentum crashes. *Journal of Financial Economics*, 122(2), 221–247. Bản NBER WP 20439 (08/2014).
- **Link:** https://www.nber.org/papers/w20439 (PDF: `papers/regime_backtest/daniel_moskowitz_2016.pdf`)
- **Mức đọc:** đọc một phần (tóm tắt, giới thiệu đầy đủ, định nghĩa biến điều kiện ở Mục 3–4 qua tìm kiếm); chưa đọc bảng kết quả chi tiết Mục 4–5.

## Ý chính
- Momentum cross-sectional (WML: long thập phân vị thắng 12 tháng, short thập phân vị thua) có Sharpe cao (WML 0.71 vs thị trường 0.40, Mỹ 1927–2013) nhưng **lệch âm cực mạnh** (skewness tháng −4.70) — "crash" hiếm, kéo dài, ví dụ 07–08/1932 và 03–05/2009 (danh mục thua tăng 163% so với thắng 8%).
- Crash **dự báo được một phần**: xảy ra ở trạng thái "panic" — sau khi thị trường giảm (bear-market indicator I_B = 1 nếu lợi suất tích luỹ 2 năm của thị trường âm) và volatility cao (phương sai thị trường 126 ngày trước), đồng thời với **thị trường hồi phục mạnh**.
- Cơ chế: beta thay đổi theo thời gian — sau thị trường giảm, danh mục thua có beta > 3, danh mục thắng < 0.5 → WML có beta âm lớn, như **bán quyền chọn mua** trên thị trường trong bear market (up-beta −1.51 vs down-beta −0.70, t của chênh lệch = 4.5).
- **Bài học phương pháp luận (look-ahead):** chiến lược phòng hộ beta của Grundy & Martin (2001) dùng **beta nhìn về tương lai** → không triển khai được và tạo thiên lệch mạnh; dùng beta ex ante thì cải thiện biến mất.
- **Chiến lược động:** tối đa Sharpe vô điều kiện bằng cách đặt trọng số ∝ µ_t/σ²_t (volatility điều kiện tỉ lệ với Sharpe điều kiện), với µ_t dự báo từ I_B·σ̂²_m và σ_t dự báo từ GJR-GARCH + volatility thực hiện 126 ngày → Sharpe & alpha khoảng **gấp đôi** chiến lược tĩnh; vượt cả chiến lược constant-volatility (Barroso & Santa-Clara). Áp dụng trên mọi thị trường/lớp tài sản: Sharpe 1.18.
- Tác giả tự nêu rủi ro data mining (crash hiếm) và kiểm tra trên các giai đoạn 25 năm, 4 thị trường cổ phiếu, 5 lớp tài sản.

## Hạn chế
Một số tham số mô hình dự báo ước lượng trên toàn mẫu (cần kiểm tra bản tạp chí về phiên bản out-of-sample); chiến lược động có đòn bẩy thay đổi lớn; số "crash" độc lập rất ít.

## Áp dụng VN/Úc
- Tín hiệu regime (bear + vol cao) là **công tắc giảm rủi ro** cho chiến lược momentum/trend trên VN30/ASX top-50 — câu hỏi: biến regime xác suất (HMM/jump/Bayes) có dự báo crash tốt hơn chỉ báo nhị phân I_B đơn giản không?
- VN: short cổ phiếu hạn chế → chỉ làm long-only winners vs thị trường; crash dạng "winners giảm khi thị trường hồi" vẫn kiểm tra được.

## Kiến thức tiên quyết
CAPM có điều kiện, GJR-GARCH, tối ưu mean–variance động.

## Code/package
Không có code; dữ liệu WML có trong Kenneth French Data Library.
