# Tổng hợp: Bayes online / SMC / Changepoint cho phát hiện regime trên dữ liệu ngày (VN & Úc)

Phạm vi: phần lý thuyết và phương pháp cho hướng đề tài "mô hình Bayes cập nhật online để phát hiện regime / ước lượng tham số thay đổi theo thời gian", dữ liệu **ngày**, VN-Index/VN30 và ASX200/cổ phiếu lớn. Nhóm paper của Wand (Menictas, Oates & Wand 2025...) được tổng hợp riêng ở `wand_synthesis.md` — ở đây chỉ nêu điểm nối.

- Notes chi tiết (mỗi tài liệu một file): `lit-review/notes/online_bayes/`
- PDF đã tải (23 file): `lit-review/papers/online_bayes/`
- Tài liệu cần tải thủ công (22 mục, 9 ưu tiên Cao): `lit-review/manual_download/online_bayes.md`

### Danh sách tài liệu đã đọc và mức đọc

| Khóa note | Tài liệu | Mức đọc |
|---|---|---|
| `adams_mackay_2007` | Adams & MacKay (2007), BOCPD, arXiv:0710.3742 | Đọc full |
| `doucet_johansen_2011` | Doucet & Johansen (2011), tutorial PF | Đọc full Mục 1–4; lướt 5 |
| `carvalho_etal_2010_particle_learning` | Carvalho, Johannes, Lopes & Polson (2010), Stat. Sci. | Đọc full Mục 1–6 |
| `chopin_jacob_papaspiliopoulos_2013_smc2` | Chopin, Jacob & Papaspiliopoulos (2013), JRSS-B | Đọc Mục 1, 3, 4.1 |
| `kantas_etal_2015_parameter_estimation` | Kantas et al. (2015), Stat. Sci. | Đọc phần review, thí nghiệm, kết luận |
| `raftery_karny_ettler_2010_dma` | Raftery, Kárný & Ettler (2010), Technometrics | Đọc full Mục 3 + Discussion |
| `koop_korobilis_2012_dma` | Koop & Korobilis (2012), IER (bản WP) | Đọc phương pháp + kết luận |
| `dangl_halling_2012_tvp` | Dangl & Halling (2012), JFE (bản WP) | Đọc Mục 2 + kết luận |
| `kim_shephard_chib_1998_sv` | Kim, Shephard & Chib (1998), REStud (bản WP 1996) | Đọc Mục 1–3, 5 |
| `bao_chiarella_kang_2012_mssv_pf` | Bao, Chiarella & Kang (2012), UTS QFRC RP 299 | Đọc full |
| `johannes_korteweg_polson_2014` | Johannes, Korteweg & Polson (2014), JF (bản WP) | Đọc phương pháp + kết quả chính |
| `johannes_polson_stroud_volatility_timing` | Johannes, Polson & Stroud (WP 2002) | Đọc abstract + intro |
| `knoblauch_damoulas_2018_bocpdms` | Knoblauch & Damoulas (2018), ICML | Đọc phần chính |
| `robust_bocpd_knoblauch2018_altamirano2023` | Knoblauch, Jewson & Damoulas (2018), NeurIPS; Altamirano, Briol & Knoblauch (2023), ICML | Phần chính / abstract + thí nghiệm |
| `finance_apps_tsaknaki2025_wood2022` | Tsaknaki, Lillo & Mazzarisi (arXiv 2407.16376); Wood, Roberts & Zohren (2022), JFDS | Abstract, phương pháp, kết quả |
| `online_vb_bone_svb_nemeth` | Duran-Martin et al. (2025), TMLR; Broderick et al. (2013), NIPS; Nemeth et al. (2014), IEEE TSP | Phần chính / abstract + ý tưởng / abstract + kết luận |
| `pitt_shephard_1999_apf` | Pitt & Shephard (chương sách 1999; JASA 1999 chưa truy cập) | Lướt |
| `nystrup_madsen_lindstrom_2018` | Nystrup, Madsen & Lindström (2018), QF | Chỉ đọc abstract |

Tài liệu tham khảo cho lộ trình học (đã tải, chỉ đọc mục lục / các mục liên quan): Särkkä & Svensson (2023), *Bayesian Filtering and Smoothing* (2nd ed., bản online của tác giả); Naesseth, Lindsten & Schön, *Elements of Sequential Monte Carlo* (arXiv:1903.04797).

---

## (a) Bản đồ phương pháp (taxonomy)

Hai câu hỏi định hình mọi phương pháp: **(1) thị trường thay đổi theo kiểu nào** (trôi dần / nhảy đột ngột / quay lại các regime cũ) và **(2) suy luận có chính xác (closed form) hay phải xấp xỉ** (Monte Carlo / biến phân). Khung BONE (Duran-Martin et al. 2025) cho một ngôn ngữ chung: mô hình đo (M.1), **biến phụ mô tả tính không dừng** (M.2: run length, chỉ số regime, hằng...), **prior có điều kiện** (M.3: reset, trôi OU, Kalman...), và thuật toán xấp xỉ (A.1, A.2).

