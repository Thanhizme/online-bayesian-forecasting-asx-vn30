# Özkan, Šmídl, Saha, Lundquist & Gustafsson (2013) — Marginalized adaptive particle filtering (MAPF)

- **Trích dẫn:** Özkan, E., Šmídl, V., Saha, S., Lundquist, C. & Gustafsson, F. (2013). Marginalized adaptive particle filtering for nonlinear models with unknown time-varying noise parameters. *Automatica* 49(6), 1566–1575. DOI 10.1016/j.automatica.2013.02.046.
- **File:** `papers/round5/ozkan_2013_mapf_utia.pdf` (bản PDF trên kho thư viện UTIA của Viện Hàn lâm Séc, `library.utia.cas.cz/separaty/2013/AS/smidl-0393047.pdf`; là bản dàn trang của Automatica). Link people.isy.liu.se không phân giải DNS được lúc tải (18/11/2026).
- **Mức đọc:** **đọc toàn văn** (10 trang, gồm Appendix A.1–A.2), qua trích xuất văn bản. Công thức đối chiếu trên bản text UTF-8; hình (Fig. 1–11) chỉ đọc chú thích, không xem ảnh.

## Bài toán
State-space phi tuyến $x_t = f_t(x_{t-1},u_{t-1}) + g_t(\cdot)v_t$, $y_t = h_t(x_t,u_t) + d_t(\cdot)w_t$ (19a–b). Nhiễu $e_t=[v_t; w_t]$ thuộc họ mũ với **tham số $\theta_t$ chưa biết và thay đổi chậm** (mean và covariance của nhiễu, ví dụ offset cảm biến). Không đặc tả mô hình tiến hóa $p(\theta_{t+1}\mid\theta_t)$.

## Cơ chế forgetting (phần lõi, §2)
- Measurement update liên hợp (3): $V_{t|t} = V_{t|t-1} + U(e_t)$, $\nu_{t|t} = \nu_{t|t-1} + 1$ ($\nu$ = bộ đếm số mẫu hiệu dụng).
- Time update: thay vì mô hình chuyển tường minh, ràng buộc $\mathrm{KL}(p(\theta_{t+1}\mid e_{1:t})\,\|\,p_{const}) \le \kappa$ (6), với $p_{const}$ là predictive khi tham số không đổi (8). Chọn phân phối **entropy cực đại** thỏa (6).
- **Theorem 1:** nghiệm là $\hat p(\theta_{t+1}\mid e_{1:t},\lambda_t) \propto p_{const}(\theta_{t+1}\mid e_{1:t})^{\lambda_t}\,u(\theta_{t+1})^{1-\lambda_t}$ (10), với $u$ là "invariant measure"; $\lambda_t$ giải từ $\mathrm{KL}(\hat p\|p_{const}) = \kappa$ (11). $\kappa=0 \Rightarrow \lambda=1$; $\kappa\to\infty \Rightarrow \lambda\to 0$ và $u$ đóng vai prior.
- Trong họ mũ, (10) chỉ là phép trộn tuyến tính của sufficient statistics (12): $\nu_{t+1|t} = \lambda\nu_{t|t} + (1-\lambda)\nu_u$, $V_{t+1|t} = \lambda V_{t|t} + (1-\lambda)V_u$.
- Ví dụ Normal (Example 2, $u=1$): mean giữ nguyên, phương sai $\sigma^2_{t+1|t} = \sigma^2_{t|t}/\lambda$ — **tương đương lọc Bayes với mô hình chuyển** $p(\mu_{t+1}\mid\mu_t) = N(\mu_t, (1/\lambda - 1)\sigma^2_{t|t})$ (16), tức đúng forgetting của Raftery et al. 2010. Phương trình (15) cho λ chỉ phụ thuộc κ: κ = 1 → λ = 0,222; κ = 0,01 → λ = 0,824.
- Example 3 (Inverse-Gamma cho tham số scale): forgetting giữ dạng IG với $u$ = Jeffreys $1/r$ (improper), $V_u=0$, $\nu_u = 1$ (theo cách gán của bài).
- §2.3: (12) chính là **exponential forgetting** cổ điển (Jazwinski 1979; Kulhavý–Zarrop 1993 theo lối quyết định; Kárný–Dedecius 2012 theo entropy cực đại). Chọn λ (hay κ) là "câu hỏi mở"; bài **chọn λ hằng và tune tay**; Bayes cho λ "nằm ngoài phạm vi".
- **Appendix A.2 (quan trọng cho AU-A):** nếu $\theta$ thực ra tĩnh và $u$ là một prior cố định $p_u$, thế đệ quy cho
  $\hat p(\theta\mid e_{1:t}) \propto u(\theta)\prod_{\tau=1}^t p(e_\tau\mid\theta)^{\lambda^{t-\tau}}$,
  tức "ước lượng tham số tĩnh trên cửa sổ mũ, số bản ghi hiệu dụng $1/(1-\lambda)$". Bài cảnh báo: posterior **có thể bị prior lấn át khi λ nhỏ**. (Đây đúng là target "stabilized forgetting, prior không chiết khấu" của AU-A; xem R1 §2.2.)

