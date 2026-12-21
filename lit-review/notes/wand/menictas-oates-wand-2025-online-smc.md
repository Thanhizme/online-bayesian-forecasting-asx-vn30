# Menictas, Oates & Wand (2025) — Online semiparametric regression via sequential Monte Carlo

## 1. Trích dẫn
- Menictas, M., Oates, C. J., & Wand, M. P. (2025). Online semiparametric regression via sequential Monte Carlo. *Australian & New Zealand Journal of Statistics*, 67(2), 224–249. DOI: https://doi.org/10.1111/anzs.12440 (đã kiểm tra qua Crossref).
- Preprint: arXiv:2310.12391 (v1 10/2023, v2 08/2024): https://arxiv.org/abs/2310.12391 — **bản arXiv có kèm Supplement S.1–S.2** (giải thích resample–move, ngưỡng $p^\top p$, chứng minh từng thuật toán). Đã tải: `lit-review/papers/wand/arxiv_2310.12391.pdf`.
- Tài trợ: ARC Discovery Project DP140100441.

## 2. Mức đọc
**Đọc full** bản Wiley (26 trang, gồm Algorithm 1–8, Section 5, reference list) + **đọc full Supplement S.1 và S.2.1–S.2.3** trong bản arXiv. Ghi chú: số thứ tự thuật toán trong bản arXiv lệch 1 so với bản Wiley (arXiv: Alg.1 = SystematicResample, Alg.2 = batch MCMC, Alg.3 = online linear…); note này dùng **đánh số bản Wiley**.

## 3. Câu hỏi nghiên cứu
Làm sao cập nhật **online** (mỗi khi có một quan sát mới) suy luận Bayes cho các mô hình semiparametric regression (GAM, linear/generalized mixed models, penalized splines) mà **chính xác hơn** online mean-field variational Bayes (MFVB) của Luts, Broderick & Wand (2014), đồng thời vẫn đủ nhanh? Đóng góp: cung cấp các lựa chọn đánh đổi tốc độ–độ chính xác.

