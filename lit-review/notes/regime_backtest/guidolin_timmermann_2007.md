# Guidolin & Timmermann (2007) — Asset Allocation under Multivariate Regime Switching

- **Trích dẫn:** Guidolin, M. & Timmermann, A. (2007). Asset allocation under multivariate regime switching. *Journal of Economic Dynamics and Control*, 31(11), 3503–3544. DOI 10.1016/j.jedc.2006.12.004. Đọc bản working paper: "Strategic Asset Allocation and Consumption Decisions under Multivariate Regime Switching" (08/2005, trang UCSD của Timmermann).
- **Link WP:** https://rady.ucsd.edu/_files/faculty-research/timmermann/regime-switching.pdf (PDF: `papers/regime_backtest/guidolin_timmermann_wp2005.pdf`)
- **Mức đọc:** đọc một phần (Tóm tắt, Giới thiệu, Mục 2 mô hình, Mục 7.3 ngoài mẫu). Chưa đọc chi tiết bài toán tối ưu động (Mục 3–6). Số liệu nêu dưới đây lấy từ bản WP — có thể khác bản tạp chí.

## Ý chính
- MS-VAR đa biến (lợi suất vượt của large caps, small caps, trái phiếu dài hạn + dividend yield): (r_t, z_t)' = µ_{s_t} + Σ_j A_{j,s_t}(r_{t−j}, z_{t−j})' + ε_t, ε ~ N(0, Σ_{s_t}). Dữ liệu **tháng** Mỹ 1954–1999 (552 quan sát).
- Cần **4 regime**: crash (thoáng qua, thời lượng trung bình ~2 tháng), slow growth, bull, recovery. (So: Guidolin & Timmermann 2006 — 2–3 regime đủ cho một chuỗi, cần 4 regime cho phân phối đồng thời nhiều tài sản; được Shu et al. 2024 dẫn.)
- Regime **không quan sát được**; nhà đầu tư lọc xác suất regime (filtering) và tính đến việc niềm tin sẽ được cập nhật trong tương lai → hedging demand.
- Phân bổ tối ưu khác biệt mạnh giữa regime; tỉ trọng cổ phiếu theo horizon tăng trong crash, giảm trong bull.

## Kết quả ngoài mẫu (Mục 7.3, bản WP)
- "Pseudo real-time" 1980:01–1999:12 (240 tháng), **expanding window** (ước lượng lại mỗi tháng từ 1954), so sánh: 4-state RS, RS + dividend yield, VAR(1), IID, min-variance, tangency. Đo bằng **realized utility** (CRRA γ = 5) với **block bootstrap** (độ dài khối = horizon) để có khoảng tin cậy.
- T = 1 tháng: VAR(1) tốt nhất nhưng khoảng tin cậy chồng lấn với RS (không phân biệt được thống kê). T = 12, 120: RS thuần cho realized utility trung bình cao nhất; ở T = 12, có ý nghĩa thống kê với 3/5 đối thủ.
- 2000–2003 (hậu mẫu): RS thuần **kém hơn** ở T = 12 vì vẫn giữ ~70% cổ phiếu; mô hình có dividend yield giữ <20% cổ phiếu.
- **Thừa nhận quan trọng về phương pháp:** dù tham số không dùng dữ liệu tương lai, **việc chọn đặc tả mô hình (số regime, cấu trúc) có thể đã hưởng lợi từ thông tin toàn mẫu đến 1999** → họ thêm kiểm tra hậu mẫu 2000–2003. Đây là dạng look-ahead "cấp thiết kế" mà dự án phải tránh/ghi nhận.

## Hạn chế
Dữ liệu tháng, nhiều tham số (MS-VAR 4 regime × 4 biến); không phí giao dịch trong phần OOS; mẫu OOS bao trùm thị trường tăng dài 1980–1999.

## Áp dụng VN/Úc
- Mô hình quá nhiều tham số cho dữ liệu VN (lịch sử ngắn). Với ASX có thể dùng MS-VAR 2–3 biến (ASX200, trái phiếu chính phủ Úc, AUD) nhưng nên dùng dữ liệu tuần/tháng.
- Bài học dùng ngay: (1) realized utility/certainty equivalent + block bootstrap là cách báo cáo giá trị kinh tế có khoảng tin cậy; (2) chia "OOS giả" và một **giai đoạn holdout thật sự chưa từng chạm** (như 2000–2003) để đối phó look-ahead cấp thiết kế.

## Kiến thức tiên quyết
VAR, Markov-switching, Hamilton filter, quy hoạch động / mô phỏng Monte Carlo cho bài toán danh mục đa kỳ, CRRA utility.

## Code/package
Không có code công khai trong bài. Python `statsmodels` có MarkovRegression đơn biến (không có MS-VAR đầy đủ); R `MSwM`, `MSBVAR` (đã ngừng trên CRAN — chưa kiểm tra lại).