## Thuật toán (§3–4)
- Marginalized PF: $p(x_{0:t},\theta_t\mid y_{0:t}) \approx \sum_i \omega_t^{(i)} p(\theta_t\mid V_{t|t}^{(i)},\nu_{t|t}^{(i)})\,\delta(x_{0:t}-x^{(i)}_{0:t})$ (23). Mỗi particle mang **sufficient statistics riêng** của tham số nhiễu.
- Algorithm 1, mỗi bước: (i) time update statistics bằng (12); (ii) lấy mẫu $x_t^{(i)}\sim q$; (iii) suy ra $e_t^{(i)}$ (22); (iv) trọng số $\omega_t^{(i)} \propto \omega_{t-1}^{(i)}\,p(y_t,x_t^{(i)}\mid\cdot)/q$, với predictive marginal (26) = Jacobian × predictive họ mũ (4); (v) measurement update statistics (3); (vi) resample khi $N_{eff}$ dưới ngưỡng, **copy statistics** theo particle.
- Gauss (Algorithm 2): prior Normal–inverse-Wishart, cập nhật (28): $\gamma_{t|t} = \gamma_{t|t-1}/(1+\gamma_{t|t-1})$, $\hat\mu_{t|t} = \hat\mu_{t|t-1} + \gamma_{t|t}(e_t-\hat\mu_{t|t-1})$, $\nu_{t|t}=\nu_{t|t-1}+1$, $\Lambda_{t|t} = \Lambda_{t|t-1} + (1+\gamma_{t|t-1})^{-1}(\hat\mu_{t|t-1}-e_t)(\cdot)'$; time update (29): $\gamma_{t|t-1} = \gamma_{t-1|t-1}/\lambda$, $\nu_{t|t-1} = \lambda\nu_{t-1|t-1}$, $\Lambda_{t|t-1} = \lambda\Lambda_{t-1|t-1}$ (theo Peterka 1981). Predictive là **Student-t** đa biến bậc tự do $\nu_{t|t-1}-d+1$ (30).
- Remark 4: λ = 1 quy về Storvik (2002) và gặp path degeneracy / tích lũy sai số (Chopin et al. 2010). Với λ < 1, posterior có tính "exponential forgetting" (Crisan–Doucet 2002) nên degeneracy "ít nghiêm trọng hơn". **Không có bước MCMC move**; không có tham số tĩnh nào được ước lượng ngoài tham số nhiễu.

## Kết quả (số liệu)
- Ví dụ chuẩn (33–34) (mô hình phi tuyến kinh điển), 4.000 bước, mean/variance nhiễu đổi theo thời gian; 100 lần Monte Carlo. Đối thủ: PF trạng thái tăng cường (random walk 5% cho mean, IG Markov cho phương sai; bước 5% được chọn tốt nhất trong 1–10%).
- λ = 0,98 chọn theo RMS trung bình qua 100 lần MC với nhiều giá trị λ (tức **tune trên chính thí nghiệm mô phỏng**).
- MAPF 100 particle ≈ PF tăng cường 500 particle về RMS trạng thái; MAPF 500 particle ≈ oracle PF (biết tham số thật) 100 particle.
- Runtime (Table 1, giây; 50/100/200/500/1000 particle): MAPF 0,95/1,24/1,89/4,71/12,96; tăng cường 0,87/1,04/1,67/4,40/12,88 → cùng bậc chi phí.
- §5.2: λ = 0,98 bám nhanh nhưng nhiễu; λ = 0,995 mượt nhưng chậm (chỉ minh họa bằng một lần chạy, không có bảng).
- Ứng dụng odometry (dữ liệu thật, xe ở Linköping): ước lượng sai lệch bán kính lốp với sai số dưới 1 mm (chênh lệch thật ≈ 1,5 mm và 1,9 mm).

