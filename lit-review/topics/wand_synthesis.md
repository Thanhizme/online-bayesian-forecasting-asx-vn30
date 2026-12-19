# Tổng hợp: dòng nghiên cứu của Matt Wand và hướng online SMC cho trading/regime

> Cập nhật 2026-11-18. Dựa trên việc đọc đủ 5 PDF gốc và đọc phần chính của 15 tài liệu nền tảng đã tải.

**Note chi tiết** (`lit-review/notes/wand/`):
- `menictas-oates-wand-2025-online-smc.md` — paper chính, đọc full kèm Supplement
- `ormerod-wand-2010-explaining-va.md`
- `wand-2017-vmp-fragments.md`
- `menictas-dicredico-wand-2023-crossed-re.md`
- `murru-wand-2026-count-convex-vb.md` (đây là file `1.pdf`, preprint arXiv:2510.12356)
- `foundations-short-notes.md` — Luts et al. 2014, Fan et al. 2008, Doucet–Johansen, SMC samplers, Kantas et al., particle learning, Huang–Wand, O'Sullivan splines, Pólya-Gamma, BOCPD, BDA3, Särkkä

**Tài liệu cần tải tay:** `lit-review/manual_download/wand.md` (20 mục; 6 mục ưu tiên Cao).

---

## (a) Bức tranh tổng thể về dòng nghiên cứu

Dòng nghiên cứu của Wand xoay quanh một ý tưởng: **mọi hồi quy "linh hoạt" (phi tuyến, nhiều nhóm, nhiều mức) đều viết được thành mô hình hỗn hợp tuyến tính** $y = X\beta + Zu + \varepsilon$, rồi đặt cả mô hình vào khung Bayes và tìm cách suy luận nhanh. Có bốn lớp.

