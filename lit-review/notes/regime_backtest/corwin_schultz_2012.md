# Corwin & Schultz (2012) — A Simple Way to Estimate Bid-Ask Spreads from Daily High and Low Prices

- **Trích dẫn:** Corwin, S. A. & Schultz, P. (2012). A simple way to estimate bid-ask spreads from daily high and low prices. *Journal of Finance*, 67(2), 719–760. DOI 10.1111/j.1540-6261.2012.01729.x. Bản đọc: bản hội thảo NBER Market Microstructure 2009.
- **Link:** https://projects.nber.org/confer/2009/mms09/Corwin_Schultz.pdf (PDF: `papers/regime_backtest/corwin_schultz_2012.pdf`)
- **Mức đọc:** đọc tóm tắt và giới thiệu (kết quả chính); chưa đọc chi tiết dẫn xuất công thức và các điều chỉnh (qua đêm, ước lượng âm) — cần đọc trước khi cài đặt.

## Ý chính
- Giá cao nhất ngày gần như luôn là lệnh mua, thấp nhất là lệnh bán → tỉ lệ High/Low phản ánh **cả volatility và bid-ask spread**. Thành phần volatility tăng tỉ lệ với độ dài khoảng thời gian, thành phần spread thì không → so sánh range của **hai ngày riêng lẻ** với range của **một khoảng 2 ngày** để tách spread.
- Kiểm chứng với spread hiệu dụng từ dữ liệu intraday TAQ (Mỹ 1993–2005): tương quan (theo cổ phiếu–tháng) với spread TAQ = **0.873** cho ước lượng high-low, vs 0.694 (Roll 1984) và 0.720 (effective tick); sai lệch tuyệt đối trung bình 0.97% (high-low) vs 1.75% (Roll) và 1.30% (effective tick).
- Ước lượng hai ngày có thể âm → cần quy tắc xử lý (theo bài: đặt 0 hoặc lấy trung bình theo tháng; chi tiết cần đọc lại phần phương pháp).

## Áp dụng cho dự án (mô hình phí cho dữ liệu ngày)
- Với VN và Úc chỉ có dữ liệu OHLC ngày → ước lượng **half-spread theo cổ phiếu/tháng** bằng Corwin–Schultz (hoặc Abdi & Ranaldo 2017 — dùng cả giá đóng cửa; chưa đọc) để làm thành phần chi phí giao dịch biến đổi theo thời gian và theo thanh khoản, thay vì chỉ một con số bp cố định.
- Lưu ý VN: biên độ trần/sàn và bước giá (tick size) lớn ở cổ phiếu giá thấp có thể làm méo High/Low; ngày chạm trần/sàn cần xử lý riêng.
- Tổng chi phí mô hình hoá = phí môi giới + thuế (theo quy định từng thị trường — xem phần lit review đặc thù thị trường) + half-spread (Corwin–Schultz) + slippage/impact (giả định theo tỉ lệ khối lượng; chạy sensitivity).

## Code/package
R `bidask` (CRAN; triển khai "CS" và các ước lượng khác). Python: tự cài đặt (công thức đóng).
