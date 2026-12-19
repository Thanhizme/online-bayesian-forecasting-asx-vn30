# Nystrup, Madsen & Lindström (2018) — Dynamic Portfolio Optimization Across Hidden Market Regimes

- **Trích dẫn:** Nystrup, P., Madsen, H. & Lindström, E. (2018). Dynamic portfolio optimization across hidden market regimes. *Quantitative Finance* 18(1), 83–95. DOI: 10.1080/14697688.2017.1342857.
- **Link:** https://econpapers.repec.org/RePEc:taf:quantf:v:18:y:2018:i:1:p:83-95 (bản preprint DTU được core.ac.uk index nhưng tải tự động thất bại) → `manual_download/online_bayes.md`.
- **Mức đọc:** **đọc abstract** (qua EconPapers/Lund University record). Chưa đọc full.

## Ý tưởng chính (theo abstract)
Quản lý danh mục động bằng **model predictive control (MPC)**, dùng dự báo mean và variance của return từ **hidden Markov model với tham số thay đổi theo thời gian** (ước lượng **thích nghi/online** — không phải Bayes đầy đủ, nhưng cùng tinh thần "lọc regime online + tham số trôi").

## Kết quả (theo abstract)
Trên các chỉ số cổ phiếu lớn, vượt chiến lược regime-switching tĩnh và buy-and-hold: lợi nhuận cao hơn, rủi ro thấp hơn — **sau phí giao dịch, trễ thực thi 1 ngày, và chỉ có tiền mặt lãi suất 0 làm tài sản thay thế**. **Phạt giao dịch (trading penalty)** giảm số lần giao dịch làm cách tiếp cận robust hơn.

## Tại sao quan trọng cho đề tài
- Là mẫu **backtest đúng chuẩn** cho chiến lược regime (phí, trễ 1 ngày, tài sản thay thế đơn giản) — khớp nguyên tắc bắt buộc của dự án.
- Bài học: tín hiệu regime online cần **cơ chế giảm turnover** (penalty / vùng không giao dịch / làm mượt xác suất) để sống sót sau phí.
- Baseline cạnh tranh không-Bayes cho đề tài: HMM 2 trạng thái với ước lượng thích nghi (forgetting) — đề tài Bayes nên so sánh với nó.

## Liên quan
Luận án PhD DTU của Nystrup (regime-based asset allocation, adaptive estimation); Nystrup, Boyd, Lindström & Madsen (2019, *Annals of Operations Research*) — MPC + HMM cho kiểm soát drawdown (theo kết quả tìm kiếm, chưa đọc).

## Code
Chưa xác minh.
