# Ardia, Bluteau, Boudt & Catania (2018) — Forecasting Risk with Markov-Switching GARCH Models: A Large-Scale Performance Study

- **Trích dẫn:** Ardia, D., Bluteau, K., Boudt, K. & Catania, L. (2018). Forecasting risk with Markov-switching GARCH models: A large-scale performance study. *International Journal of Forecasting*, 34(4), 733–747. DOI 10.1016/j.ijforecast.2018.05.004 (open access, CC BY-NC-ND).
- **Link:** https://doi.org/10.1016/j.ijforecast.2018.05.004 (PDF: `papers/regime_backtest/ardia_2018_ijf.pdf`, bản từ pure.au.dk)
- **Mức đọc:** đọc phần lớn (Mục 1, 2.1, 3 — thiết kế, phương pháp đánh giá, kết quả chính 3.3.1–3.3.2); lướt Mục 3.3.3 và phụ lục.

## Câu hỏi nghiên cứu
Độ phức tạp thêm của (i) Markov-switching và (ii) ước lượng Bayes có cải thiện dự báo rủi ro (VaR, ES, đuôi trái) **ngoài mẫu** so với GARCH một regime + ML không?

## Thiết kế (rất đáng học cho dự án)
- 16 đặc tả (GARCH/GJR × Normal/Student-t × đối xứng/skewed × SR/MS 2-regime) × 2 phương pháp ước lượng (ML, MCMC) = 32 mô hình.
- Dữ liệu: 426 cổ phiếu S&P 500, 11 chỉ số (gồm KOSPI, Hang Seng, Nikkei…), 8 tỷ giá (có USD/AUD). Ngày, 12/2002–11/2016. Lợi suất log %, de-mean bằng AR(1).
- **Cửa sổ trượt 1500 quan sát để ước lượng, 2000 quan sát OOS** (10/2008–11/2016); cập nhật tham số mỗi 10 ngày (kiểm tra con: cập nhật hằng ngày cho kết quả tương tự), dự báo mật độ hằng ngày; horizon 1, 5, 10 ngày.
- Đánh giá: VaR 1% và 5% — Kupiec UC test, Dynamic Quantile test (Engle & Manganelli 2004); loss function: quantile loss (QL), FZL (joint VaR–ES loss của Fissler–Ziegel), **wCRPS** (Gneiting & Ranjan 2011, nhấn đuôi trái). So sánh cặp bằng **Diebold–Mariano** với HAC SE trên loss trung bình theo nhóm tài sản; ngưỡng |DM| > 2.57 (1%). Với 426 cổ phiếu: hiệu chỉnh **FDR Benjamini–Hochberg** cho p-value (tránh dương tính giả do kiểm định nhiều).
- Ghi chú quan trọng: dùng DM chuẩn vì MS và SR không lồng nhau (do ràng buộc); với mô hình lồng nhau phải dùng Clark & McCracken (2001).

## Kết quả
- UC test: VaR từ mô hình skewed Student-t gần như không bao giờ bị bác bỏ (cả SR và MS) — UC yếu. DQ test (mạnh hơn): **MS-GJR có tỉ lệ bị bác bỏ thấp hơn** ở mọi lớp tài sản, khác biệt phần lớn có ý nghĩa ở mức VaR 1%.
- Loss functions: MS tốt hơn SR rõ nhất cho **cổ phiếu riêng lẻ**; với **chỉ số**, MS chỉ cần khi phân phối điều kiện không có đuôi dày; với tỷ giá MS nhìn chung không cần. Cải thiện lớn nhất khi thêm MS vào mô hình đơn giản (GARCH-Normal).
- Bayes (tính đến bất định tham số) cải thiện dự báo đuôi trái, độc lập với MS; lợi ích lớn hơn ở mô hình SR. Với VaR backtest, khác biệt Bayes vs ML không có ý nghĩa.

## Hạn chế
- Chỉ đánh giá dự báo rủi ro, không có chiến lược giao dịch.
- K = 2 cố định; tham số (1,1).
- Giai đoạn OOS bắt đầu ngay sau Lehman (10/2008) → nhiều biến động; kết quả có thể phụ thuộc giai đoạn.

## Áp dụng VN/Úc
- **Bản thiết kế mẫu cho một đề tài dự báo volatility/rủi ro**: VN30 cổ phiếu + VN-Index; ASX top-50 + ASX200. Đóng góp mới: thị trường cận biên (VN) có biên độ giá, thanh khoản thấp — chưa có trong mẫu của bài.
- Bài học phương pháp: (i) đánh giá bằng scoring rule đúng (proper) như wCRPS/log score, không chỉ hit rate; (ii) DM với HAC; (iii) FDR khi kiểm định trên nhiều tài sản; (iv) refit mỗi 10 ngày là chấp nhận được về tính toán.
- Cho chỉ số (ASX200, VN-Index), kỳ vọng lợi ích MS nhỏ nếu đã dùng Student-t → phải đặt kỳ vọng thực tế và báo cáo kết quả âm nếu có.

## Kiến thức tiên quyết
GARCH, VaR/ES, scoring rules (CRPS, quantile loss), Diebold–Mariano, multiple testing (FDR).

## Code/package
R `MSGARCH`, R `GAS` (BacktestVaR), Python `arch` (GARCH một regime, có VaR), `scoringrules` (Python, CRPS).