```
Bayes online cho dữ liệu không dừng
├── A. Thay đổi TRÔI DẦN (tham số thay đổi theo thời gian)
│   ├── A1. DLM / Kalman, TVP regression với discount/forgetting (West–Harrison; Dangl–Halling 2012) — chính xác
│   ├── A2. Dynamic Model Averaging / Selection (Raftery et al. 2010; Koop–Korobilis 2012) — gần chính xác, forgetting
│   └── A3. Stochastic volatility (KSC 1998) — phi tuyến → particle filter (bootstrap / APF)
├── B. Thay đổi ĐỘT NGỘT, regime KHÔNG lặp lại (changepoint, product partition)
│   ├── B1. BOCPD (Adams–MacKay 2007; Fearnhead–Liu 2007) — chính xác theo run length
│   ├── B2. BOCPD + model selection (Knoblauch–Damoulas 2018); AR/score-driven trong regime (Tsaknaki et al.)
│   ├── B3. Robust BOCPD: β-divergence (Knoblauch et al. 2018), diffusion score matching (Altamirano et al. 2023)
│   └── B4. Học hazard/hyperparameter online (Wilson et al. 2010; Caron et al. 2012; Turner et al. 2009)
├── C. Regime LẶP LẠI (Markov switching / HMM)
│   ├── C1. HMM rời rạc với tham số biết: Hamilton filter — chính xác
│   ├── C2. HMM tham số thay đổi, ước lượng thích nghi (Nystrup et al. 2018) — không Bayes đầy đủ
│   └── C3. Markov-switching SV / switching state-space: APF + Liu–West/Dirichlet (Carvalho–Lopes 2007; Bao et al. 2012), RBPF/mixture Kalman filter, PL
├── D. Học THAM SỐ TĨNH khi trạng thái phải lọc bằng particle (Kantas et al. 2015)
│   ├── D1. Artificial dynamics / kernel shrinkage (Liu–West 2001) — rẻ, thiên lệch khó định lượng
│   ├── D2. Sufficient statistics: Storvik 2002, Particle Learning (Carvalho et al. 2010) — cần conjugate, MC error tích lũy
│   ├── D3. SMC² / IBIS + PMCMC rejuvenation (Chopin et al. 2013) — chính xác, "sequential nhưng không online"
│   └── D4. Batch PMCMC (Andrieu et al. 2010) tái ước lượng định kỳ trên cửa sổ train
└── E. Xấp xỉ biến phân / generalised Bayes online
    ├── E1. Streaming VB (Broderick et al. 2013) — giả định dừng, không quên
    ├── E2. BONE (Duran-Martin et al. 2025) — run length + prior reset/OU, mô hình đo bất kỳ (kể cả neural net)
    └── E3. Online semiparametric regression via SMC (Menictas, Oates & Wand 2025 — xem `wand_synthesis.md`)
```

### Bảng so sánh

Ký hiệu: T = số quan sát (~2.500–6.000), N = số particle, K = số mô hình, R = số run length giữ lại sau pruning.

