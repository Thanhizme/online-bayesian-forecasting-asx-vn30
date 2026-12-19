# ter Horst, Rodriguez, Gzyl & Molina (arXiv 0901.1315) — SV dùng giá open/close/high/low, lọc bằng SMC

- **Trích dẫn:** ter Horst, E., Rodriguez, A., Gzyl, H. & Molina, G. (2009). Stochastic volatility models including open, close, high and low prices. arXiv:0901.1315 [q-fin.ST], v1 9/1/2009.
  - **Sửa thứ tự tác giả:** bản PDF ghi ter Horst là tác giả đầu (R3 và PROPOSALS gọi "Rodriguez et al."). Nên trích "ter Horst et al. (2009)". Chưa xác minh bài có bản đăng tạp chí hay không (nhiều khả năng có, nhưng phiên này không kiểm tra) — chỉ trích bản arXiv.
- **File:** `papers/round5/rodriguez_etal_0901.1315.pdf`.
- **Mức đọc:** **đọc toàn văn** §1–6.2 (gồm Theorem 1, thuật toán, mô phỏng, S&P 500 tuần); lướt phần so sánh với VIX và phụ lục chứng minh.

## Mô hình
- Rời rạc hóa Euler của SV: $y_t = \mu + y_{t-1} + \epsilon^1_t$, $\epsilon^1_t\sim N(0,\sigma_t^2)$; $\log\sigma_t = \alpha + \phi(\log\sigma_{t-1} - \alpha) + \epsilon^2_t$, $\epsilon^2\sim N(0,\tau^2)$ (4–5). Trong mỗi kỳ, giá là Brownian có drift với σ_t **hằng**.
- **Theorem 1 / Corollary 1:** mật độ đồng thời của (min $m_t$, max $M_t$, close $y_t$) cho trước giá mở $y_{t-1}$ và σ_t là một **chuỗi vô hạn** (công thức (7), dạng phản xạ của Feller), hợp lệ khi $m_t \le \min(y_t, y_{t-1})$, $M_t \ge \max(y_t, y_{t-1})$. Marginal hóa cho ra likelihood (range + close) của Brandt–Jones 2005 (8) và likelihood chỉ range của Alizadeh–Brandt–Diebold 2002 (9). Thực tế < 20 số hạng là đủ.
- Khoảng trống qua đêm (open ≠ close hôm trước) xử lý bằng cách thay $y_{t-1}$ bằng giá mở $x_t$ trong (6)–(7).
- Thiếu high hoặc low: dùng marginal đóng tương ứng (§5).
- Prior: $\mu\sim N$, $\alpha\sim N$, $\phi\sim\mathrm{Beta}$, $\tau^2\sim IG$; **prior phải proper** vì dùng SMC.
- **Suy luận:** auxiliary PF với học tham số kiểu **Liu & West (2001)** — kernel shrinkage với "discount factor" δ ∈ (0,5; 1), $a = (3\delta - 1)/(2\delta)$; tham số biến đổi về ℝ (logit φ, log τ²). Theo dõi ESS.

## Kết quả (số liệu)
- **Mô phỏng:** 100 bộ dữ liệu × 156 kỳ (tuần), α = −3,75, φ = 0,9, τ = 0,11; giá mô phỏng trên lưới 1.000 điểm/kỳ; 30.000 particle; prior đặt quanh giá trị thật. Tỷ số sai số (median [5%; 95%]):
  - chỉ close (STSV) / chỉ range (RASV): RMSD 1,43 [1,21; 1,64], MAD 1,46 [1,05; 1,82] → range **tốt hơn rõ** close-to-close;
  - RASV / range+close (RCSV): 1,02 [0,90; 1,13];
  - RCSV / đầy đủ OHLC (EXSV): 1,06 [0,92; 1,22]; RASV/EXSV: 1,07 [0,97; 1,18] → thêm mức max/min **chỉ cải thiện 5–10%**, đôi khi kém hơn.
  - Sai số tuyệt đối của drift μ: RASV/EXSV median 1,12 [0,93; 1,46].
- **S&P 500 tuần**, 21/4/1997–9/4/2007 (520 tuần), 100.000 particle: EXSV cho $\nu = e^\alpha$ = 0,1546 (CI 90%: 0,1510–0,1670), φ = 0,8935 (0,8832–0,9134); STSV cho φ cao hơn (0,9690; 0,9245–0,9873). φ ước lượng **rơi đột ngột** tuần 24/1/2000 (lợi suất ≈ −11%) và τ tăng — dấu hiệu cần nhảy volatility, đồng thời là minh họa nhược điểm của học tham số kiểu Liu–West. ESS suy giảm mạnh hơn với EXSV (likelihood chặt hơn). Không có đánh giá dự báo ngoài mẫu.

## Hệ quả cụ thể cho AU-A / VN-A / VN-B
1. **VN-B (quan trọng):** likelihood chính xác của (open, high, low, close) dưới Brownian cho trước σ là **thành phần sẵn có** cho phương trình quan sát. Với price limit, quan sát bị cắt khi $M_t$ hoặc $m_t$ chạm trần/sàn: có thể thay mật độ bằng **xác suất "max ≥ trần"** (tích phân của (6) theo b) cho những ngày chạm trần. Đây là cách tự nhiên, chặt chẽ để kết hợp **range + censoring** trong PF — có lẽ chưa ai làm cho price limit (cần kiểm Hsieh–Yang 2009 toàn văn). Ghi vào VN-B như mở rộng của phương trình quan sát; nhưng phải trích ter Horst et al. 2009 và Brandt–Jones 2005 làm nền.
2. **AU-A/VN-A:** bằng chứng mô phỏng ủng hộ **range thắng close-to-close rõ rệt** (≈ 1,4 lần RMSD), còn thêm open/close/mức max-min chỉ thêm 5–10%. Củng cố khuyến nghị R3: dùng Parkinson/GK + thành phần qua đêm, không cần Yang–Zhang phức tạp. Một biến thể **tầng (c) của AU-A** có thể dùng likelihood range (9) thay cho proxy log-range + nhiễu Gauss — nhưng đó là SV (state-space), không còn là hồi quy HAR; **không đưa vào MVP**.
3. **Học tham số bằng Liu–West** (artificial dynamics + shrinkage δ) là một dạng "forgetting ngầm" trong PF, và ở đây gây ra bước nhảy giả của φ năm 2000. Đây là **baseline/so sánh khái niệm** đáng nêu trong báo cáo AU-A: forgetting tường minh (power posterior) so với artificial dynamics (Liu–West) — cả hai đều cho tham số "trôi", nhưng chỉ cái đầu có target rõ ràng. R3 đã gợi ý Liu–West là baseline tùy chọn; bài này cho ví dụ thực nghiệm về rủi ro của nó.
4. Bài dùng dữ liệu tuần và 30k–100k particle cho 156–520 kỳ; với dữ liệu ngày (~3.000–4.500 ngày) và PF, cần chú ý chi phí và ESS (ESS kém hơn khi likelihood chặt hơn, như EXSV).