## 4. Mô hình
### 4.1 Khung chung (mixed-model-based penalized splines)
Mọi mô hình đều có dạng "general design" $X\beta + Zu$:
$$
y \mid \beta, u, \sigma_\varepsilon^2 \sim N(X\beta + Zu,\ \sigma_\varepsilon^2 I),\qquad
u \mid \sigma^2_{u1},\dots,\sigma^2_{uR} \sim N\big(0,\ \mathrm{blockdiag}(\sigma^2_{u1} I_{K_1},\dots,\sigma^2_{uR} I_{K_R})\big)
$$
với $\beta \sim N(\mu_\beta, \Sigma_\beta)$, $\sigma_{ur} \sim \text{Half-Cauchy}(s_{ur})$, $\sigma_\varepsilon \sim \text{Half-Cauchy}(s_\varepsilon)$.
- Cột của $Z$ là spline basis (O'Sullivan, Wand & Ormerod 2008) của từng covariate → hàm phi tuyến $f_r(x) = \beta_{r} x + \sum_k u_{rk} z_{rk}(x)$; **phương sai $\sigma^2_{ur}$ đóng vai trò tham số làm trơn** (smoothing parameter) và được học tự động.
- Half-Cauchy được viết lại bằng biến phụ (auxiliary variable) để có full conditional chuẩn:
$$\sigma^2 \mid a \sim \text{Inverse-Gamma}(1/2,\ 1/a),\qquad a \sim \text{Inverse-Gamma}(1/2,\ 1/s^2).$$
- Generalized response: họ mũ một tham số $p(y\mid\beta) = \exp\{y^\top X\beta - 1^\top b(X\beta) + 1^\top c(y)\}h(y)$; logistic: $b(x)=\log(1+e^x)$; Poisson: $b(x)=e^x$.
- Mở rộng covariance không cấu trúc cho random intercept+slope: prior Inverse-Wishart kiểu Huang & Wand (2013).

### 4.2 Ý tưởng SMC (Section 2, Supplement S.1)
- Posterior $p(\theta\mid y_{1:n})$ được xấp xỉ bằng hàm khối xác suất (pmf) với $M$ "particles" (atoms) $\theta_1,\dots,\theta_M$ (cột của ma trận $d\times M$ $\Theta_{SMC}$) và vector xác suất $p$.
- Giả định then chốt (S.1): **tham số $\theta$ tĩnh** và các quan sát **độc lập có điều kiện** theo $\theta$: $p(y_{1:n}\mid\theta) = \prod_i p(y_i\mid\theta)$. Khi đó
$$ p_m^{new} \propto \frac{p(\theta_m \mid y_{curr}, y_{new})}{p(\theta_m\mid y_{curr})}\, p_m^{curr} \propto p(y_{new}\mid \theta_m)\, p_m^{curr}.$$
- Cài đặt ổn định số: lưu log-weight $\ell_m \leftarrow \ell_m + \log p(y_{new}\mid\theta_m)$; $p \leftarrow \exp\{\ell - \max \ell\} / 1^\top \exp\{\ell-\max\ell\}$.
- Chống suy biến (degeneracy): resample khi $p^\top p > \tau$, mặc định $\tau = 2/M$ ⇔ $\mathrm{ESS} = 1/p^\top p < M/2$ (S.1.1.3).
- Resampling: **systematic resampling** (Algorithm 1), không dùng multinomial (theo Chopin & Papaspiliopoulos 2020, §9.7).
- "Move": sau mỗi quan sát, **mỗi particle được dịch chuyển bằng một bước MCMC** có phân phối dừng là posterior hiện tại (Gibbs nếu full conditional chuẩn; random-walk Metropolis–Hastings nếu không). Đây là **resample–move** của Gilks & Berzuini (2001) — trong ngôn ngữ của Chopin (2002) gọi là IBIS.

## 5. Thuật toán (pseudo-code bằng lời)
### Algorithm 2 (khung chung)
1. Khởi tạo $n=0$, sufficient statistics = 0, $\Theta_{SMC}$ = $M$ draws (từ prior hoặc từ batch MCMC warm-up), $p = 1/M$.
2. Lặp mỗi khi có quan sát mới $(y_{new}, x_{new})$:
   a. $n \leftarrow n+1$; cập nhật sufficient statistics.
   b. Cập nhật log-weight bằng log-likelihood của $y_{new}$ tại từng particle; chuẩn hoá ra $p$.
   c. Nếu $p^\top p > \tau$: SystematicResample các cột của $\Theta_{SMC}$ theo $p$; đặt lại $p = 1/M$.
   d. **Move**: với mỗi particle, rút lần lượt từ full conditional của từng khối (khối hệ số $(\beta,u)$; khối phương sai và biến phụ).
   e. Báo cáo posterior: trung bình $\approx \sum_m p_m\theta_m$, khoảng tin cậy 95% từ hàm phân vị của pmf.

### Algorithm 3 (batch Gibbs cho hồi quy tuyến tính — "gold standard" và dùng cho warm-up)
Full conditionals (Supplement S.2.2):
$$\beta\mid\sigma^2,y \sim N(\Omega^{-1}\omega,\ \Omega^{-1}),\quad \Omega = \frac{X^\top X}{\sigma^2} + \Sigma_\beta^{-1},\quad \omega = \frac{X^\top y}{\sigma^2} + \Sigma_\beta^{-1}\mu_\beta,$$
$$a\mid\sigma^2 \sim \text{IG}\big(1,\ 1/\sigma^2 + 1/s^2\big),\qquad
\sigma^2\mid\beta,a,y \sim \text{IG}\Big(\tfrac{n+1}{2},\ \tfrac1a + \tfrac12\{y^\top y - 2\beta^\top X^\top y + \beta^\top X^\top X\beta\}\Big).$$
Rút $\beta$ bằng phân tích phổ $\Omega = U\,\mathrm{diag}(d)\,U^\top$: $\beta = U\{U^\top z/\sqrt d + U^\top\omega/d\}$, $z\sim N(0,I)$ (không cần nghịch đảo ma trận).

### Algorithm 4 (online SMC, Gaussian linear model — **purely online**)
- Chỉ cần lưu $y^\top y,\ X^\top y,\ X^\top X,\ n$. Mỗi bước: cập nhật 3 đại lượng này bằng $x_{new}$, $y_{new}$; tính $\eta_m = \beta_m^\top x_{new}$; cập nhật log-weight; resample nếu cần; với mỗi $m$: rút $\beta_m, a_m, \sigma^2_m$ từ 3 full conditional ở trên (dùng sufficient statistics hiện tại). Dữ liệu cũ có thể bỏ.
- Mặc định $M = 1000$, $\tau = 2/M$.

### Algorithm 5 (batch-based tuning & chẩn đoán hội tụ)
Đọc $n_{warm}+n_{valid}$ quan sát đầu; chạy batch MCMC trên $n_{warm}$ với $N_{kept}=M$ để khởi tạo particles; chạy online đến $n_{warm}+n_{valid}$; so đồ thị posterior mean/CI online vs batch; nếu chưa khớp → tăng $n_{warm}$.

### Algorithm 6 (online SMC, Gaussian linear mixed model / additive model — purely online)
Như Alg. 4 với $C = [X\ Z]$, sufficient stats $C^\top C, C^\top y, y^\top y$; ma trận chính xác $\Omega = C^\top C/\sigma^2_\varepsilon + \mathrm{blockdiag}(\Sigma_\beta^{-1}, I_{K_1}/\sigma^2_{u1},\dots)$; thêm Gibbs cho từng $(a_{ur}, \sigma^2_{ur})$: $\sigma^2_{ur} \sim \text{IG}\big((K_r+1)/2,\ 1/a_{ur} + \tfrac12\|u_r\|^2\big)$. Khởi tạo bắt buộc từ batch MCMC warm-up.

### Algorithm 7–8 (GLM / GLMM — **không còn purely online**)
- Log-weight: $\ell_m \leftarrow \ell_m + y_{new}\eta_m - b(\eta_m)$.
- Move cho $(\beta,u)$: random-walk MH, đề xuất $\beta_{RW} = \beta_m + \upsilon z/\sqrt n$; log tỉ số MH $\lambda$ cần $\eta = C\beta$ trên **toàn bộ dữ liệu đến hiện tại** → phải lưu toàn bộ dữ liệu, chi phí mỗi bước $O(MnP)$ → tổng **bậc hai theo $n$** (Figure 3: SMC ~2.75 s từ n=100→500, MFVB 0.01 s).
- Chọn $\upsilon$ sao cho ~23% particle được chấp nhận (Roberts & Rosenthal 2001), tinh chỉnh trong warm-up và thích nghi dần.

## 6. Giả định
1. Tham số tĩnh; dữ liệu i.i.d. có điều kiện theo $\theta$ (không có cấu trúc chuỗi thời gian, không trạng thái ẩn thay đổi theo thời gian).
2. Gaussian homoscedastic (Alg. 4, 6) hoặc họ mũ một tham số (Alg. 7, 8).
3. Spline basis, số knot ($K=17$ hoặc $37$) và phép chuẩn hoá biến về $[0,1]$ được cố định trước (trong ví dụ thực tế, phép chuẩn hoá được tính trên dữ liệu — xem mục 9).
4. Khởi tạo bằng batch MCMC warm-up đủ lớn ($n_{warm}$ phải tăng theo số chiều; ví dụ K=37 cần $n_{warm}\approx 500$).

## 7. Kết quả thực nghiệm
| Ví dụ | Thiết lập | Kết quả |
|---|---|---|
| 5.1 Online logistic | $x\sim U(0,1)$, $\beta_0=-7.5,\beta_1=9.36$; warm-up 100, đến n=500; gold standard: rstan batch tại mỗi n | SMC khớp tốt posterior batch MCMC; online MFVB (Luts et al. 2014, Jaakkola–Jordan bound) **quá hẹp**. SMC chậm hơn MFVB ~50–250 lần; thời gian SMC tăng bậc hai theo n. |
| 5.2 Binary nonparametric | $f_{true}$ phi tuyến, $K=37$ (~40 chiều) | $n_{warm}=100$ không đủ (trôi khỏi posterior đúng), $n_{warm}=500$ tốt; online SMC khớp batch MCMC ở n=1000–5000. |
| 5.3 SydneyRealEstate (HRW) | 37,676 nhà bán năm 2001; log giá; 12 biến tuyến tính + 14 biến phi tuyến (chọn trước bằng `gamselBayes` trên toàn bộ dữ liệu); warm-up 1000, online thêm 4000 | Online Alg. 6 "essentially matching" batch MCMC (Figure 6, Movie S3). |

## 8. Code / package đi kèm
- **Không tìm thấy code công khai** cho paper (đã tìm: arXiv "Code, Data and Media", GitHub, trang cá nhân http://matt-p-wand.net/ và trang R packages http://matt-p-wand.net/Rpacks.html). Supporting Information trên Wiley theo PDF gồm: Movie S1–S3 (.mov) + Document S1 (supplement); không liệt kê code. Trang Wiley chặn truy cập tự động (HTTP 403) nên chưa xác minh trực tiếp.
- Liên quan: R package `HRW` (CRAN, dữ liệu SydneyRealEstate + script), `gamselBayes` (CRAN), `rstan`. Python thay thế: `particles` (Chopin) có lớp `IBIS` (https://github.com/nchopin/particles) — đúng thuật toán resample–move cho tham số tĩnh.

## 9. Hạn chế (của paper và khi áp dụng cho thị trường)
1. **Tham số tĩnh → posterior co hẹp theo $1/n$**: sau vài năm dữ liệu ngày, posterior "đóng băng" và phản ứng rất chậm với thay đổi regime. Đây là điểm cần sửa số 1 cho trading.
2. **Có khả năng là lỗi trong công thức log-weight của Algorithm 4 và 6** (phát hiện khi đọc Supplement S.2.3): paper cập nhật $\ell_m \leftarrow \ell_m + (y_{new}\eta_m - \tfrac12\eta_m^2)/\sigma^2_m - \tfrac12\log\sigma^2_m$, tức là bỏ số hạng $-y_{new}^2/(2\sigma^2_m)$. Số hạng này **phụ thuộc vào particle** (vì $\sigma^2_m$ khác nhau giữa các particle), nên không được bỏ. Log-likelihood đúng: $\ell_m \leftarrow \ell_m - \tfrac12\log\sigma^2_m - (y_{new}-\eta_m)^2/(2\sigma^2_m)$. Bỏ số hạng này làm **đánh trọng số quá cao các particle có $\sigma^2$ nhỏ**. Bước Gibbs move (rút lại $\sigma^2$ từ full conditional đúng mỗi bước) có thể che bớt sai lệch, nên ảnh hưởng thực tế có thể nhỏ, nhưng cần **kiểm chứng bằng mô phỏng** (so với batch MCMC) khi tái hiện. Với Alg. 7–8 (GLM) số hạng bị bỏ là $c(y)$, không phụ thuộc particle → không sao.
3. Non-Gaussian: mất tính purely online, chi phí $O(n^2)$ tổng; random-walk MH kém trong chiều cao (~40 chiều đã cần warm-up lớn).
4. Không đánh giá dự báo (predictive performance) hay phát hiện thay đổi; chỉ so khớp với batch MCMC.
5. Ví dụ 5.3 chọn biến và chuẩn hoá trên **toàn bộ dữ liệu** trước khi chạy online — chấp nhận được cho minh hoạ, nhưng trong backtest là **look-ahead bias**.
6. Chi phí move mỗi bước $O(MP^3)$ (phân tích phổ cho từng particle). Nhận xét riêng: nếu $\Sigma_\beta = \sigma_\beta^2 I$ và mô hình không có random effect (Alg. 4), thì $\Omega_m = X^\top X/\sigma^2_m + I/\sigma^2_\beta$ có **cùng vector riêng** với $X^\top X$ cho mọi particle → chỉ cần 1 phân tích phổ mỗi bước, chi phí $O(P^3 + MP^2)$.
7. Notation có vài chỗ không nhất quán (vd. $s_{\sigma^2}$ vs $s_\varepsilon$; mẫu số $2(\sigma^2)^2$ trong S.2.3) — lỗi đánh máy.
8. Tài liệu tham khảo: Pitt & Shephard (1999) bị ghi nhầm tạp chí (đúng là JASA 94(446), không phải JCGS).

## 10. Áp dụng cho trading / regime với dữ liệu ngày VN & Úc
**Bối cảnh dữ liệu:** dữ liệu ngày, mỗi năm ~250 phiên; 15–20 năm ≈ 4,000–5,000 quan sát/chuỗi. Đây **không phải "streaming nhanh"** → chi phí SMC (kể cả $O(n^2)$ cho non-Gaussian) hoàn toàn chấp nhận được. Lợi ích thật của online SMC ở đây là: (i) **walk-forward tự nhiên, không look-ahead**; (ii) có posterior đầy đủ mỗi ngày (cho position sizing theo bất định); (iii) có **predictive likelihood mỗi ngày** để chẩn đoán regime.

### 10.1 Biến phụ thuộc (response) khả dĩ
| Response | Likelihood | Thuật toán gốc | Ghi chú |
|---|---|---|---|
| Lợi suất log ngày kế tiếp $r_{t+1}$ của VN-Index/VN30/ASX200 hoặc cổ phiếu lớn | Gaussian → nên đổi Student-t | Alg. 4/6 | Tín hiệu yếu (R² rất thấp) → đánh giá bằng density forecast, không chỉ Sharpe |
| Log realized variance / log range (Parkinson) ngày kế tiếp | Gaussian (hợp lý hơn cho log-vol) | Alg. 6 | "Semiparametric HAR": $f_1(\log RV_{t}) + f_2(\log RV_{t-4:t}) + f_3(\log RV_{t-21:t})$ |
| Dấu lợi suất $1\{r_{t+1}>0\}$ hoặc $1\{r_{t+1} < -k\sigma_t\}$ (ngày "crash") | Bernoulli-logit | Alg. 8 | Phân loại regime trực tiếp |
| Số cổ phiếu chạm trần/sàn trên HOSE mỗi ngày (VN), số cổ phiếu ASX200 có $|r|>3\sigma$ | Poisson / Negative Binomial | Alg. 8 / Murru & Wand (2026) | Chỉ báo "stress" thị trường, đặc thù VN |

### 10.2 Covariate gợi ý (tất cả tính chỉ từ dữ liệu quá khứ)
Lợi suất trễ, momentum 20/60/120 ngày, realized vol 5/22 ngày, khối lượng (log, chuẩn hoá theo trung bình trượt), drawdown hiện tại so với đỉnh 52 tuần; dummy ngày trong tuần / sau kỳ nghỉ dài (Tết ở VN). VN: giao dịch ròng khối ngoại, tỷ giá USD/VND (nếu có nguồn). Úc: chỉ số biến động S&P/ASX 200 VIX, AUD/USD, lợi suất S&P 500 đêm trước (lệch múi giờ: thị trường Mỹ đóng cửa trước phiên ASX — covariate hợp lệ, không look-ahead). **Hiệu ứng phi tuyến** (spline) là nơi mô hình semiparametric đáng giá: ví dụ tác động của momentum lên lợi suất có thể đổi dấu khi volatility cao.

### 10.3 Những phần cần sửa
1. **Forgetting / non-stationarity** (quan trọng nhất). Lựa chọn:
   - *Discounted sufficient statistics*: $X^\top X \leftarrow \lambda X^\top X + x x^\top$, $X^\top y \leftarrow \lambda X^\top y + x y$, $y^\top y \leftarrow \lambda y^\top y + y^2$, $n_{eff} \leftarrow \lambda n_{eff}+1$, $\lambda\in(0.98, 1)$. Target trở thành "power posterior" $\pi_n(\theta) \propto p(\theta)\prod_{i\le n} p(y_i\mid\theta)^{\lambda^{n-i}}$ — **vẫn giữ full conditional Gibbs dạng chuẩn** (thay $n$ bằng $n_{eff}$). Nhưng trọng số tăng dần phải sửa thành $\pi_{n+1}/\pi_n = L_n(\theta)^{\lambda-1}p(y_{new}\mid\theta)$, với $\log L_n$ tính được từ sufficient statistics đã chiết khấu. Đây là một **đóng góp phương pháp nhỏ nhưng sạch** (xem ý tưởng 1 trong file tổng hợp). Tương tự tinh thần forgetting của Raftery, Kárný & Ettler (2010).
   - *Cửa sổ trượt* (rolling window): cần trừ quan sát cũ khỏi sufficient statistics — đơn giản với Gaussian.
   - *Tham số thay đổi theo thời gian thực sự*: $\beta_t = \beta_{t-1} + \text{noise}$ → state-space; Gaussian thì Kalman filter (Rao–Blackwellized), còn hyperparameter dùng SMC/particle learning (Carvalho et al. 2010) hoặc SMC² (Chopin et al. 2013).
2. **Heavy tails**: lợi suất ngày có đuôi dày; VN còn bị **biên độ giá** (theo hiểu biết của tôi: HOSE ±7%, HNX ±10%, UPCoM ±15% — cần kiểm tra lại với file notes/vietnam) → phân phối bị cắt/kiểm duyệt (censoring) ở cổ phiếu riêng lẻ. Student-t qua scale mixture $y_i\mid w_i \sim N(\eta_i, \sigma^2/w_i)$, $w_i\sim\text{Gamma}(\nu/2,\nu/2)$ giữ được Gibbs có điều kiện, nhưng $w_i$ là biến ẩn theo từng quan sát → hoặc lưu toàn bộ dữ liệu (như Alg. 7), hoặc "đóng băng" $w_i$ sau khi rút lúc quan sát đến (xấp xỉ kiểu particle learning, chịu degeneracy — Kantas et al. 2015 §6.2.3). MFVB cho Student-t có trong Wand et al. (2011).
3. **Stochastic volatility / heteroscedasticity**: thay $\sigma^2_\varepsilon$ hằng bằng $\sigma^2_t = \exp(h_t)$, $h_t$ AR(1) → mô hình có trạng thái ẩn; cần particle filter bên trong (SMC², hoặc mixture approximation của Kim, Shephard & Chib 1998). Phương án nhẹ hơn: chuẩn hoá lợi suất bằng dự báo GARCH/EWMA quá khứ trước khi đưa vào mô hình (Thanh đã quen GARCH), hoặc mô hình hàm phương sai bằng spline (Menictas & Wand 2015).
4. **Tự tương quan**: giả định độc lập có điều kiện bị vi phạm nhẹ; xử lý bằng cách đưa lag vào covariate (predictive regression) — vẫn hợp lệ vì likelihood điều kiện tuần tự $p(y_t\mid y_{1:t-1},\theta)$ vẫn tích được.
5. **Chuẩn hoá biến & knots**: tính min/max, quantile để đặt knot **chỉ trên dữ liệu warm-up**; covariate tương lai có thể vượt khỏi miền → dùng biến đổi bị chặn (rank theo cửa sổ quá khứ, $\tanh$ của z-score) để spline không phải ngoại suy.
6. **Chẩn đoán regime miễn phí**: log predictive density $\log \hat p(y_{new}\mid y_{curr}) = \log\sum_m p_m\,p(y_{new}\mid\theta_m)$ có sẵn mỗi bước (tính trước khi cập nhật trọng số). Chuỗi này cho: (i) log-score/PIT để đánh giá calibration; (ii) CUSUM/BOCPD trên log-score để báo thay đổi regime; (iii) tần suất resample tăng đột ngột = mô hình đang "ngạc nhiên". Tổng các log predictive = log marginal likelihood online → Bayes factor/model averaging online giữa các đặc tả (tuyến tính vs spline, Gaussian vs t).
7. **Chi phí giao dịch & trượt giá** không thuộc paper nhưng bắt buộc trong backtest (quy tắc dự án): tín hiệu từ posterior (vd. $P(r_{t+1}>c \mid \text{data})$ với ngưỡng $c$ > chi phí khứ hồi) giúp tránh giao dịch quá nhiều.

## 11. Kiến thức tiên quyết (theo nền của Thanh: vững ARIMA/GARCH, chưa học Bayes/MCMC/Kalman)
1. Bayes cơ bản: prior/likelihood/posterior, conjugacy Normal–Inverse-Gamma, posterior predictive (BDA3 Ch. 1–3, 14).
2. Monte Carlo: importance sampling, ESS (BDA3 §10.4); Gibbs & Metropolis–Hastings, burn-in, acceptance rate (BDA3 Ch. 11–12).
3. SMC: sequential importance sampling, resampling (systematic), degeneracy, resample–move/IBIS (Doucet & Johansen 2011 §§2–4; Chopin 2002; Chopin & Papaspiliopoulos 2020 Ch. 8–9, 17).
4. Penalized splines như mixed model; O'Sullivan basis (Wand & Ormerod 2008; Ruppert, Wand & Carroll 2003).
5. Phân phối: Inverse-Gamma, Half-Cauchy (biểu diễn biến phụ), Inverse-Wishart.
6. Đại số tuyến tính số: phân tích phổ/Cholesky để rút mẫu Gaussian đa biến.
7. (Cho mở rộng) state-space & Kalman filter: Särkkä (2013) Ch. 3–4, 7.