| Phương pháp | Giả định chính | Chi phí | Online thật? | Tham số tĩnh | Độ khó cài (với Thanh) | Hợp dữ liệu ngày? |
|---|---|---|---|---|---|---|
| DLM/Kalman + discount (A1) | Tuyến tính-Gauss có điều kiện; δ chọn trước hoặc lấy trung bình trên lưới | O(p³)/bước | Có, chính xác | V học conjugate; δ qua BMA trên lưới | Thấp | Rất hợp: beta động, TVP regression |
| DMA/DMS (A2) | Như A1 cho từng mô hình; forgetting λ, α | O(K·p³)/bước | Có (xấp xỉ forgetting) | Forgetting thay cho W, Q | Thấp–TB | Hợp; K = 2^10 vẫn nhanh |
| SV + bootstrap/APF (A3) | Log-vol AR(1), Gauss (hoặc t) | O(N)/bước | Có (khi biết θ) | Không (cần D) | TB | Hợp; N = 1.000–5.000 |
| BOCPD (B1) | i.i.d. trong đoạn, conjugate, hazard H cố định, regime không lặp lại | O(t) → O(R) với pruning | Có, chính xác | Hyperparameter cố định / type-II ML | **Thấp** | **Rất hợp** — baseline đầu tiên |
| BOCPDMS (B2) | Như B1, nhiều mô hình conjugate (AR/VAR) | O(K·R)/bước | Có | Hyperparameter gradient online | TB | Hợp (đa biến: VN30, sector ASX) |
| Robust BOCPD β/DSM (B3) | Generalised Bayes; β hoặc ma trận m điều chỉnh robust | β: SVI đắt hơn; DSM ≈ BOCPD | Có | β chọn online theo predictive loss | TB–Cao (β); TB (DSM, có code) | Rất hợp (returns đuôi dày, ngày sốc) |
| Hamilton filter / HMM thích nghi (C1–C2) | K trạng thái lặp lại; tham số biết hoặc ước lượng thích nghi | O(K²)/bước | Có | ML thích nghi / re-fit | Thấp | Hợp; baseline mạnh (Nystrup) |
| MSSV + APF + Liu–West/Dirichlet (C3) | SV với mức log-vol theo regime Markov | O(N)/bước | Có | Liu–West (lệch) + Dirichlet | Cao | Hợp nhưng cần kiểm định độ tin cậy |
| Liu–West (D1) | Kernel Gauss cho θ | O(N)/bước | Có | Có, thiên lệch | TB | Dùng được, phải so với SMC² |
| Storvik / PL (D2) | Conjugate sufficient statistics; predictive giải tích | O(N)/bước | Có | Có, MC error tăng theo t | TB | Dùng được với CDLM; kiểm tra nhiều seed |
| SMC² (D3) | Chỉ cần mô phỏng f, tính g | ~O(N_θ t²) tổng | Không (chi phí tăng) | Có, chính xác | Cao (nhưng có trong `particles`) | Hợp: vài giờ CPU cho SV 1 nhân tố |
| PMCMC tái ước lượng định kỳ (D4) | Như D3 | O(iter·N·T) mỗi lần fit | Batch theo cửa sổ | Có, chính xác | TB–Cao | Hợp với walk-forward (re-fit tháng/quý) |
| Streaming VB (E1) | Dữ liệu dừng, exponential family | Rẻ | Có | Có (xấp xỉ) | TB | Không phù hợp regime nếu không thêm quên |
| BONE RL-OUPR (E2) | 1 giả thuyết run length + OU + reset | Rẻ | Có | Prior reset / OU | TB (có thư viện Jax) | Hợp, đặc biệt cho mô hình đo phi tuyến |

---

## (b) Các vấn đề thực tế

### 1. Degeneracy: hiểu đúng vấn đề nào cần sửa
- **Weight degeneracy** (SIS không resample): trong ví dụ SV của Doucet & Johansen, N = 1.000, đến bước 50 chỉ còn 1 particle có trọng số. Giải pháp: resample khi **ESS = 1/Σw² < N/2**, dùng **systematic resampling**.
- **Path degeneracy** (hệ quả của resampling): `p(x_{1:k} | y_{1:n})` với k ≪ n chỉ còn vài tổ tiên → smoothing kém, và **mọi phương pháp học θ dựa trên toàn bộ quỹ đạo (Storvik, PL) đều chịu ảnh hưởng**. Kantas et al. (2015): posterior của tham số AR từ filter sufficient-statistics lệch nhất quán, phương sai giữa các lần chạy tăng theo T (đến 50.000).
- Filtering biên `p(x_t | y_{1:t})` thì ổn định (sai số bị chặn đều theo t dưới điều kiện mixing), và phương sai tương đối của `p̂(y_{1:t})` tăng tuyến tính theo t. **Hệ quả thiết kế:** lọc trạng thái online bằng PF là an toàn; học tham số tĩnh online thì phải kiểm chứng.
- Khuyến nghị cho dự án: (i) dùng mô hình lọc chính xác (BOCPD, DLM, HMM) làm xương sống; (ii) nếu dùng PF cho SV/MSSV, ước lượng θ **batch trên cửa sổ train** (PMMH/SMC²) và cập nhật định kỳ trong walk-forward, hoặc dùng PL/Liu–West nhưng **báo cáo độ lệch so với SMC²** và dải giữa 20+ seed.

### 2. Chọn số particle
- Filtering SV 1 chiều với tham số biết: N = 1.000–2.500 (KSC 1998 báo thiên lệch khi M < 1.000 với filter của họ). Mô hình nhiều chiều hoặc quan sát đuôi dày (ngày sốc): tăng N hoặc dùng APF/optimal proposal.
- Kiểm tra thực nghiệm: chạy R lần độc lập, xem phương sai của `log p̂(y_{1:T})` — quy tắc kinh nghiệm phổ biến trong tài liệu PMMH là giữ độ lệch chuẩn của log-likelihood ước lượng quanh ~1 (cần xác minh nguồn trước khi trích dẫn trong báo cáo); SMC² tự động gấp đôi N_x khi tỷ lệ chấp nhận PMMH thấp.
- PL: không có lý thuyết đảm bảo đều theo t; Carvalho et al. dùng N = 1.000–100.000 cho T ≤ 1.000.

