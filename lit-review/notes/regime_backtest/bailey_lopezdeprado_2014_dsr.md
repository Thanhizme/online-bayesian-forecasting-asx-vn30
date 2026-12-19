# Bailey & López de Prado (2014) — The Deflated Sharpe Ratio

- **Trích dẫn:** Bailey, D. H. & López de Prado, M. (2014). The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality. *Journal of Portfolio Management*, 40(5), 94–107. SSRN 2460551.
- **Link:** https://papers.ssrn.com/abstract=2460551 (PDF bản tác giả: `papers/regime_backtest/bailey_ldp_2014_dsr.pdf`, tải từ davidhbailey.com)
- **Tài liệu kèm:** Bailey, Borwein, Salehipour, López de Prado & Zhu (2015), "Online tools for demonstration of backtest overfitting" (LBNL report, escholarship 2329p290) — `papers/regime_backtest/bailey_2015_online_tools_dsr.pdf` (ban đầu tải nhầm file này dưới tên DSR; đã đổi tên). Dùng để đối chiếu công thức.
- **Mức đọc:** đọc phần phương pháp (Eq. 1–2), ví dụ số, mục "When should we stop testing", Phụ lục A.1 & A.3.

## Ý chính
- Hai nguồn thổi phồng hiệu quả: (1) **selection bias do multiple testing** (chọn cấu hình tốt nhất trong nhiều lần thử), (2) **lợi suất không chuẩn** (skew âm, kurtosis cao làm SR ước lượng kém tin cậy).
- **Kỳ vọng max SR dưới H0 (SR thật = 0) sau N lần thử độc lập** (Extreme Value Theory, Phụ lục A.1):
  SR̂_0 = √V[{SR̂_n}] · ( (1−γ)·Z⁻¹[1 − 1/N] + γ·Z⁻¹[1 − 1/(N·e)] ), γ ≈ 0.5772 (hằng số Euler–Mascheroni), Z = CDF chuẩn, V[{SR̂_n}] = phương sai SR giữa các lần thử.
- **DSR = PSR(SR̂_0)** = Z( (SR̂ − SR̂_0)·√(T−1) / √(1 − γ̂_3·SR̂ + (γ̂_4 − 1)/4 · SR̂²) ), với SR̂ của chiến lược được chọn (**không annualize**, theo tần suất dữ liệu), T = số quan sát, γ̂_3 = skewness, γ̂_4 = kurtosis (không trừ 3). DSR là xác suất SR thật > 0 sau khi đã tính đến số lần thử.
- **Số lần thử độc lập (A.3):** nếu chạy M cấu hình có tương quan trung bình ρ̂, N̂ = ρ̂ + (1 − ρ̂)·M. (Thay thế: gom cụm các chiến lược theo tương quan — được đề cập trong các bài sau của López de Prado; chưa xác minh trong bài này.)
- **Ví dụ số:** SR năm hoá 2.5 trên 5 năm dữ liệu ngày (T = 1250) trông rất ấn tượng, nhưng sau khi tính số lần thử và skew/kurtosis, DSR chỉ ≈ 0.90 (< 0.95) → bác bỏ; nếu chỉ thử N = 46 lần thì DSR ≈ 0.9505 (đạt). Nếu lợi suất chuẩn, ngưỡng chỉ bị vượt sau N = 88 lần thử → non-normality góp phần quan trọng.
- Khuyến nghị: lập kế hoạch thử nghiệm **trước**, lý thuyết dẫn đường chứ không phải sức mạnh tính toán; nhắc "secretary problem" (quy tắc 1/e) như gợi ý khi nào dừng thử.
- Liên hệ Harvey & Liu (2014): ngưỡng của HL (theo Benjamini–Hochberg) có thể thay cho SR̂_0 — hai cách bổ sung cho nhau.

## Giả định
SR ước lượng xấp xỉ chuẩn tiệm cận (Mertens/Lo-style SE có skew/kurtosis); lợi suất i.i.d. (không tính tự tương quan); các lần thử độc lập hoặc được quy về N̂.

## Hạn chế
- Phụ thuộc vào việc **báo cáo trung thực** M và phương sai SR giữa các lần thử — vì vậy dự án phải có nhật ký thử nghiệm.
- Không xử lý tự tương quan lợi suất (chiến lược regime có tự tương quan vị thế) — có thể cần điều chỉnh SE (Lo 2002) — chưa đọc Lo 2002.
- N̂ từ tương quan trung bình là xấp xỉ thô.

## Áp dụng cho dự án
- **Bắt buộc** tính DSR cho chiến lược cuối cùng của mỗi thị trường (VN, Úc) với M = tổng số cấu hình đã thử (theo nhật ký), V[{SR̂_n}] từ tất cả các lần chạy.
- Dữ liệu VN ngắn (T nhỏ) → DSR sẽ khắt khe; đây là kết quả trung thực cần báo cáo.

## Kiến thức tiên quyết
Phân phối của SR ước lượng, extreme value theory (Gumbel) mức cơ bản, kiểm định đa giả thuyết.

## Code/package
Bài có đoạn code Python (Phụ lục A.2) tính E[max SR] giải tích & mô phỏng. R `quantstrat::deflatedSharpe`; Python: dễ tự cài đặt (vài dòng `scipy.stats.norm`).
