# Horvath, Issa & Muguruza (2021) — Clustering Market Regimes using the Wasserstein Distance

- **Trích dẫn:** Horvath, B., Issa, Z. & Muguruza, A. (2021). Clustering market regimes using the Wasserstein distance. arXiv:2110.11848. Sau đăng ở *Journal of Computational Finance* (theo trang RePEc/Risk.net; số tập chưa xác minh).
- **Link:** https://arxiv.org/abs/2110.11848 (PDF: `papers/regime_backtest/horvath_2021_wkmeans.pdf`)
- **Mức đọc:** đọc một phần (Mục 1, 3.2 dữ liệu thật, 3.3 kết quả mô phỏng, 3.4 siêu tham số, Kết luận; lướt phụ lục).

## Ý chính
- Bài toán "market regime clustering problem": chia chuỗi lợi suất thành các đoạn (cửa sổ trượt dài h1, chồng lấn h2), coi **mỗi đoạn là một phân phối thực nghiệm**, rồi gom cụm các phân phối bằng k-means trên không gian độ đo xác suất với **p-Wasserstein distance**; centroid = **Wasserstein barycenter**.
- Ở 1 chiều, W_p giữa hai phân phối thực nghiệm N điểm tính bằng so sánh **thống kê thứ tự (quantile)** → O(N log N); barycenter = trung bình các quantile → rất rẻ.
- Không giả định tham số (không Gaussian, không Markov) → bền với fat tails/jumps.
- So với MK-means (k-means trên p moment đầu) và HMM.

## Kết quả
- Dữ liệu thật: lợi suất **theo giờ** SPY 2005–2020, (h1, h2) = (35, 28) (~1 tuần, trượt 1 ngày), k = 2. WK-means tách theo variance; ngoài GFC và COVID còn bắt được Eurozone 2010, hạ bậc tín nhiệm Mỹ 2011, Trung Quốc 2015/16; MK-means chủ yếu gom outlier. Đánh giá bằng MMD (maximum mean discrepancy) giữa/trong cụm — WK-means tốt hơn.
- Mô phỏng (50 lần, độ chính xác tổng / regime-on / regime-off):
  - gBm chuyển regime: WK 90.6% / 87.2% / 91.7%; Moment 93.2% / 74.8% / 99.4%; HMM 58.2% / 41.5% / 63.7%.
  - Merton jump-diffusion: WK 91.3% / 86.9% / 92.8%; Moment 66.6% / 27.3% / 79.8%; HMM 75.1% / 0.66% / 99.9% (HMM gần như không phát hiện regime).
- Độ dài cửa sổ h1: quá nhỏ → nhiễu; qua ngưỡng thì độ chính xác hội tụ; h2 ảnh hưởng ít.

## Giả định / Hạn chế
- **Offline, a posteriori clustering**: toàn bộ chuỗi được dùng để tìm centroid → nếu dùng trực tiếp cho giao dịch sẽ có **look-ahead bias**. Phải tự thiết kế phiên bản rolling: fit centroid trên quá khứ, gán cửa sổ mới nhất (đã đóng) vào centroid gần nhất.
- Gán nhãn cho **đoạn**, không phải cho thời điểm; một quan sát thuộc nhiều đoạn chồng lấn → cần quy tắc gán (dùng đoạn kết thúc tại t).
- Không có backtest chiến lược, không có phí giao dịch; HMM so sánh được cài đặt "đã điều chỉnh" — mức công bằng của so sánh chưa rõ.
- Không có cơ chế persistence rõ ràng (khác jump model) → có thể nhảy nhiều; độ trễ ≈ h1/2.
- Chọn k không tự động.

## Áp dụng VN/Úc (ngày)
- Với dữ liệu ngày: h1 ≈ 20 ngày (1 tháng), h2 ≈ 15–19 → mỗi phân phối chỉ 20 điểm → ước lượng phân phối nhiễu; cân nhắc h1 = 40–60.
- Thú vị cho VN: phân phối lợi suất bị cắt bởi biên độ ±7% → phương pháp không tham số dựa trên quantile hợp lý hơn Gaussian HMM.
- Có thể dùng làm **phương pháp ML/không tham số** trong bộ 3, so sánh với jump model và Bayes HMM.

## Kiến thức tiên quyết
Optimal transport cơ bản (W_p 1 chiều = L_p giữa hàm quantile), k-means, MMD (kernel two-sample test).

## Code/package
Không thấy repo chính thức trong bài (chưa kiểm tra GitHub). W_1 1D có trong `scipy.stats.wasserstein_distance`; OT tổng quát: `POT` (Python Optimal Transport).
