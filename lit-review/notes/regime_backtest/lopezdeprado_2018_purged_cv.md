# López de Prado (2018) — Purged/Embargoed K-fold CV và Combinatorial Purged CV (Advances in Financial Machine Learning, Ch. 7 & 12)

- **Trích dẫn:** López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. Chương 7 "Cross-Validation in Finance"; Chương 11–12 "The Dangers of Backtesting", "Backtesting through Cross-Validation"; Chương 14 "Backtest Statistics".
- **Mức đọc:** **CHƯA TRUY CẬP sách** (xem `manual_download/regime_backtest.md`). Nội dung dưới đây tổng hợp từ nguồn thứ cấp (tài liệu thư viện `fynance`, bài Towards AI, tìm kiếm web) và từ hiểu biết chung — **phải đối chiếu với sách trước khi trích dẫn chi tiết**.

## Ý chính (theo nguồn thứ cấp)
- **Vấn đề:** k-fold CV chuẩn giả định quan sát i.i.d. Trong tài chính, nhãn/đặc trưng tính trên **cửa sổ chồng lấn** (vd. lợi suất 20 ngày tới, features EWM 60 ngày) → quan sát train kề test mang thông tin của test → **rò rỉ thông tin (leakage)**, ước lượng hiệu quả bị thổi phồng.
- **Purging:** loại khỏi tập train mọi quan sát có khoảng thời gian hình thành nhãn **chồng lấn** với khoảng thời gian nhãn của tập test.
- **Embargo:** thêm một khoảng đệm sau mỗi khối test (bỏ các quan sát train ngay sau test) vì tự tương quan/feature nhìn lùi có thể mang thông tin test sang train. Kích thước thường là một tỉ lệ nhỏ của mẫu (vd. ~1%, theo các cài đặt phổ biến — cần xác minh) hoặc ≥ horizon của nhãn (quy tắc thực hành).
- **CPCV (combinatorial purged CV):** chia chuỗi thành N nhóm liên tiếp, chọn mọi tổ hợp k nhóm làm test (C(N,k) lần chia); ghép kết quả test thành **nhiều đường backtest** — số đường φ = (k/N)·C(N,k) (vd. N = 6, k = 2 → 15 lần chia, 5 đường; một số nguồn ghi khác, cần kiểm tra sách). Cho **phân phối** của Sharpe OOS thay vì một con số từ một đường walk-forward duy nhất; liên hệ với PBO (Bailey et al. 2017).
- Phê phán walk-forward đơn: chỉ một đường lịch sử → dễ overfit vào đường đó, phương sai cao.

## Áp dụng cho dự án
- **Walk-forward (expanding/rolling) là giao thức chính** cho chiến lược regime vì tôn trọng thứ tự thời gian và mô phỏng triển khai thật; tham số (λ, số regime, prior) chọn bằng CV **lồng bên trong** dữ liệu train, với purging + embargo ≥ độ dài cửa sổ feature dài nhất (vd. 60 ngày cho EWM halflife 60 → nên embargo lớn hơn, vì EWM có trí nhớ dài).
- Dùng CPCV/CSCV như **phân tích bổ sung** để có phân phối Sharpe và PBO.

## Code/package
`mlfinlab` (Hudson & Thames — hiện là thương mại/giấy phép hạn chế; cần kiểm tra), `skfolio` (có `CombinatorialPurgedCV` — chưa kiểm tra phiên bản), `fynance`; tự cài đặt không khó.
