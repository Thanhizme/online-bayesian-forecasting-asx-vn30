# Raftery, Kárný & Ettler (2010) — Online Prediction Under Model Uncertainty via Dynamic Model Averaging (DMA)

- **Trích dẫn:** Raftery, A. E., Kárný, M. & Ettler, P. (2010). Online prediction under model uncertainty via dynamic model averaging: Application to a cold rolling mill. *Technometrics* 52(1), 52–66. DOI: 10.1198/TECH.2009.08104.
- **Link:** https://sites.stat.washington.edu/raftery/Research/PDF/Karny2010.pdf — lưu tại `papers/online_bayes/raftery_karny_ettler_2010_dma.pdf`
- **Mức đọc:** đọc full Mục 3 (one-model và multi-model), thiết lập thí nghiệm và Discussion; lướt chi tiết kỹ thuật cán thép.

## Ý tưởng chính
Có K mô hình hồi quy ứng viên (khác nhau về tập biến). Cho phép **cả hệ số lẫn "mô hình đúng" thay đổi theo thời gian**: mỗi mô hình là một **TVP regression (Kalman filter)**, chỉ số mô hình `L_t` là chuỗi Markov ẩn. Thay vì đặc tả ma trận nhiễu trạng thái W_t và ma trận chuyển K×K, dùng **hai forgetting factor** λ (cho hệ số) và α (cho xác suất mô hình) → rất ít tham số, chạy được với hàng nghìn mô hình.

## Mô hình & công thức
- Một mô hình: `y_t = x_tᵀθ_t + ε_t`, `ε_t ~ N(0, V)`; `θ_t = θ_{t-1} + δ_t`.
  - Predict: `θ_t | Y_{t-1} ~ N(θ̂_{t-1}, R_t)` với **forgetting** `R_t = λ⁻¹ Σ_{t-1}` (thay cho `Σ_{t-1} + W_t`). Tương đương trọng số giảm theo tuổi λ^i; **cửa sổ hiệu dụng h = 1/(1−λ)** (λ = 0.99 → ~100 quan sát).
  - Update Kalman: `θ̂_t = θ̂_{t-1} + R_t x_t (V + x_tᵀR_t x_t)⁻¹ e_t`, `Σ_t = R_t − R_t x_t (V + x_tᵀR_t x_t)⁻¹ x_tᵀR_t`; predictive `y_t | Y_{t-1} ~ N(x_tᵀθ̂_{t-1}, V + x_tᵀR_t x_t)`; V ước lượng bằng moment đệ quy.
- Nhiều mô hình: `π_{t|t-1,k} = (π_{t-1|t-1,k}^α + c) / Σ_l (π_{t-1|t-1,l}^α + c)`, c = 0.001/K tránh xác suất về 0 do quan sát bất thường. Update `π_{t|t,k} ∝ π_{t|t-1,k} · N(y_t; dự báo mô hình k)`. Dự báo DMA = `Σ_k π_{t|t-1,k} ŷ_t^{(k)}`.
- Xấp xỉ then chốt: cập nhật θ^{(k)} có điều kiện L_t = k cho từng mô hình độc lập (tránh bùng nổ K^t thành phần).
- α = λ = 1 → **Recursive Model Averaging** (BMA tuần tự chuẩn).

## Kết quả
Dữ liệu cán thép (19.058 mẫu, có trễ đo): λ = α = 0.99, không nhạy trong 0.97–0.995. Với 3 mô hình vật lý, DMA nhanh chóng dồn xác suất vào mô hình tốt nhất nhưng không hấp thụ. Gộp mọi tổ hợp biến tốt hơn chỉ dùng vài mô hình vật lý; "chi phí không biết mô hình đúng" nhỏ. Mô phỏng: theo dõi được hệ số thay đổi và sự chuyển mô hình (log posterior odds đổi dấu sau thời điểm đổi).

## Giả định
Mỗi mô hình tuyến tính-Gauss có điều kiện; forgetting thay cho mô hình tường minh của W_t và Q.

## Hạn chế
Forgetting chọn tay; bỏ qua tương tác giữa mô hình; nhiễu Gauss phương sai hằng (returns đuôi dày → cần V thay đổi theo thời gian, xem Koop & Korobilis dùng EWMA).

## Áp dụng cho trading dữ liệu ngày VN/Úc
- K mô hình dự báo return/volatility ngày (AR(1), momentum, return S&P500 đêm trước, tỷ giá USD/VND, giá dầu/quặng sắt cho ASX...) → DMA cho dự báo + **xác suất mô hình theo thời gian** (một dạng "regime" diễn giải được: "regime nào thì biến nào có ích").
- Dữ liệu ngày nhiễu lớn → λ nên gần 1 hơn (0.995–0.999); chọn λ, α trên cửa sổ train hoặc trung bình Bayes trên lưới (như Dangl–Halling).
- Chi phí: 2^10 = 1024 Kalman filter nhỏ × 5.000 ngày — giây đến phút.

## Kiến thức tiên quyết
Hồi quy Bayes tuyến tính, Kalman filter, BMA.

## Code/package công khai
R package `dma` (CRAN; tài liệu tại hanase.r-universe.dev/dma — đã xác minh tồn tại). Python: chưa xác minh package chuẩn; thuật toán ngắn, tự viết được.
