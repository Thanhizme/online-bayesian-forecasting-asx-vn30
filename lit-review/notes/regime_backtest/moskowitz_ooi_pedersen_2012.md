# Moskowitz, Ooi & Pedersen (2012) — Time Series Momentum

- **Trích dẫn:** Moskowitz, T. J., Ooi, Y. H. & Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics*, 104(2), 228–250. DOI 10.1016/j.jfineco.2011.11.003.
- **Link:** SSRN 2089463 (PDF bản tạp chí từ trang khoá học Yale: `papers/regime_backtest/moskowitz_2012_tsmom.pdf`)
- **Mức đọc:** đọc một phần (Mục 1, 2.4, 3.1, 4.1–4.3, Bảng 3); chưa đọc phần CFTC speculators/hedgers và phân rã Lo–MacKinlay chi tiết.

## Ý chính
- **Time series momentum (TSMOM)**: lợi suất vượt 12 tháng qua của chính tài sản dự báo dương lợi suất tháng tới; kéo dài ~12 tháng rồi đảo chiều một phần. Khác với cross-sectional momentum (so sánh tương đối giữa các tài sản).
- 58 hợp đồng futures/forward thanh khoản (chỉ số cổ phiếu, tiền tệ, hàng hoá, trái phiếu), dữ liệu đến 2009; kết quả chính 1985–2009.

## Phương pháp (đáng mượn)
- **Volatility ex ante không look-ahead:** σ²_t = 261 Σ_i (1−δ)δ^i (r_{t−1−i} − r̄_t)², δ chọn sao cho center of mass = δ/(1−δ) = 60 ngày; luôn dùng σ_{t−1} cho lợi suất tại t. (Tác giả nói rõ chọn mô hình đơn giản vì "lack of look-ahead bias".)
- Hồi quy pooled panel r_t/σ_{t−1} = α + β_h r_{t−h}/σ_{t−h−1} + ε, SE cluster theo tháng; h = 1..60.
- **Chiến lược:** r^TSMOM_{t,t+1} = sign(r_{t−12,t}) · (40%/σ_t) · r_{t,t+1}; danh mục = trung bình đều trên các tài sản. Đây là **volatility scaling + tín hiệu xu hướng** — chính là dạng "điều chỉnh exposure theo trạng thái".

## Kết quả
- Cả 58 hợp đồng có TSMOM 12 tháng dương; 52/58 có ý nghĩa ở 5%. So với luôn-long: alpha dương ở 90% trường hợp (26% có ý nghĩa).
- Danh mục đa dạng: alpha ~1.58%/tháng (t = 7.99) so với MSCI World + SMB/HML/UMD; 1.09%/tháng (t = 5.40) so với các factor value/momentum "everywhere". Vol danh mục ~12%/năm.
- Hoạt động tốt nhất ở **thị trường cực đoan** (payoff dạng "smile" theo lợi suất thị trường).

## Hạn chế
- Sharpe báo cáo là **gross** (trước phí); futures có phí thấp, cổ phiếu VN thì không.
- Chọn 12 tháng/1 tháng sau khi xem lưới look-back × holding (Bảng 2 — t-stat của nhiều cấu hình) → có yếu tố lựa chọn; tuy nhiên kết quả bền trên nhiều cấu hình.
- Bằng chứng mạnh nhất là **đa dạng hoá chéo tài sản**; TSMOM trên một chỉ số đơn lẻ yếu hơn nhiều.

## Áp dụng VN/Úc
- Baseline "không-Bayes, không-regime" bắt buộc: **trend-following trên một chỉ số** (sign của lợi suất 12 tháng/ hoặc MA crossover) với volatility targeting. Một mô hình regime phức tạp phải **thắng baseline này** mới có giá trị.
- VN: không short được cổ phiếu cơ sở dễ dàng → dùng phiên bản long/flat; có hợp đồng tương lai VN30 (cho phép short) — cần kiểm tra dữ liệu lịch sử từ 2017.
- Úc: SPI 200 futures cho phép short; dữ liệu dài.
- Công thức σ_t EWMA 60 ngày dùng lại cho mọi chiến lược volatility-managed trong dự án.

## Kiến thức tiên quyết
Hồi quy panel với clustered SE, volatility EWMA, Sharpe/alpha regression.

## Code/package
Không có code đi kèm. Dữ liệu factor TSMOM được AQR công bố (AQR Data Library — chưa kiểm tra lại link).
