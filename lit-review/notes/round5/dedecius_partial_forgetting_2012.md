# Dedecius, Nagy & Kárný (2012) và Dedecius & Hofman (2012) — Partial forgetting

## 1. Dedecius, Nagy & Kárný (2012)

- **Trích dẫn:** Dedecius, K., Nagy, I. & Kárný, M. (2012). Parameter tracking with partial forgetting method. *International Journal of Adaptive Control and Signal Processing* 26(1), 1–12. DOI 10.1002/acs.1270 (đăng online 2011).
- **File:** `papers/round5/dedecius_nagy_karny_2012_acs.pdf` — bản PDF Wiley trên kho UTIA (`library.utia.cas.cz/separaty/2012/AS/dedecius-0370448.pdf`).
- **Mức đọc:** **đọc toàn văn** (12 trang) qua trích xuất văn bản; công thức Proposition 1 bị vỡ ký tự một phần, chỉ ghi lại cấu trúc. Appendix A (ví dụ có chú thích) không trích được nội dung.

### Mô hình và thuật toán
- Hồi quy Gauss $y_t \sim N(\psi_t'\theta, r)$, prior liên hợp **Gauss-inverse-Wishart** $GiW(V,\nu)$; cập nhật dữ liệu $V_{t|t} = V_{t|t-1} + \Psi_t\Psi_t'$, $\nu_{t|t} = \nu_{t|t-1} + 1$ (15), với $\Psi_t = [y_t, \psi_t']'$ — tương đương RLS.
- **Partial forgetting** (§3): ba giả thuyết về time update:
  - $H_0$: không tham số nào đổi ($f_{t+1|t} = f_{t|t}$);
  - $H_1$: mọi tham số đổi, posterior thay bằng phân phối thay thế $g_{t|t}$ (ví dụ posterior đã "flatten" bằng exponential forgetting);
  - $H_2$: chỉ **offset** (intercept) đổi: giữ điều kiện $f(\theta_2..\theta_N\mid\theta_1)$, thay marginal của $\theta_1$ bằng $h_{t|t}(\theta_1)$.
- Xác suất giả thuyết cập nhật bằng predictive (6), (19) (tỷ số tích phân chuẩn hóa GiW), rồi **forgetting cấp hai** $\pi_{i;t+1|t} \propto \pi_{i;t|t}^{\alpha}$ (7), α ∈ (0,1); "kinh nghiệm cho thấy α > 0,95 phù hợp".
- Hỗn hợp GiW (17) được **chiếu về một GiW** bằng cực tiểu KL kỳ vọng (Theorem 2 cho KL giữa hai GiW; Proposition 1 cho thống kê tối ưu, bậc tự do giải từ phương trình bậc hai sau khi xấp xỉ digamma).

### Kết quả (số liệu)
- Mô phỏng AR(1) có offset: $\theta_1 = 0{,}95$ cố định, offset $\theta_2 = 1{,}5$ (t ≤ 100) rồi đổi theo hàm bậc ba; nhiễu sd 0,1; 20 mẫu đầu làm prior, 180 mẫu ước lượng. Flatten 0,85; α = 0,99. MSE: 0,0022 cho $\theta_1$; 0,8815 cho $\theta_2$.
- Dữ liệu lưu lượng giao thông Praha: RMSE dự báo một bước **5,328** (partial forgetting) so với **6,039** (exponential forgetting 0,98) và **5,294** ("vector forgetting" với 0,85 cho offset và 0,99 cho động học, nhưng tác giả nói tổ hợp này có được nhờ "intensive optimization"). Tham số partial forgetting "chọn trực tiếp, không tối ưu".

## 2. Dedecius & Hofman (2012)

- **Trích dẫn:** Dedecius, K. & Hofman, R. (2012). Autoregressive model with partial forgetting within Rao-Blackwellized particle filter. *Communications in Statistics – Simulation and Computation* 41(5), 582–589. DOI 10.1080/03610918.2011.598992.
- **File:** `papers/round5/dedecius_hofman_2012_cssc.pdf` — bản trên kho UTIA. **Lưu ý:** file chỉ ≈ 3 trang khổ hội nghị (không có tên tạp chí, không có số trang), nên **là bản preprint ngắn**, có thể khác bản tạp chí 8 trang.
- **Mức đọc:** đọc toàn văn bản preprint này.

### Mô hình và thuật toán
- Tổng quát hóa partial forgetting: N+2 giả thuyết (không đổi; từng tham số $\Theta_i$ đổi riêng qua toán tử forgetting $F$; tất cả đổi). Hỗn hợp $\sum_i \pi_{i,t} q_i(\Theta_{t+1}\mid Y^t)$ (6) chiếu về một GiW bằng KL (7).
- Khác bài trên: **trọng số π không cập nhật Bayes giải tích mà được lấy mẫu bằng particle filter**: $\pi_t\mid\pi_{t-1}\sim\mathrm{Dir}(\pi_{t-1}/\Delta + s)$ (19); trọng số particle $w_t^{(j)} \propto p(y_t\mid\pi_t^{(j)})w_{t-1}^{(j)}$ (proposal = transition). Với mỗi particle π, phần hồi quy GiW được cập nhật giải tích (Rao–Blackwell).
- Thí nghiệm duy nhất: AR(2) có intercept xấp xỉ thành phần x của hệ Lorenz + nhiễu N(0,1), forgetting 0,95, 500 mẫu; **chỉ có hình, không có bảng số**; "sau khoảng 100 mẫu học, bộ ước lượng ổn định".

## Hệ quả cụ thể cho AU-A / VN-A / VN-B
1. **Partial forgetting đã có hai dạng**: (a) hỗn hợp giả thuyết + chiếu KL (Dedecius et al.), (b) λ riêng theo tham số ("vector/directional forgetting", Kulhavý–Kárný 1984; MHPP của Masegosa 2017). Biến thể "chỉ chiết khấu intercept và σ²" trong AU-A **trùng ý tưởng H₂ của Dedecius et al. (offset đổi nhanh, động học ổn định)**. Phải trích, không nhận là mới.
2. **Thiết kế nên đổi (AU-A tầng a):** cách rẻ nhất để có partial forgetting trong NIG/GiW là dùng **dạng ma trận thông tin** $V$ như bài: forgetting riêng khối intercept tương đương flatten marginal của offset. Với HAR (offset + 3 hệ số + spline), có thể đặt 3 giả thuyết: {không đổi, mọi tham số đổi λ = 0,98, chỉ intercept đổi}. Đây là thay thế có nguyên tắc cho "lưới λ" và khớp đúng câu chuyện "mức volatility dài hạn trôi, còn persistence ổn định".
3. **Ý nghĩa cho câu hỏi Q2 ("khi nào SMC cần"):** Dedecius & Hofman dùng PF chỉ cho **trọng số giả thuyết** (một biến chiều thấp), phần còn lại giải tích. Điều này khớp nhận định của R1: với Gauss, không cần SMC trên θ. Một baseline "RBPF trên siêu tham số forgetting" (λ hoặc π) là hợp lý để so với online BMA trên lưới λ; nhưng với 1–2 siêu tham số, lưới tất định gần như chắc chắn đủ — ghi nhận điều này thay vì cài RBPF.
4. **Bằng chứng số:** trong ví dụ giao thông, partial forgetting không tối ưu (5,33) gần với vector forgetting tối ưu hóa mạnh (5,29) và tốt hơn EF 0,98 (6,04). Không có kiểm định thống kê; chỉ là một chuỗi. Không dùng như bằng chứng mạnh.
5. VN-A: partial forgetting offset hợp với các đứt gãy mức (biên độ 2013, T+2 2022, KRX 2025). VN-B: không liên quan trực tiếp.
