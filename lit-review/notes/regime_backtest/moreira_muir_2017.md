# Moreira & Muir (2017) — Volatility-Managed Portfolios

- **Trích dẫn:** Moreira, A. & Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance*, 72(4), 1611–1644. DOI 10.1111/jofi.12513. NBER WP 22208.
- **Link:** bản tạp chí trên trang tác giả (PDF: `papers/regime_backtest/moreira_muir_2017.pdf`)
- **Mức đọc:** đọc tóm tắt, giới thiệu, Mục I (xây dựng chiến lược); kết quả chính qua phần giới thiệu và tìm kiếm; chưa đọc chi tiết phần cân bằng tổng quát và các bảng robustness.
- **Phản biện quan trọng (chỉ đọc abstract/tóm tắt qua tìm kiếm — CHƯA đọc full):** Cederburg, O'Doherty, Wang & Yan (2020), "On the performance of volatility-managed portfolios", *Journal of Financial Economics* 138(1), 95–117. Bản WP: https://www.lehigh.edu/~xuy219/research/COWY.pdf.

## Ý chính
- Danh mục được quản lý theo volatility: f^σ_{t+1} = (c / σ̂²_t) · f_{t+1}, với σ̂²_t = **phương sai thực hiện từ lợi suất ngày của tháng trước** (22 ngày); c chỉ là hằng số chuẩn hoá để vol bằng factor gốc (c không ảnh hưởng Sharpe — tác giả ghi chú việc dùng toàn mẫu để tính c không ảnh hưởng kết quả).
- Lý do: trọng số tối ưu mean-variance w*_t ∝ E_t[f]/σ²_t; volatility dự báo được mạnh ở ngắn hạn nhưng **không đi kèm lợi suất kỳ vọng cao hơn tương ứng** → giảm rủi ro khi vol cao làm tăng Sharpe.
- Áp dụng cho market, value, momentum, profitability, ROE, investment, BAB và carry trade.
- Kết quả cho **thị trường**: alpha 4.9%/năm, appraisal ratio 0.33, Sharpe tăng ~25% so với buy-and-hold. Alpha lớn nhất với momentum. Chiến lược gần như rút hết khỏi thị trường mùa thu 2008, quay lại khi vol giảm. Tác giả báo cáo vẫn có lợi với phí giao dịch thực tế và ràng buộc đòn bẩy; alpha giảm dần khi kéo dài chu kỳ tái cân bằng.

## Phản biện Cederburg et al. (2020) (theo abstract/tóm tắt)
- Trên 103 chiến lược cổ phiếu, bản volatility-managed thắng 53, thua 50; chỉ 8/53 thắng có ý nghĩa thống kê.
- Alpha dương từ spanning regression là in-sample; việc chuẩn hoá vol bằng toàn mẫu và **trọng số tối ưu kết hợp hai danh mục cần biết trước toàn mẫu**. Phiên bản khả thi real-time cho Sharpe/CER thấp hơn ở 72/103 chiến lược. Nguyên nhân: bất ổn cấu trúc của hệ số spanning regression.

## Bài học cho dự án
- **Volatility targeting là baseline mạnh và bắt buộc** cho mọi chiến lược regime: nếu "regime" chỉ là vol cao/thấp (Ang & Timmermann 2012: regime chủ yếu phân biệt bởi vol), cần chứng minh mô hình regime **thêm giá trị so với đơn giản scale theo 1/σ̂²**.
- Cảnh báo look-ahead tinh vi: mọi hằng số chuẩn hoá/trọng số kết hợp phải ước lượng trên dữ liệu quá khứ (expanding window).

## Áp dụng VN/Úc
- VN: tái cân bằng theo tháng với 1/RV giới hạn đòn bẩy ≤ 1 (không có margin rẻ) → biến thể long/cash. ASX200: có thể dùng SPI futures.
- Kiểm tra: VN có hiện tượng "vol cao không kèm lợi suất cao" như Mỹ không? Đây là câu hỏi thực nghiệm đơn giản, có giá trị.

## Code/package
Không cần package; dữ liệu factor có ở Kenneth French Data Library (Mỹ).