### 3. Chọn prior
- Prior **có thông tin yếu nhưng hợp lý về tài chính** quan trọng hơn prior "phẳng": ví dụ φ (độ bền log-vol) ~ Beta tập trung gần 0,9–0,99; xác suất ở lại regime p_ii ~ Beta với kỳ vọng thời lượng regime vài tháng; precision returns ~ Gamma theo thang return ngày (σ ngày ~ 1–2%). Trong BOCPD gốc, Adams–MacKay dùng Gamma(1, 1e-4) cho precision của Dow Jones.
- **Chỉ dùng dữ liệu cửa sổ train** (hoặc thị trường khác / giai đoạn trước) để hiệu chỉnh prior — tránh look-ahead.
- Báo cáo **độ nhạy prior** (prior sensitivity) như một phần kết quả (Dangl–Halling đặt 50% prior cho mô hình "không dự báo được" làm kiểm tra robust).

### 4. Hazard rate và hyperparameter BOCPD
- Hazard hằng H = 1/λ ↔ khoảng cách giữa changepoint hình học với trung bình λ. Adams–MacKay dùng λ = 250 ngày giao dịch (~1 năm) cho Dow Jones.
- Lựa chọn: (i) lưới λ và trung bình Bayes theo evidence trên train (giống lưới δ của Dangl–Halling); (ii) học online — Wilson, Nassar & Gold (2010) (run length + số changepoint), gradient type-II ML online (Turner et al. 2009; Caron et al. 2012; dùng trong Knoblauch & Damoulas 2018).
- **Đánh đổi kinh tế:** hazard cao → phát hiện nhanh nhưng nhiều changepoint giả → turnover, phí. Nên chọn theo **predictive log score trên validation** chứ không theo Sharpe (tránh overfit).
- Outlier: returns đuôi dày làm BOCPD Gauss báo CP giả (well-log: FDR > 90%). Giải pháp: likelihood Student-t trong đoạn (mô hình hóa), hoặc robust β/DSM (generalised Bayes).

### 5. Đánh giá: predictive log score, CRPS và metric kinh tế
- **Predictive log score (LPS):** `Σ_t log p(y_t | y_{1:t-1})` — sản phẩm phụ miễn phí của mọi filter (Kalman, BOCPD, PF, PL, SMC²). Tổng LPS chính là log marginal likelihood → Bayes factor tuần tự (Carvalho et al. 2010 "model monitoring"; Chopin et al. 2013 so sánh mô hình SV trên S&P 500). Là **strictly proper scoring rule** (Gneiting & Raftery 2007).
- **CRPS:** đánh giá cả phân phối, ít nhạy với đuôi hơn log score; với PF tính bằng mẫu: `CRPS ≈ E|X − y| − ½E|X − X'|`. Phiên bản có trọng số đuôi: Gneiting & Ranjan (2011) — hữu ích cho dự báo rủi ro.
- **PIT / calibration:** `u_t = F(y_t | y_{1:t-1})` phải ~ Uniform(0,1) và độc lập (KSC 1998 dùng cho diagnostics SV).
- **So sánh dự báo:** kiểm định Diebold–Mariano trên chênh lệch loss (Tsaknaki et al.).
- **Metric kinh tế (bắt buộc sau phí):** Sharpe, max drawdown, turnover, **certainty-equivalent return** (Johannes et al.; Dangl–Halling dùng utility gain), kiểm định ý nghĩa bằng mô phỏng dưới mô hình null (JKP 2014). Nystrup et al. (2018): phí + trễ thực thi 1 ngày + phạt giao dịch.
- **Walk-forward:** posterior tại t chỉ dùng y_{1:t}; hyperparameter (λ hazard, δ discount, β robust, prior) chọn trên cửa sổ train, cố định cho cửa sổ test kế tiếp; ghi log mọi cấu hình đã thử.

### 6. Đặc thù dữ liệu VN/Úc cần lưu ý cho mô hình
- **VN:** biên độ giá HOSE ±7% (đã thay đổi theo thời kỳ; return bị kiểm duyệt ở trần/sàn) → likelihood Gauss/t sai ở đuôi; nhiều ngày return = 0 với cổ phiếu kém thanh khoản (cần offset c như KSC: `log(y² + c)`); chu kỳ thanh toán T+2 (trước đây T+3) giới hạn tần suất giao dịch; giá phải điều chỉnh cổ tức/chia tách. Phí môi giới + thuế bán phải đưa vào backtest (mức cụ thể cần xác minh theo công ty và thời kỳ — xem phần Giả định).
- **Úc:** ASX200 thanh khoản cao; phí thấp hơn; có thể dùng SPI 200 futures cho thực thi (cần xác minh dữ liệu).
- Số lần khủng hoảng thực sự trong 10–25 năm là ít (VN: 2008, 2011–12, 2018, 2020, 2022; Úc: 2008, 2020) → **sức mạnh thống kê thấp** cho mọi kết luận về "regime" — cần báo cáo khoảng tin cậy và tránh tuyên bố mạnh.

