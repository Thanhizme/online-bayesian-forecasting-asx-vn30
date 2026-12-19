# Gellert & Schlögl (2021) — Parameter Learning and Change Detection Using a Particle Filter with Accelerated Adaptation

- **Trích dẫn:** Gellert, K., & Schlögl, E. (2021). Parameter Learning and Change Detection Using a Particle Filter with Accelerated Adaptation. *Risks*, 9(12), 228. https://doi.org/10.3390/risks9120228 (Open Access, CC BY).
- **Link:** https://opus.lib.uts.edu.au/bitstream/10453/153508/2/risks-09-00228.pdf ; local `lit-review/papers/australia/uts_risks2021_accelerated_pf.pdf`
- **Mức đọc:** Abstract, giới thiệu, phương pháp (mục 3), ví dụ regime shift/SV, kết luận. Ghi chú: không phải bài về thị trường Úc, nhưng là nghiên cứu **của UTS Quantitative Finance Research Centre** — liên quan trực tiếp tới phương pháp và tới cơ hội học thuật của Thanh (UTS).

## Câu hỏi
Làm sao để particle filter học tham số online **thích nghi nhanh** khi tham số thay đổi đột ngột (regime shift) hoặc liên tục (stochastic volatility), kể cả khi mô hình giả định là "sai" (tham số cố định)?

## Phương pháp
- Mở rộng bộ lọc **Liu & West (2001)** (kernel smoothing cho tham số): cho mỗi hạt một **tham số nhiễu riêng** f^(i) tiến hóa theo kiểu **thuật toán di truyền** (đột biến + chọn lọc qua resampling) → tốc độ thích nghi tự điều chỉnh theo dữ liệu.
- Ví dụ mô phỏng: chuyển động Brown số học với tham số volatility (i) đổi regime đột ngột, (ii) theo SV liên tục.
- Đề xuất **chỉ báo heuristic** từ hành vi hạt ở rìa posterior để phân biệt "regime shift" (thay đổi gián đoạn) với "SV" (thay đổi liên tục).

## Kết quả chính
- Bộ lọc thích nghi **rất nhanh** với regime shift dù mô hình không giả định regime; nhiễu f lớn tăng tốc thích nghi nhưng làm ước lượng nhiễu hơn → cơ chế chọn f tự động giải quyết đánh đổi này.
- Chỉ báo hoạt động khác biệt rõ giữa thay đổi gián đoạn và liên tục → dùng như **công cụ chẩn đoán** (dữ liệu có phù hợp tham số cố định không).
- Chỉ minh họa trên dữ liệu **mô phỏng**; không có ứng dụng dữ liệu thị trường, không có backtest.

## Hạn chế
Không có dữ liệu thật; không so sánh định lượng với SMC², particle learning, hay BOCPD; một chiều tham số.

## Liên quan tới dự án
- Gần như đúng bài toán của dự án: **theo dõi tham số thay đổi theo thời gian + phát hiện thay đổi** trong khung SMC online → có thể làm **baseline/biến thể** (Liu–West chuẩn vs. thích nghi nhanh) khi áp dụng cho β_t (độ nhạy ASX với S&P 500 đêm trước) hoặc volatility ASX 200.
- **Khoảng trống rõ ràng:** phương pháp chưa được kiểm định trên dữ liệu thị trường thật (Úc) với đánh giá dự báo/giao dịch có chi phí → đóng góp khả thi cho đề tài.
- Nhóm QFRC UTS (Erik Schlögl; tài liệu kỹ thuật Bao, Chiarella & Kang 2012 về particle filter cho Markov-switching SV) là đầu mối tham khảo/tư vấn tại UTS.
