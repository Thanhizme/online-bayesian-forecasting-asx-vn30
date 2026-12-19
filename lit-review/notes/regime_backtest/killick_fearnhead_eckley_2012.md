# Killick, Fearnhead & Eckley (2012) — Optimal Detection of Changepoints with a Linear Computational Cost (PELT)

- **Trích dẫn:** Killick, R., Fearnhead, P. & Eckley, I. A. (2012). Optimal detection of changepoints with a linear computational cost. *Journal of the American Statistical Association*, 107(500), 1590–1598. arXiv:1101.1438.
- **Link:** https://arxiv.org/abs/1101.1438 (PDF: `papers/regime_backtest/killick_2012_pelt.pdf`)
- **Mức đọc:** đọc full phần chính (thuật toán, định lý, mô phỏng); chưa đọc supplementary (chứa ví dụ Dow Jones).

## Ý chính
- Bài toán multiple changepoint: tìm số lượng m và vị trí τ_1..τ_m tối thiểu hoá Σ_i C(y_{(τ_{i−1}+1):τ_i}) + β·m (C = −2 log-likelihood của đoạn; β = penalty, vd. BIC/SIC β = p log n, AIC β = 2p).
- **Optimal Partitioning** (Jackson et al. 2005): DP F(s) = min_t [F(t) + C(y_{t+1:s}) + β] — chính xác nhưng O(n²).
- **PELT** thêm bước **pruning**: nếu F(t) + C(y_{t+1:s}) + K ≥ F(s) thì t không bao giờ là changepoint cuối tối ưu cho mọi T > s → loại bỏ. Vẫn **chính xác** (exact), chi phí kỳ vọng **tuyến tính** khi số changepoint tăng tuyến tính theo n (Định lý 3.2). Trường hợp xấu nhất O(n²).
- Binary Segmentation (BS) nhanh O(n log n) nhưng xấp xỉ; PELT cho segmentation chính xác hơn (MSE thấp hơn, nhiều changepoint đúng hơn ở cùng tỉ lệ dương tính giả).
- Mở rộng cho penalty lõm (concave) bằng lặp penalty γ = f'(m).

## Mô hình mô phỏng/ứng dụng
- Thay đổi variance trong dữ liệu Normal mean cố định (rất sát bài toán volatility regime): cost đoạn = (len)(log 2π + log(σ̂²) + 1).
- Wave heights: PELT tìm 17 changepoint vs BS 6.

## Giả định
Các đoạn độc lập, tham số i.i.d. giữa đoạn; quan sát i.i.d. trong đoạn (có thể mở rộng phụ thuộc); penalty tuyến tính theo m.

## Hạn chế (cho trading)
- **Offline**: segmentation dùng toàn bộ chuỗi → vị trí changepoint cuối cùng phụ thuộc dữ liệu tương lai (look-ahead). Nếu chạy lại PELT trên dữ liệu đến t mỗi ngày, changepoint gần cuối không ổn định (bị "viết lại" khi có dữ liệu mới) — tương tự edge effect của Viterbi trong Bulla et al. (2011).
- Không mô hình hoá regime **lặp lại** (mỗi đoạn có tham số riêng) → không trực tiếp cho xác suất "đang ở regime biến động cao".
- Kết quả rất nhạy với β (penalty) — trong tài chính, BIC thường cho quá nhiều changepoint do fat tails/volatility clustering trong đoạn (vi phạm i.i.d.).

## Áp dụng VN/Úc
- Dùng **mô tả/EDA**: xác định các giai đoạn cấu trúc của VN-Index (vd. thay đổi biên độ, sự kiện 2008, 2018, 2022) và ASX200 → xác định các "kỷ nguyên" để đánh giá độ bền theo subperiod.
- Dùng làm **baseline offline** để so độ trễ phát hiện của phương pháp online (BOCPD — Adams & MacKay 2007, phần Bayes của agent khác): "oracle" segmentation ex post vs detection real-time.
- Có thể chạy rolling PELT (chỉ dùng quá khứ) như một phương pháp regime đơn giản — nhưng cần định nghĩa tín hiệu (vd. variance của đoạn cuối so với median lịch sử).

## Kiến thức tiên quyết
Dynamic programming, MLE, tiêu chí thông tin (AIC/BIC).

## Code/package
R `changepoint` (tác giả), Python `ruptures` (Pelt, Binseg, Window, KernelCPD), R `changepoint.np` (không tham số).
