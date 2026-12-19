# Masegosa, Nielsen, Langseth, Ramos-López, Salmerón & Madsen (2017) — Hierarchical power priors (HPP)

- **Trích dẫn:** Masegosa, A., Nielsen, T. D., Langseth, H., Ramos-López, D., Salmerón, A. & Madsen, A. L. (2017). Bayesian models of data streams with hierarchical power priors. *Proceedings of the 34th International Conference on Machine Learning (ICML 2017)*, PMLR 70, 2334–2343.
  - **Sửa thông tin:** bài đăng ở **ICML 2017**, không phải NeurIPS (giao việc ghi NeurIPS; bản PDF ghi rõ "Proceedings of the 34th ICML, Sydney, PMLR 70"). Số trang 2334–2343 lấy từ R3, chưa đối chiếu trên trang PMLR.
- **File:** `papers/round5/masegosa_2017_icml.pdf` (proceedings.mlr.press/v70/masegosa17a/masegosa17a.pdf, open access).
- **Mức đọc:** **đọc toàn văn** bài chính (9 trang). **Chưa đọc** supplementary (chứa chứng minh Theorem 1, Lemma 2 và mô tả chi tiết mô hình thực nghiệm). Bản mở rộng *Mathematics* 8(11):1942 (2020) chưa đọc.

## Mô hình
- Mô hình Bayes network liên hợp họ mũ, tham số toàn cục $\beta$, biến ẩn cục bộ $z$, dữ liệu đến theo **lô** $x_t$.
- **Power prior như mô hình chuyển ngầm** (§4.1), mượn trực tiếp từ Özkan et al. (2013) và Kárný (2014): ràng buộc $\mathrm{KL}(p(\beta_t\mid x_{1:t-1})\,\|\,p_\delta) \le \kappa$, nghiệm entropy cực đại
  $\hat p(\beta_t\mid x_{1:t-1},\rho_t) \propto p_\delta(\beta_t\mid x_{1:t-1})^{\rho_t}\,p_u(\beta_t)^{1-\rho_t}$ (6).
  Với họ mũ, prior bước t có tham số tự nhiên $\rho_t\lambda_{t-1} + (1-\rho_t)\alpha_u$ ($\alpha_u$ = tham số của prior không thông tin $p_u$). Đây **chính là stabilized forgetting có prior làm phân phối thay thế**.
- **Lemma 1:** với ρ hằng, sơ đồ trùng với áp dụng đệ quy **power prior** của Ibrahim & Chen (2000): $p(\beta\mid x_1,x_0,\rho) \propto p(x_1\mid\beta)p(x_0\mid\beta)^\rho p(\beta)$. Trích Ibrahim et al. (2003): power prior là prior tối ưu theo nghĩa cực tiểu tổ hợp lồi của hai KL.
- **Equivalent sample size:** $\lim_{t\to\infty}\mathrm{ESS}_t = |x_t|/(1-\rho)$ (8) khi lô có kích thước cố định (đây là "ESS" theo nghĩa số mẫu tương đương của posterior, **không phải** ESS của trọng số importance).
- **Hierarchical power prior (§4.2):** đặt prior **truncated exponential** trên [0,1] cho $\rho_t$: $p(\rho_t\mid\gamma) = \gamma e^{-\gamma\rho_t}/(1-e^{-\gamma})$ (9); chỉ cho phép truncated exponential hoặc Normal phương sai cố định cắt cụt để giữ cập nhật biến phân dạng đóng. Mỗi $\rho_t$ độc lập theo thời gian (không có động học trên ρ).
- **Suy luận biến phân (§4.3):** mô hình hết liên hợp vì $\rho_t$; dùng cận dưới kép $\hat L \le L$ (Theorem 1) dựa trên tính lồi của log-normalizer $a_g(\rho\lambda_{t-1} + (1-\rho)\alpha_u) \le \rho a_g(\lambda_{t-1}) + (1-\rho)a_g(\alpha_u)$. Gradient theo $\lambda_t,\phi_t$ của hai cận trùng nhau (Corollary 1), nên cập nhật như mô hình liên hợp thường (VMP).
- **Lemma 2:** natural gradient theo tham số biến phân $\omega_t$ của $q(\rho_t)$:
  $\hat\nabla_{\omega_t}\hat L = \mathrm{KL}(q(\beta_t\mid\lambda_t)\,\|\,p_u) - \mathrm{KL}(q(\beta_t\mid\lambda_t)\,\|\,p_\delta(\beta_t\mid\lambda_{t-1})) + \gamma - \omega_t$ (13).
  Diễn giải: nếu prior không thông tin khớp posterior mới tốt hơn posterior cũ (cộng ngưỡng γ) thì $\omega_t<0$, $E[\rho_t] = 1/(1-e^{-\omega_t}) - 1/\omega_t < 0{,}5$ → quên mạnh ("drift zone").
- **MHPP (§4.4):** một $\rho^{(i)}$ riêng cho mỗi tham số toàn cục, độc lập → partial forgetting học được.