## Hệ quả cụ thể cho AU-A / VN-A / VN-B
1. **Novelty thu hẹp thêm (AU-A).** Target của AU-A, $p_0(\theta)\prod_i p(y_i\mid\theta)^{\lambda^{n-i}}$, **đã được viết tường minh** ở Appendix A.2 của Özkan et al., kèm diễn giải "cửa sổ mũ hiệu dụng $1/(1-\lambda)$" và cảnh báo prior lấn át. Cách cập nhật sufficient statistics có forgetting cho từng particle (12)/(29) cũng chính là thứ AU-A định làm ở tầng (b) với Gauss. Không được trình bày "stabilized forgetting với prior làm phân phối thay thế" như ý của mình; trích Kulhavý–Zarrop 1993 + Özkan et al. 2013 (Theorem 1, eq. 12, App. A.2).
2. **Khác biệt còn lại so với AU-A** (cần nêu rõ trong báo cáo):
   - Özkan forgetting ở **time update** của một filter (tham số nhiễu của state-space; trạng thái mới là thứ được lấy mẫu). AU-A dùng IBIS/resample–move: particle **là** tham số tĩnh–theo–cửa sổ, có **bước MCMC move** trên posterior lũy thừa. Ý nghĩa: trong IBIS, trọng số tăng dần là $p(y_{n+1}\mid\theta)\tilde L_n(\theta)^{\lambda-1}$; ở MAPF trọng số chỉ là predictive Student-t vì forgetting được áp lên phân phối có điều kiện giải tích. Với tham số không liên hợp (Student-t, spline với $\sigma_u$), MAPF không áp dụng được trực tiếp.
   - Özkan không phân tích ESS/degeneracy theo λ ngoài một nhận xét định tính (Remark 4). Q3 của AU-A (ESS theo λ và P) vẫn là đóng góp phân tích hợp lệ.
3. **Thiết kế nên đổi:**
   - Với Gauss liên hợp (tầng a), cập nhật (12) với $u = p_0$ cho **dạng đóng** NIG có forgetting: $\nu \leftarrow \lambda\nu + (1-\lambda)\nu_0$, $V \leftarrow \lambda V + (1-\lambda)V_0$. Viết tầng (a) đúng theo dạng này và dùng làm **oracle kiểm thử** cho IBIS (tầng b). Unit test: IBIS-λ phải khớp NIG-forgetting dạng đóng.
   - Ghi rõ lựa chọn $u$: Özkan dùng invariant measure không thông tin (Jeffreys) → giống "forgetting thuần"; AU-A dùng prior thật → "stabilized". Nên chạy **cả hai** như một biến thể nhỏ (với $u$ Jeffreys thì phải đảm bảo $\nu$ không dưới ngưỡng để posterior proper) — đây là phép thử độ nhạy rẻ.
   - Thêm **Theorem 1 như diễn giải λ**: báo cáo có thể quy đổi λ sang κ (KL/bước) bằng (15) cho tham số vị trí, giúp diễn giải lưới λ ∈ {0,995; 0,998; 0,999}.
4. **Baseline nên thêm:** "MAPF/RBPF-forgetting" chính là collapsed-forgetting ở tầng (a) khi không có trạng thái ẩn. Với VN-B (SV + giá ẩn), **MAPF là baseline tự nhiên**: trạng thái $(h_t, g_t)$ lấy mẫu bằng PF, còn tham số nhiễu (ví dụ $\mu$ hoặc phương sai nhiễu đo) mang sufficient statistics có forgetting theo particle. Nên cân nhắc cho VN-B thay vì SMC² nếu chỉ cần học tham số nhiễu.
5. **Kinh nghiệm thực nghiệm:** bài chọn λ bằng tune trên mô phỏng (λ = 0,98 cho 4.000 bước). AU-A phải ghi λ-grid trong PREREG và chọn bằng online BMA, không tune trên OOS.