---

## (c) Ý tưởng đề tài trading cụ thể

### Ý tưởng 1 — Robust BOCPD làm "lớp phủ rủi ro" (risk overlay) cho chỉ số VN-Index/VN30 và ASX200 ⭐ (khuyến nghị chính)
- **Câu hỏi nghiên cứu:** Phát hiện changepoint Bayes online (chuẩn vs robust) có cải thiện dự báo phân phối return ngày và hiệu quả điều chỉnh exposure sau phí so với volatility targeting truyền thống (EWMA/GARCH) trên một thị trường cận biên (VN) và một thị trường phát triển (Úc) không?
- **Mô hình:** BOCPD với mô hình trong đoạn: (a) Normal mean 0 + precision Gamma (Adams–MacKay); (b) Student-t (qua scale mixture); (c) DSM-BOCPD robust (Altamirano et al. 2023, có code); tùy chọn (d) AR(1)/score-driven trong đoạn (Tsaknaki et al.). Hazard chọn bằng log score trên train.
- **Tín hiệu:** exposure_t = min(1, σ_target / σ̂_{t+1|t}) × g(P(r_t ≤ k | y_{1:t})), trong đó σ̂ là độ lệch chuẩn dự báo hỗn hợp theo run length và g giảm exposure khi xác suất "vừa có changepoint" cao; thêm vùng không giao dịch (no-trade band) để giảm turnover.
- **Baseline:** buy-and-hold; volatility targeting EWMA (κ = 0.94) và GARCH(1,1) (nền tảng của Thanh); HMM 2 trạng thái ước lượng thích nghi (kiểu Nystrup 2018).
- **Metric:** log score, CRPS, PIT; Sharpe, MDD, turnover, CE sau phí và trễ 1 ngày; số CP và độ trễ phát hiện quanh sự kiện đã biết (3/2020, VN 2022).
- **Rủi ro:** lợi ích có thể chỉ đến từ volatility targeting (BOCPD không thêm gì) — đây vẫn là kết quả nghiên cứu hợp lệ nếu báo cáo trung thực; ít sự kiện khủng hoảng → ý nghĩa thống kê yếu; biên độ giá VN.
- **Novelty:** robust BOCPD (β/DSM) chưa thấy được đánh giá kinh tế (sau phí) trên chỉ số VN/ASX trong các tài liệu đã đọc; so sánh hai thị trường khác mức phát triển; liên kết "ít CP giả → ít turnover → ít phí" là đóng góp rõ ràng.

### Ý tưởng 2 — "Học tham số online rẻ có đáng tin không?" MSSV trên VN/Úc: Liu–West/PL vs SMC²
- **Câu hỏi:** Trên dữ liệu thực VN-Index/ASX200, các filter học tham số online rẻ (Liu–West + Dirichlet như Bao et al. 2012; PL qua mixture KSC) lệch bao nhiêu so với SMC² (chuẩn vàng), và độ lệch đó có làm thay đổi xác suất regime/tín hiệu giao dịch không?
- **Mô hình:** SV và MSSV 2 regime (mức log-vol theo regime, ràng buộc γ_2 > 0 để định danh); APF.
- **Tín hiệu:** P(s_t = high-vol | y_{1:t}) → exposure (như Ý tưởng 1).
- **Baseline:** SMC² (`particles`), GARCH và MS-GARCH ước lượng rolling.
- **Metric:** khoảng cách posterior (vd. Wasserstein/KS giữa quantile theo thời gian) qua 20+ seed, log score, metric kinh tế.
- **Rủi ro:** chi phí tính toán SMC² (giờ CPU); cài đặt MSSV khó cho người mới Bayes.
- **Novelty:** kiểm chứng thực nghiệm cảnh báo của Kantas et al. (2015) và Chopin et al. (2013) trên dữ liệu tài chính thực, kèm hệ quả kinh tế — phù hợp hồ sơ PhD vì mang tính phương pháp.