| Lớp | Ý chính | Tài liệu tiêu biểu |
|---|---|---|
| 1. Semiparametric regression = mixed model | Hàm trơn $f(x) = \beta_0 + \beta_1 x + \sum_k u_k z_k(x)$ với $u_k \sim N(0,\sigma_u^2)$. Hệ số spline là random effect, và $\sigma_u^2$ là tham số làm trơn được ước lượng tự động. Cách này bao trùm GAM, varying-coefficient, mô hình đa mức và geoadditive. | Ruppert, Wand & Carroll (2003); Wand & Ormerod (2008) (O'Sullivan splines); Zhao et al. (2006); Harezlak, Ruppert & Wand (2018) + R package `HRW` |
| 2. Suy luận Bayes bằng MCMC | Gibbs sampling nhờ conjugacy và biến phụ: Half-Cauchy viết thành hỗn hợp Inverse-Gamma (Wand et al. 2011), prior covariance của Huang & Wand (2013). | Gelman et al. (2014) BDA3; Fan, Leslie & Wand (2008) (SMC sampler cho GLMM, dùng tempering) |
| 3. Suy luận xấp xỉ nhanh: MFVB / VMP | Mean-field VB (Ormerod & Wand 2010) xấp xỉ posterior bằng tích các mật độ và cập nhật bằng coordinate ascent. VMP (Wand 2017) viết các cập nhật thành message trên factor graph, ghép lại từ các **fragment**. Phần "streamlining" khai thác ma trận thưa cho mô hình nhiều random effect (Menictas, Di Credico & Wand 2023: crossed random effects). Các likelihood khó được xử lý bằng tăng cường biến (augmentation): Jaakkola–Jordan, Albert–Chib, Pólya-Gamma (Murru & Wand 2026). | Ormerod & Wand (2010); Wand (2017, JASA có thảo luận); Menictas et al. (2023); Murru & Wand (arXiv 2510.12356) |
| 4. Online / real-time | Luts, Broderick & Wand (2014) làm **online MFVB**: chỉ cập nhật sufficient statistics nên rất nhanh, nhưng posterior bị quá hẹp, nhất là với logistic. **Menictas, Oates & Wand (2025)** làm **online SMC** theo kiểu resample–move: chính xác bằng batch MCMC, nhưng chậm hơn, và với response non-Gaussian phải lưu toàn bộ dữ liệu. Murru & Wand (2026) quay lại online VB cho count, purely online. | Luts et al. (2014); Menictas et al. (2025); Murru & Wand (2026) |

**Chủ đề xuyên suốt: đánh đổi tốc độ và độ chính xác.** Thứ tự từ nhanh nhất đến chính xác nhất là: MFVB/VMP, rồi SMC online, rồi batch MCMC. Thang đo độ chính xác Wand dùng là
$$\text{accuracy}(q) = 100\big(1 - \tfrac12\textstyle\int|q(\theta) - p(\theta\mid y)|\,d\theta\big)\%.$$
Theo các paper, MFVB đạt 90–99% cho mô hình Gaussian, vì tham số hệ số và tham số phương sai gần trực giao (orthogonal). Với logistic, count, hoặc khi bỏ tương quan giữa các khối hệ số, mức này giảm xuống 70–90%.

**Điểm mà cả dòng nghiên cứu này chưa đụng tới, và cũng là cơ hội cho Thanh:** mọi thuật toán online ở đây đều giả định **tham số tĩnh và dữ liệu i.i.d. có điều kiện**. Chúng không có forgetting, không có regime, không có trạng thái ẩn, và không có đánh giá dự báo. Thị trường tài chính vi phạm đúng các giả định này.

### Liên hệ với literature SMC/particle filter

- Paper 2025 là trường hợp riêng của **IBIS / resample–move** (Chopin 2002; Gilks & Berzuini 2001): posterior cho tham số tĩnh khi dữ liệu đến dần.
- Kantas et al. (2015) cảnh báo rằng ngay cả cách thêm bước MCMC vẫn tích luỹ sai số Monte Carlo theo thời gian. Lý do là dãy posterior của tham số tĩnh không có tính "quên" theo cấp số mũ.
- Với tham số thay đổi theo thời gian, literature dùng ba nhóm cách:
  - **Artificial dynamics** hoặc kernel shrinkage (Liu & West 2001).
  - **Particle learning** dựa trên sufficient statistics (Storvik 2002; Carvalho et al. 2010).
  - **SMC²** (Chopin et al. 2013).
- Với phát hiện điểm gãy (changepoint) online, có **BOCPD** (Adams & MacKay 2007).

---

## (b) Phương pháp online SMC của Menictas–Oates–Wand (2025), giải thích cho người mới học Bayes

Ví dụ dùng xuyên suốt: hồi quy tuyến tính $y_t = x_t^\top\beta + \varepsilon_t$, với $\varepsilon_t \sim N(0,\sigma^2)$.

**Bước 0. Tư duy Bayes.** Ta không tìm một giá trị $\beta$ "tốt nhất". Ta giữ một **phân phối niềm tin** (posterior) $p(\beta,\sigma^2\mid y_{1:n})$ về $\beta$, tức là cả những giá trị khả dĩ lẫn mức độ chắc chắn. Quy tắc Bayes cho biết: posterior $\propto$ prior $\times$ likelihood. Khi có thêm một ngày dữ liệu, ta có
$$\text{posterior mới} \propto \text{posterior cũ} \times p(y_{new}\mid\theta).$$
Dữ liệu hôm nay làm "đổi trọng số" niềm tin của hôm qua.

**Bước 1. Biểu diễn niềm tin bằng "đám mây điểm" (particles).** Posterior thường không có công thức đóng, nên ta dùng $M=1000$ bộ tham số giả định $\theta_1,\dots,\theta_M$, mỗi bộ có trọng số $p_m$. Trung bình posterior xấp xỉ bằng $\sum_m p_m\theta_m$. Khoảng tin cậy 95% lấy từ phân vị có trọng số. Có thể hình dung đây như một "quỹ" gồm 1000 chuyên gia, mỗi người tin vào một bộ tham số.

**Bước 2. Reweight khi có dữ liệu mới.** Mỗi chuyên gia được chấm điểm theo việc họ "dự đoán" $y_{new}$ tốt đến đâu, tức là likelihood $p(y_{new}\mid\theta_m)$. Công thức cập nhật là
$$\ell_m \mathrel{+}= \log p(y_{new}\mid\theta_m), \qquad p_m \propto e^{\ell_m}.$$
Người dự đoán sai thì mất trọng số. Phép cập nhật này đúng là quy tắc Bayes, viết trên các particle.

**Bước 3. Resample khi đám mây suy biến.** Sau nhiều bước, chỉ còn vài chuyên gia giữ gần hết trọng số. Ta đo mức suy biến bằng $\text{ESS} = 1/\sum p_m^2$, gọi là "số chuyên gia hiệu dụng". Khi ESS $< M/2$, ta tạo lại một đội $M$ người bằng cách nhân bản người giỏi và loại người kém (systematic resampling), rồi đặt lại trọng số đều $1/M$.

**Bước 4. Move (bước MCMC) để đa dạng hoá.** Sau resample có nhiều bản sao trùng nhau. Mỗi particle được "lắc" bằng một bước Gibbs: rút $\beta$ từ phân phối có điều kiện $N(\Omega^{-1}\omega,\Omega^{-1})$, sau đó rút $\sigma^2$ từ Inverse-Gamma. Hai phân phối này dùng toàn bộ dữ liệu đến hiện tại, nhưng chỉ qua ba sufficient statistics $X^\top X$, $X^\top y$, $y^\top y$. Bước Gibbs giữ nguyên phân phối đích, nên chỉ làm đám mây đa dạng hơn mà không làm sai posterior.

**Bước 5. Lặp lại mỗi ngày.** Với mô hình Gaussian, chỉ cần lưu ba sufficient statistics nên thuật toán *purely online*. Với logistic hoặc Poisson, bước move là random-walk Metropolis–Hastings, và phải tính likelihood trên toàn bộ lịch sử. Chọn bước nhảy để khoảng 23% đề xuất được chấp nhận.

**Bước 6. Khởi động (warm-up).** Chạy batch MCMC trên $n_{warm}$ quan sát đầu để có đám mây ban đầu tốt. Sau đó chạy online thêm một đoạn và so với batch MCMC. Nếu lệch thì tăng $n_{warm}$; ví dụ spline 40 chiều cần $n_{warm}\approx 500$.

**Mô hình semiparametric** chỉ thêm các cột spline $Z$ vào $X$, và thêm một tham số phương sai $\sigma_u^2$ cho mỗi hàm trơn. $\sigma_u^2$ cũng được rút bằng Gibbs, tức là mức độ trơn được học online.

**Lưu ý khi tái hiện.** Trong Algorithm 4 và 6, công thức log-weight dường như bỏ sót số hạng $-y_{new}^2/(2\sigma^2_m)$, mà số hạng này phụ thuộc vào particle. Nên cài đặt bằng log-density Gaussian đầy đủ $-\tfrac12\log\sigma_m^2 - (y_{new}-\eta_m)^2/(2\sigma_m^2)$, rồi kiểm chứng bằng mô phỏng (chi tiết ở note của paper, mục 9).

---

## (c) Ý tưởng đề tài trading/regime

Đơn vị dữ liệu: ngày. Thị trường: VN-Index/VN30 và ASX200, cùng các cổ phiếu vốn hoá lớn. Mọi backtest phải walk-forward, có phí và trượt giá, và ghi lại mọi lần thử.

### Ý tưởng 1 (khuyến nghị chính): Online SMC có forgetting cho semiparametric predictive regression

- **Câu hỏi nghiên cứu.** Thêm exponential forgetting vào online SMC của Menictas–Oates–Wand thông qua sufficient statistics chiết khấu, tức là một power posterior. Có cải thiện được dự báo mật độ của lợi suất và volatility ngày trên VN và ASX so với (i) phiên bản tham số tĩnh và (ii) rolling window không? Sự khác biệt có lớn hơn ở thị trường mới nổi (VN) so với thị trường phát triển (ASX) không?
- **Mô hình.** $y_{t+1} = \beta_0 + \sum_j f_j(x_{jt}) + \varepsilon_{t+1}$, với $f_j$ là O'Sullivan spline có các $\sigma^2_{uj}$ riêng. Sufficient statistics được chiết khấu với hệ số $\lambda$. Trọng số tăng dần đúng cho power posterior là $L_n(\theta)^{\lambda-1}p(y_{new}\mid\theta)$, và các full conditional của Gibbs giữ nguyên dạng khi thay $n$ bằng $n_{eff}$. $\lambda$ được chọn bằng online model averaging trên lưới $\{1, .999, .995, .99, .98\}$, theo kiểu Raftery et al. (2010). Có hai response:
  - (a) log realized range/variance, cho một mô hình "HAR phi tuyến";
  - (b) lợi suất chuẩn hoá $r_{t+1}/\hat\sigma_t$, trong đó $\hat\sigma_t$ lấy từ EWMA/GARCH trên dữ liệu quá khứ, với likelihood Student-t ở bản mở rộng.
- **Dữ liệu.** Giá đóng cửa, high/low và khối lượng hằng ngày của VN-Index, VN30, ASX200, và khoảng 10 cổ phiếu lớn mỗi thị trường. Giai đoạn khoảng 2008–2026. Giai đoạn warm-up chỉ dùng phần đầu chuỗi.
- **Baseline.** Rolling OLS (cửa sổ 250/500 ngày); recursive least squares có forgetting, hay Kalman TVP regression; online SMC tham số tĩnh (paper gốc); batch MCMC refit hằng tháng (gold standard); HAR-OLS; GARCH(1,1) cho volatility.
- **Metric.** Log predictive score, CRPS, PIT/coverage của khoảng 90%, out-of-sample $R^2$, QLIKE cho volatility. Độ khớp với batch MCMC tính bằng accuracy score kiểu Wand. Thời gian tính. Giá trị kinh tế: volatility-targeting hoặc timing sau phí, với các chỉ số Sharpe, max drawdown, turnover.
- **Rủi ro.** Tín hiệu dự báo lợi suất rất yếu, nên trọng tâm là density forecast và volatility. Chọn $\lambda$ dễ overfit, nên phải chọn online, không chọn ex-post. Power posterior không phải một posterior "thật"; điều này phải được trình bày rõ như một phép xấp xỉ có chủ đích.
- **Novelty: trung bình–khá.** Forgetting trong DLM và DMA đã có, nhưng ghép nó với online SMC có Gibbs move cho mixed-model splines, kèm phân tích trọng số đúng, là chưa thấy trong các tài liệu đã đọc. Ứng dụng so sánh VN với ASX cũng mới.

### Ý tưởng 2: Phát hiện regime từ chẩn đoán dự báo tuần tự của mô hình online

- **Câu hỏi nghiên cứu.** Các đại lượng có sẵn "miễn phí" trong online SMC có báo trước hoặc phát hiện kịp thời các giai đoạn khủng hoảng không, và có tốt hơn Markov-switching hay BOCPD không? Các đại lượng đó là:
  - log predictive density $\log\sum_m p_m p(y_{new}\mid\theta_m)$;
  - tần suất resample hay sự sụt ESS;
  - sự dịch chuyển posterior của $\sigma^2_u$, tức là độ cong của hàm phi tuyến.
- **Mô hình.** Mô hình semiparametric ở Ý tưởng 1. Phát hiện bằng CUSUM hoặc BOCPD trên chuỗi log-score. Thêm một biến thể BOCPD có "run-length" reset các sufficient statistics, tức là SMC khởi động lại khi có changepoint.
- **Dữ liệu.** Như trên. Sự kiện kiểm chứng: GFC 2008, COVID tháng 3/2020, đợt giảm sâu của VN-Index năm 2022. Ngoài ra dùng dữ liệu mô phỏng có changepoint biết trước.
- **Baseline.** Hamilton (1989) Markov-switching hai trạng thái trên lợi suất; HMM Gaussian; BOCPD gốc của Adams & MacKay với mô hình Gaussian đơn giản; ngưỡng volatility đơn giản (ví dụ vol 22 ngày vượt phân vị 90% quá khứ).
- **Metric.** Trên dữ liệu mô phỏng: độ trễ phát hiện, tỉ lệ báo động giả, precision/recall. Trên dữ liệu thật: giá trị kinh tế của luật "giảm tỷ trọng khi có báo động", sau phí.
- **Rủi ro.** Khó định nghĩa "regime thật". Dễ bị data snooping khi chọn ngưỡng, nên phải ghi log mọi cấu hình.
- **Novelty: trung bình.** Dùng chẩn đoán SMC làm detector đã có rải rác trong literature, nhưng gắn với mô hình semiparametric online và so sánh hai thị trường thì mới.

### Ý tưởng 3: Chỉ báo stress dạng count cho thị trường Việt Nam, so sánh online VB với online SMC

- **Câu hỏi nghiên cứu.** Số cổ phiếu chạm trần hoặc sàn mỗi ngày trên HOSE là một response dạng count, đặc thù cho thị trường có biên độ giá. Với ASX, đối ứng là số cổ phiếu ASX200 có $|r| > 3\sigma$. Có thể mô hình hoá biến này online bằng Negative Binomial semiparametric regression không, và cách nào tốt hơn về độ chính xác và tốc độ: online structured MFVB (Murru & Wand 2026) hay online SMC (mở rộng Algorithm 8 với Pólya-Gamma augmentation)? Chỉ báo này có dự báo được volatility hay drawdown của chỉ số không?
- **Mô hình.** $y_t \sim \text{NB}(\exp\{\beta_0 + f_1(r_{t-1}) + f_2(\text{vol}_{t-1}) + f_3(\text{day-of-season}) + \dots\}, \kappa)$, trong đó $\kappa$ có prior rời rạc.
- **Dữ liệu.** OHLC của từng cổ phiếu HOSE, cần xác minh nguồn (xem notes/vietnam), và giá trần/sàn tham chiếu.
- **Baseline.** Poisson GLM; NB GLM tuyến tính với rolling MLE; batch MCMC (gold standard).
- **Metric.** Accuracy so với MCMC; thời gian; log score; khả năng dự báo vol hoặc drawdown, đo bằng AUC cho sự kiện "ngày giảm > 3%".
- **Rủi ro.** Nguồn dữ liệu từng cổ phiếu VN và biên độ thay đổi theo thời gian. Trong paper, suy luận online cho $\kappa$ là điểm yếu.
- **Novelty: khá cao về ứng dụng.** Về phương pháp, đây là so sánh online VB với SMC cho NB, một việc chưa được làm.

### Ý tưởng 4 (phụ): Panel cổ phiếu lớn với random effects, online

- $r_{it} = \alpha_i + \beta_i\, r^{mkt}_t + f(\text{vol}_t) + \varepsilon_{it}$, trong đó $(\alpha_i,\beta_i)$ là random effects với covariance theo prior Huang–Wand. Thuật toán là Algorithm 6 kết hợp forgetting.
- Mục tiêu là ước lượng beta theo kiểu pooling (shrinkage) và theo thời gian cho VN30 và ASX20, rồi so với beta rolling từng cổ phiếu.
- Novelty thấp–trung bình, nhưng phù hợp làm chương phụ.

---

## (d) Lộ trình học 2–3 tuần, từ chưa biết Bayes đến tái hiện paper 2025

Giả định khoảng 4–5 giờ/ngày. Thanh đã vững ARIMA/GARCH, nên nhiều khái niệm likelihood đã quen.

### Tuần 1: Nền Bayes và MCMC

- **Ngày 1–2.** BDA3 Ch. 1–3: Bayes, mô hình một tham số, Normal với mean và variance chưa biết, conjugacy Normal–Inverse-Gamma, posterior predictive. Bài tập: tự suy posterior của $\mu,\sigma^2$.
- **Ngày 3.** BDA3 Ch. 14 (§14.1–14.2: hồi quy Bayes cổ điển) và Ch. 5 (hierarchical models, đọc lướt). Suy lại các full conditional của Algorithm 3 trong paper.
- **Ngày 4–5.** BDA3 §10.4 (importance sampling) và Ch. 11 (Gibbs, Metropolis–Hastings, hội tụ, effective draws); BDA3 Ch. 12 §12.1–12.2. Cài Gibbs cho hồi quy Bayes với prior Half-Cauchy qua biến phụ (Algorithm 3) và so với OLS.
- **Ngày 6–7.** Ormerod & Wand (2010), đọc §2.1–2.2.3 (KL, mean-field, ví dụ Normal và LMM) để hiểu tại sao VB "quá tự tin". Đọc lướt Luts et al. (2014) §2 (online MFVB). Mốc kiểm tra: tự giải thích được full conditional và sufficient statistics.

### Tuần 2: SMC, particle filter, state-space

- **Ngày 8–9.** Doucet & Johansen (2011) §2–3 (SIS, resampling, ESS) và §4.4 (resample–move). Särkkä (2013) Ch. 3: recursive linear regression và "drift model", tức là **Kalman = hồi quy đệ quy có tham số trôi**. Đây là cầu nối với forgetting.
- **Ngày 10.** Särkkä Ch. 4 (Kalman filter) và Ch. 7 (particle filter). Liên hệ GARCH với stochastic volatility.
- **Ngày 11.** Chopin (2002), IBIS (tải qua thư viện UTS). Nếu có sách Chopin & Papaspiliopoulos (2020), đọc Ch. 9 (resampling) và Ch. 17 (SMC samplers). Nếu không có sách, đọc notebook "SMC samplers" của package `particles` (phần IBIS).
- **Ngày 12.** Kantas et al. (2015) §6.2: vì sao học tham số online khó, và hiện tượng degeneracy.
- **Ngày 13–14.** Cài online SMC (IBIS/resample–move) cho hồi quy tuyến tính, tức Algorithm 4, kèm sửa log-weight. Kiểm chứng với batch Gibbs ở n = 100, 200, …, 1000. Mốc kiểm tra: đường posterior online khớp batch.

### Tuần 3: Semiparametric và tái hiện paper

- **Ngày 15–16.** Wand & Ormerod (2008) (O'Sullivan basis, có code R). Ruppert, Wand & Carroll (2003) Ch. 3–4 về penalized splines và mixed model (đọc lướt; Wand 2017 cho biết Ch. 2–9 là nền và Ch. 16 là phần Bayes). Cài basis và Algorithm 6 (additive model).
- **Ngày 17.** Tái hiện §5.1 (online logistic, $\beta_0=-7.5$, $\beta_1=9.36$, warm-up 100, đến n = 500) với Algorithm 7 (random-walk MH, khoảng 23% chấp nhận). So với batch MCMC bằng PyMC/Stan.
- **Ngày 18.** Tái hiện §5.2 ($f_{true}$ cho trong paper, $K=37$, $n_{warm}$ = 100 so với 500).
- **Ngày 19.** Tái hiện §5.3 với SydneyRealEstate (R package `HRW`, export CSV), hoặc làm pilot ngay trên dữ liệu ngày ASX200.
- **Ngày 20–21.** Pilot Ý tưởng 1: thêm forgetting và đánh giá log-score walk-forward trên 1 chỉ số. Viết log thí nghiệm.

**Tài liệu phụ trợ khi bí:** Blei et al. (2017), tổng quan VI; Huang & Wand (2013), prior covariance; Fan, Leslie & Wand (2008), SMC sampler cho GLMM, viết dễ hiểu.

---

## Giả định & ghi chú

1. Đánh số thuật toán theo bản Wiley của paper 2025. Bản arXiv lệch đi 1 số.
2. "Lỗi" log-weight trong Algorithm 4/6 là kết luận từ phân tích của tôi đối chiếu với Supplement S.2.3, chưa kiểm chứng bằng mô phỏng.
3. Thông tin vi cấu trúc thị trường VN chưa được kiểm tra trong lượt này, cần đối chiếu với `notes/vietnam`. Theo hiểu biết của tôi, biên độ là HOSE ±7%, HNX ±10%, UPCoM ±15%.
4. Đề xuất forgetting bằng power posterior là ý tưởng của tôi. Chưa tìm literature trùng khớp chính xác, nên cần tìm kỹ trước khi khẳng định novelty. Từ khoá gợi ý: "power posterior", "tempered likelihood", "SMC exponential forgetting", "discounted likelihood".
5. Không tìm thấy code công khai cho paper 2025.
6. Lộ trình học giả định Thanh có khoảng 4–5 giờ/ngày, và dùng Python (PyMC/NumPy) thay cho R khi có thể.