## Thực nghiệm và số liệu
- Cấu hình: VMP, dừng sau 100 vòng hoặc khi cận dưới tăng < 0,01%; prior không thông tin; **γ = 0,1**. So với SVB (Broderick 2013), PVB (4 cấu hình M, ν), SVB-PP (ρ = 0,9; 0,99), SVB-HPP, SVB-MHPP.
- **Dữ liệu nhân tạo Beta–Binomial:** 100 bước, mỗi bước 100 mẫu; p = 0,2 (30 bước) → 0,5 (30 bước) → 0,8 (40 bước). SVB chỉ là trung bình chạy; SVB-PP với ρ ≈ PVB với ν = 1−ρ; SVB-HPP "gần như trùng mô hình thật"; $E[\rho_t]$ rơi rõ tại t = 30 và t = 60; với lô 1.000 mẫu thì E[ρ] tự tin hơn về việc không có drift.
- **Ba bộ dữ liệu thật**, chỉ số là **tổng test marginal log-likelihood (TMLL)** trên 1/3 mỗi lô (lấy ngẫu nhiên trong lô, **không phải dự báo lô kế tiếp**). Table 1 (cao hơn là tốt hơn):

  | Phương pháp | Electricity | GPS | Finance |
  |---|---|---|---|
  | SVB | −44,91 | −1,93 | −19,84 |
  | PVB (M = 10k, ν = 0,1) | — | −2,03 | −22,29 |
  | PVB (M = 10k, ν = 0,01) | — | −2,72 | −22,57 |
  | PVB (M = \|x_t\|, ν = 0,1) | — | −1,88 | −21,81 |
  | PVB (M = \|x_t\|, ν = 0,01) | — | −2,42 | −22,07 |
  | SVB-PP ρ = 0,9 | −43,92 | −1,89 | **−19,05** |
  | SVB-PP ρ = 0,99 | −44,80 | −1,92 | −19,78 |
  | SVB-HPP | −40,06 | −1,86 | −19,83 |
  | SVB-MHPP | **−40,03** | **−1,74** | −19,40 |

  - **Electricity** (thị trường điện hai bang của Úc, 45.312 dòng nửa giờ, lô theo tháng): mô hình là **hồi quy tuyến tính Bayes** (nhãn nhị phân xem như Gauss), prior Gauss cho hệ số, Gamma cho phương sai. PVB không áp dụng được. HPP/MHPP tốt nhất, khác biệt xuất hiện sau tháng thứ 9.
  - **Finance** (≈50.000 khách hàng, 62 tháng, naive Bayes với mixture): **SVB-PP ρ = 0,9 thắng** HPP/MHPP sau tháng 30; tác giả kết luận "SVB-PP có lợi khi drift đều và hạn chế, nếu đã tìm được ρ tối ưu".
- Không có khoảng tin cậy, không có kiểm định thống kê, không báo cáo thời gian chạy. Số lô nhỏ (24–62).

## Hệ quả cụ thể cho AU-A / VN-A / VN-B
1. **Novelty AU-A thu hẹp thêm, đáng kể.**
   - Target "stabilized forgetting với prior làm phân phối thay thế" = power prior đệ quy (Lemma 1) = Özkan 2013 eq. (10)–(12). Masegosa đã áp nó cho **hồi quy tuyến tính Bayes có phương sai chưa biết** (Electricity). Tức AU-A tầng (a) với λ cố định **không có gì mới** về phương pháp; chỉ là ứng dụng.
   - **Học λ online** (HPP) và **λ riêng theo tham số** (MHPP = partial forgetting học được) đã có ở dạng biến phân. AU-A đang dự định "online BMA trên lưới λ" + "partial forgetting (Dedecius)". Cả hai ý đều có tiền lệ trực tiếp; AU-A phải trích Masegosa 2017 ở cả hai chỗ.
   - Phần **còn lại** sau Masegosa: (i) suy luận **SMC/IBIS** (không phải VB) cho power posterior, kèm phân tích trọng số/ESS importance (Masegosa không có); (ii) likelihood **không liên hợp** (Student-t) — Masegosa giới hạn ở họ mũ liên hợp; (iii) mixed model/penalized spline với tham số phương sai $\sigma_u^2$; (iv) đánh giá **prequential** (dự báo bước kế tiếp) và kinh tế trên tài chính. Novelty AU-A nên ghi **2/5** (thay vì 2–3/5), trừ khi làm thêm (ii)+(iii) cẩn thận.
2. **Thiết kế nên đổi:**
   - **Thêm baseline SVB-PP/HPP** — nhưng ở bài toán Gauss liên hợp, SVB-PP **trùng** lời giải đóng NIG-forgetting (không có biến ẩn cục bộ nên VB chính xác). Vì vậy baseline thực chất là "tầng (a) với λ học online". Cách rẻ nhất: cài **HPP dạng đóng** cho NIG (cập nhật ω theo Lemma 2, ρ_t = E[ρ_t]) bên cạnh online BMA trên lưới λ. So sánh "BMA trên lưới λ (Raftery/Dangl–Halling)" với "HPP (Masegosa)" là một câu hỏi phụ hợp lệ, rẻ, và trả lời trực tiếp phản biện "λ chọn tay".
   - Lưu ý **khác biệt định nghĩa ESS**: báo cáo AU-A phải phân biệt ESS importance (Kong) với "equivalent sample size" $\approx 1/(1-\lambda)$ của power posterior (Masegosa eq. 8; Özkan App. A.2). Nên vẽ cả hai theo thời gian; điểm sụt của "equivalent sample size" dưới HPP là một chỉ báo drift có thể so với BOCPD trong VN-C.
   - Đánh giá: Masegosa dùng TMLL trên phần test **trong cùng lô** — không phải forecast. AU-A dùng log score một bước trước là chặt hơn; nên nói rõ khác biệt này khi trích.
3. **Bằng chứng thực nghiệm cần nhớ:** ở bộ Finance, λ cố định tốt (ρ = 0,9) **thắng** HPP. Nên dự kiến (và preregister) khả năng "forgetting học được không thắng forgetting cố định tốt" trên ASX/VN30.
4. **VN-B:** không liên quan trực tiếp. VN-C: E[ρ_t] của HPP là một detector drift Bayes rẻ, có thể thêm như biến thể "forgetting-based change signal" so với BOCPD (tùy chọn, không bắt buộc).