### Ý tưởng 3 — Beta động và truyền dẫn quốc tế bằng DLM-discount + DMA
- **Câu hỏi:** Mức độ phụ thuộc của VN-Index/VN30 (và ASX200) vào return đêm trước của S&P 500, tỷ giá USD, giá hàng hóa thay đổi theo thời gian thế nào, và DMA có cho dự báo ngày tốt hơn mô hình cố định không? (Thị trường châu Á mở cửa sau khi Mỹ đóng cửa → không có look-ahead nếu canh thời điểm đúng.)
- **Mô hình:** DLM với discount δ (lưới + BMA như Dangl–Halling), DMA/DMS với forgetting λ, α (Raftery; Koop–Korobilis), phương sai EWMA hoặc variance discount.
- **Tín hiệu:** dự báo return ngày → exposure mean-variance có giới hạn; hoặc beta-hedging cổ phiếu VN30 bằng VN30 futures / cổ phiếu ASX bằng chỉ số với beta động.
- **Baseline:** rolling OLS 60/250 ngày, historical mean, hồi quy hệ số hằng.
- **Metric:** log score, MSFE, Diebold–Mariano; utility gain/CE sau phí; với hedging: phương sai sai số hedge.
- **Rủi ro:** dự báo return ngày rất yếu (JPS: market timing thường thua vì estimation risk) — nên ưu tiên kết quả về **xác suất mô hình theo thời gian** (diễn giải) và hedging.
- **Novelty:** DMA tần suất ngày cho thị trường VN với predictor quốc tế; diễn giải "khi nào thị trường VN đi theo Mỹ".

### Ý tưởng 4 — Time-series momentum có "cổng" changepoint (phiên bản Bayes, diễn giải được của Wood et al. 2022)
- **Câu hỏi:** Giảm/đảo vị thế momentum khi BOCPD báo changepoint có giảm thua lỗ tại điểm đảo chiều trend trên VN30/ASX200 (và các chỉ số ngành) sau phí không?
- **Mô hình:** BOCPD trên return (mean đổi) hoặc trên tín hiệu trend; quy tắc đơn giản ít tham số (không deep learning).
- **Baseline:** TSMOM 12 tháng, TSMOM + volatility scaling, MACD; DMN chỉ là tham chiếu từ tài liệu (không cài).
- **Metric:** Sharpe, MDD, hiệu suất trong 20 ngày sau điểm đảo chiều, turnover.
- **Rủi ro:** momentum ở VN có thể yếu/khác thường; ít tài sản → ít kiểm định; overfitting quy tắc cổng.
- **Novelty:** thay GP-CPD + LSTM bằng BOCPD xác suất + quy tắc minh bạch; thị trường mới nổi.

### Ý tưởng 5 (mở rộng, rủi ro cao) — Hồi quy bán tham số online có reset theo changepoint
- **Câu hỏi:** Quan hệ phi tuyến (vd. return–volume, đường cong "leverage effect" giữa return hôm qua và volatility hôm nay) có thay đổi theo regime không, và có thể học online được không?
- **Mô hình:** online semiparametric regression via SMC (Menictas, Oates & Wand 2025 — xem `wand_synthesis.md`) đặt trong khung BONE: run length + prior reset/OU (RL-OUPR).
- **Baseline:** spline cố định ước lượng rolling; Ý tưởng 1.
- **Metric:** log score; ổn định của đường cong ước lượng.
- **Rủi ro:** phức tạp nhất; thời gian kỳ nghỉ ngắn. Chỉ nên làm nếu Ý tưởng 1 xong sớm.
- **Novelty:** kết hợp trực tiếp với hướng nghiên cứu của nhóm Wand, phù hợp hồ sơ RA.

**Khuyến nghị:** Ý tưởng 1 làm lõi (khả thi trong 8 tuần, có baseline GARCH quen thuộc), Ý tưởng 2 hoặc 3 làm phần mở rộng tùy tiến độ.

---

## (d) Lộ trình học từ zero Bayes (khoảng 8 tuần, chạy song song với dự án 12/2026–01/2027)

Nguyên tắc: học "vừa đủ để cài BOCPD đúng" trong 2 tuần đầu, rồi mở rộng sang state-space/PF trong khi viết code baseline.

