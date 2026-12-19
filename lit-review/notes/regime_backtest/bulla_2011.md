# Bulla, Mergner, Bulla, Sesboüé & Chesneau (2011) — Markov-switching Asset Allocation: Do Profitable Strategies Exist?

- **Trích dẫn:** Bulla, J., Mergner, S., Bulla, I., Sesboüé, A. & Chesneau, C. (2011). Markov-switching asset allocation: Do profitable strategies exist? *Journal of Asset Management*, 12(5), 310–321. DOI 10.1057/jam.2010.27. Bản MPRA Paper 21154 (01/2010).
- **Link:** https://mpra.ub.uni-muenchen.de/21154/ (PDF: `papers/regime_backtest/bulla_2011_msaa.pdf`)
- **Mức đọc:** đọc full (bản MPRA, 21 trang).

## Ý chính
- Chiến lược regime đơn giản nhất: Gaussian HMM 2 trạng thái trên **lợi suất ngày**; nếu trạng thái hiện tại là "biến động thấp" → 100% chỉ số, ngược lại → 100% cash. Chỉ dùng **moment bậc hai** (tránh ước lượng mean — nguồn sai số lớn nhất).
- Lý do dùng dữ liệu ngày: nhiều dữ liệu hơn cho thị trường có lịch sử ngắn; một dự báo regime sai chỉ "tốn" 1 ngày thay vì 1 tháng.
- Dẫn Hess (2006), Dacco & Satchell (1999): chỉ vài dự báo regime sai là đủ xoá lợi thế của mô hình tốt hơn; nhiều nghiên cứu trước bỏ qua phí giao dịch và OOS.

## Thuật toán
- Fit HMM trên cửa sổ trượt n = 2000 ngày (~8 năm), giải mã **Viterbi**, lấy trạng thái cuối ŝ_t; dự báo t+1 bằng nhân ma trận chuyển.
- **Mô phỏng quan trọng:** với chuỗi dài 250 từ HMM ước lượng trên S&P 500, tỉ lệ phân loại sai trung bình ~3.5% (Viterbi) / 3.2% (smoothing), nhưng **ở cuối chuỗi tăng lên ~6.5%** (đầu chuỗi ~10%) → điểm cuối cửa sổ — chính là điểm cần cho giao dịch — là điểm suy luận kém nhất ("edge effect").
- Viterbi cho ít chuyển trạng thái hơn smoothing (2.55 vs 2.92 trong mô phỏng).
- **Median filter** k = 6 lên chuỗi trạng thái dự báo → giảm 50–65% số lần chuyển (vd. S&P 500: 134 → 46).
- Phí 10bp một chiều; risk-free cố định 3%/năm.

## Kết quả
- In-sample (không phí): Sharpe tăng mạnh (vd. S&P 0.37 → 0.91; Nikkei 0.03 → 1.87) — tác giả nhấn mạnh đây là in-sample.
- **OOS (Table 5, có phí):** S&P 500 Sharpe 0.390 → 0.577, vol 16.5% → 10.3%; DJIA 0.417 → 0.646; DAX 0.292 → 0.437; NASDAQ 0.272 → 0.464; Nikkei mean −4.30% → −2.28%. Vol giảm trung bình 41%; excess return hàng năm 18.5bp (S&P) đến 201.6bp (Nikkei).
- Tham số in-sample: p_ii ≈ 0.95–0.99, σ hai regime chênh 2–3 lần, µ gần 0.

## Giả định
2 trạng thái Gaussian (3 trạng thái có xu hướng tách outlier thành regime riêng); xích Markov thuần nhất; không xử lý outlier (1987).

## Hạn chế
- Không kiểm định thống kê chênh lệch Sharpe; k = 6 và n = 2000 là lựa chọn của tác giả (có nói không tối ưu thêm để tránh overfit — điểm tốt).
- Phí 10bp phù hợp futures cho tổ chức, không phù hợp nhà đầu tư cá nhân (tác giả thừa nhận).
- Risk-free cố định 3% là giả định đơn giản.
- Không có trễ giao dịch (Shu et al. 2024 bổ sung trễ 1 ngày).

## Áp dụng VN/Úc
- Baseline "HMM 0/1" bắt buộc phải có trong đề tài: dễ cài đặt, có bằng chứng OOS trên nhiều thị trường.
- VN: cửa sổ 2000 ngày (~8 năm) khả thi nếu dữ liệu VN-Index từ ~2007; nhưng mô hình Gaussian chịu ảnh hưởng của biên độ giá trần/sàn.
- Edge effect là động lực tự nhiên cho phương pháp **filtering online** (Bayes): chỉ dùng P(s_t | y_{1:t}) thay vì decode lại toàn cửa sổ.

## Kiến thức tiên quyết
HMM (forward/backward, Viterbi, EM), Zucchini–MacDonald "Hidden Markov Models for Time Series".

## Code/package
`hmmlearn` (Python), R `depmixS4`, `HiddenMarkov`.