| Tuần | Chủ đề | Tài liệu công khai cụ thể (đã xác minh tồn tại) | Đầu ra tự kiểm |
|---|---|---|---|
| 1 | Suy luận Bayes cơ bản: prior, likelihood, posterior, conjugate (Beta–Binomial, Normal–Gamma), predictive distribution, Student-t | Gelman et al., *Bayesian Data Analysis* (3rd ed.), PDF miễn phí trên trang tác giả: http://www.stat.columbia.edu/~gelman/book/BDA3.pdf — Ch. 1–3; McElreath, *Statistical Rethinking* 2024, bài giảng + slide: https://github.com/rmcelreath/stat_rethinking_2024 (các bài đầu) | Tự suy ra predictive Student-t của mô hình Normal với precision Gamma |
| 2 | **BOCPD** + so sánh mô hình bằng evidence, proper scoring rules | Adams & MacKay (2007) (note `adams_mackay_2007`); BDA3 Ch. 6–7 (model checking, đánh giá dự báo); Gneiting & Raftery (2007) (cần tải thủ công) | Cài BOCPD Normal–Gamma trên return S&P/VN-Index; vẽ run length posterior |
| 3 | State-space & Kalman filter, DLM, discount factor | Särkkä & Svensson (2023), *Bayesian Filtering and Smoothing*, bản online của tác giả: https://users.aalto.fi/~ssarkka/pub/bfs_book_2023_online.pdf — Ch. 1–6 (Bayesian filtering equations & exact solutions, Kalman); Petris (2010), "An R package for dynamic linear models", JSS 36(12), DOI 10.18637/jss.v036.i12; Raftery et al. 2010 Mục 3 (forgetting) | Cài Kalman cho beta động; kiểm tra với `dlm`/`filterpy` |
| 4 | Monte Carlo, importance sampling, particle filter (bootstrap, APF), ESS, resampling | Särkkä & Svensson Ch. 11 (Particle filtering); Naesseth, Lindsten & Schön, *Elements of SMC* (arXiv:1903.04797), Mục 1–2; Doucet & Johansen (2011) Mục 1–4 | Cài bootstrap PF cho SV; so sánh với Kalman trên mô hình tuyến tính (kiểm tra đúng) |
| 5 | MCMC cơ bản (Metropolis–Hastings, Gibbs) → SV batch | BDA3 Ch. 10–12; Kim, Shephard & Chib (1998) Mục 1–3; Murphy, *Probabilistic Machine Learning: Advanced Topics* (book 2, miễn phí: https://probml.github.io/pml-book/book2.html) — các chương về MCMC và state-space | Fit SV batch (PyMC/Stan hoặc `particles` PMMH) trên cửa sổ train |
| 6 | Học tham số tĩnh: Liu–West, Storvik, PL, SMC², PMMH; path degeneracy | Kantas et al. (2015); Carvalho et al. (2010); Chopin et al. (2013); tài liệu thư viện `particles`: https://github.com/nchopin/particles và docs (SMC², IBIS) | Chạy SMC² cho SV trên ~1.000 ngày; so với Liu–West |
| 7 | Regime switching: Hamilton filter, MSSV, robust BOCPD | Doucet & Johansen Mục 2 (switching models), 4.6 (RBPF); Bao, Chiarella & Kang (2012); Knoblauch et al. (2018); Altamirano et al. (2023) + code https://github.com/maltamiranomontero/DSM-bocd | Thêm BOCPD robust vào pipeline |
| 8 | Đánh giá dự báo & backtest; online VB (tùy chọn) | Gneiting & Raftery (2007); Johannes, Korteweg & Polson (2014) phần đánh giá CE; Nystrup et al. (2018) (thiết kế backtest có phí); BONE (Duran-Martin et al. 2025) + https://github.com/gerdm/BONE | Bảng log score/CRPS + metric kinh tế sau phí, walk-forward |

Tài liệu nền thay thế/đào sâu: Chopin & Papaspiliopoulos (2020), *An Introduction to Sequential Monte Carlo* (Springer, DOI 10.1007/978-3-030-47845-2; mỗi chương có "Python corner" với `particles`) — mượn qua thư viện UTS; West & Harrison (1997), *Bayesian Forecasting and Dynamic Models* (DOI 10.1007/b98971) cho discount factor; Murphy, *Probabilistic Machine Learning: An Introduction* (book 1, miễn phí: https://probml.github.io/pml-book/book1.html) cho nền tảng xác suất.

Package/code đã xác minh tồn tại: `particles` (Python; bootstrap/guided/auxiliary PF, SMC², PMMH, smoothing); `filterpy` (Kalman, PF cơ bản; https://filterpy.readthedocs.io/); `bayesian_changepoint_detection` (Python, https://github.com/hildensia/bayesian_changepoint_detection); R `ocp` (BOCPD), `stochvol` (SV MCMC), `dma` (DMA), `dlm` (DLM); `rbocpdms` và `bocpdms` (Alan Turing Institute, robust BOCPD/BOCPDMS); `DSM-bocd`; `BONE` (Jax); `slow-momentum-fast-reversion` (code Wood et al.).

---

## 5 insight quan trọng nhất

1. **Học tham số tĩnh online bằng particle vẫn là bài toán mở** (Kantas et al. 2015; Chopin et al. 2013): PL/Storvik/Liu–West rẻ nhưng lệch hoặc biến thiên lớn khi T dài; SMC² chính xác nhưng chi phí tăng ~t². → Xương sống đề tài nên là mô hình lọc chính xác (BOCPD, DLM, HMM), tham số ước lượng lại theo walk-forward.
2. **Volatility/regime timing mới là nguồn lợi ích kinh tế, không phải dự báo mean** (Johannes–Polson–Stroud: Sharpe 0,71 vs 0,31; JKP 2014: lợi ích có ý nghĩa thống kê chỉ khi có SV + estimation risk). → Tín hiệu: xác suất regime / volatility dự báo → exposure.
3. **BOCPD là baseline tốt nhất về tỷ lệ "giá trị/công sức"**: đệ quy chính xác, O(t), dễ cài, có tiền lệ trên return ngày (Dow Jones), sinh log score miễn phí; điểm yếu chính là hazard và **nhạy outlier** — robust BOCPD (β-divergence, DSM) sửa được (FDR > 90% → 0% trên well-log), và điều này có ý nghĩa kinh tế trực tiếp (ít CP giả → ít turnover → ít phí).
4. **Forgetting/discount biến "tham số tĩnh" thành "tham số trôi chậm"** với cửa sổ hiệu dụng 1/(1−λ) — đơn giản, chính xác (Kalman), và có bằng chứng tài chính mạnh (Dangl–Halling: utility gain 1,8–5,8%/năm; DMA của Koop–Korobilis). Lấy trung bình Bayes trên lưới δ/λ thay vì chọn tay.
5. **Đánh giá phải kép: proper scoring rule + metric kinh tế sau phí, trong walk-forward** — predictive log score là sản phẩm phụ của mọi filter; nghiên cứu tài chính mạnh nhất (JKP 2014, Nystrup 2018) báo cáo CE/Sharpe sau phí, trễ thực thi và kiểm định bằng mô phỏng dưới null. Nhiều paper ML (Wood et al. 2022) không trừ phí trong kết quả chính — điểm cần làm tốt hơn.

---

## Giả định & ghi chú

- **Trạng thái đọc:** xem bảng đầu file và trường "Mức đọc" trong từng note. Không có tài liệu nào được trích dẫn mà chưa xác minh tồn tại; các DOI quan trọng đã kiểm tra qua Crossref API (KSC 1998, Gordon et al. 1993, Pitt–Shephard 1999, West–Harrison, Chopin–Papaspiliopoulos, Storvik 2002, Carvalho–Lopes 2007, SMC² 2013, PL 2010, Kantas 2015, DMA 2010, Dangl–Halling 2012, Gneiting–Raftery 2007, Gneiting–Ranjan 2011, Andrieu et al. 2010, Wilson et al. 2010, Petris 2010, Wood et al. 2022, Nemeth et al. 2014). Một số mục trong `manual_download` ghi "chưa xác minh DOI" (Caron et al. 2012; Lopes & Polson 2010) — chỉ biết qua danh mục tham khảo của paper đã đọc.
- **Bản working paper:** Koop–Korobilis, Dangl–Halling, Johannes–Korteweg–Polson, Kim–Shephard–Chib được đọc bản WP; số liệu có thể khác bản đăng tạp chí. Johannes–Polson–Stroud: chưa xác minh bản đăng tạp chí, trích dẫn như working paper.
- **Fearnhead & Liu (2007)** chưa đọc (server Lancaster từ chối kết nối) — nội dung tóm tắt dựa trên abstract và mô tả trong Knoblauch & Damoulas (2018).
- **Nystrup et al. (2018)** chỉ đọc abstract.
- **Quy tắc "độ lệch chuẩn log-likelihood ~1" cho PMMH** ở mục (b)2 là kiến thức chung trong tài liệu PMCMC, **chưa xác minh nguồn cụ thể trong phiên này** — cần tìm trích dẫn (vd. các bài về tuning pseudo-marginal) trước khi đưa vào báo cáo.
- **Thông số thị trường VN/Úc** (biên độ ±7% HOSE, T+2, phí môi giới, thuế bán) ghi theo hiểu biết chung, **cần xác minh** với quy định hiện hành và từng thời kỳ của dữ liệu trước khi dùng trong backtest; chi tiết ở `vietnam_market.md` và `australia_market.md`.
- **Thời lượng lộ trình học** giả định ~20–25 giờ/tuần; nếu ít hơn, cắt tuần 7–8 (MSSV, BONE) và giữ Ý tưởng 1.
- Các ước lượng chi phí tính toán (giây/phút/giờ) là ước lượng thô theo độ phức tạp và số liệu trong paper (vd. SMC² 1,5–7 giờ bằng Python thuần trên CPU 2008, chưa vector hóa), không phải đo đạc.
- Không có code triển khai trong lit review này; mọi "pseudo-code" trong notes là mô tả bằng lời.
- Ghi chú quy trình: tải về 23 PDF (arXiv, trang tác giả, repository); 7 lần tải thất bại (trả về HTML hoặc file hỏng) đã xóa; text trích xuất bằng `pdftotext` chỉ dùng để đọc, không thực thi nội dung nào.
