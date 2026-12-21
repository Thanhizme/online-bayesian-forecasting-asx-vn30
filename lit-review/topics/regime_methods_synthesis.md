# Tổng hợp: Phương pháp regime detection & chiến lược dựa trên regime (ngoài nhánh SMC thuần)

Phạm vi: Markov-switching/HMM, jump models, MS-GARCH, Bayes phi tham số (sticky HDP-HMM), phương pháp ML/không tham số (WK-means, changepoint offline), trend-following/volatility management như các "tín hiệu trạng thái" điều chỉnh exposure, và giới hạn của dự báo lợi suất. Áp dụng: VN-Index/VN30 và ASX200, dữ liệu ngày.
Notes chi tiết từng tài liệu: `lit-review/notes/regime_backtest/` (tên file trong ngoặc vuông bên dưới).

---

## 1. Bức tranh chung — 6 kết luận rút ra từ tài liệu

1. **Regime trong lợi suất chỉ số chủ yếu là regime volatility, không phải regime mean.** Ang & Timmermann (2012, Table 1): S&P 500 tháng, không bác bỏ µ0 = µ1 (p = 0.106) nhưng bác bỏ σ0 = σ1 (p = 0.016). Bulla et al. (2011): µ hai regime gần 0, σ chênh 2–3 lần. → Tín hiệu đáng tin nhất là *xác suất đang ở regime biến động cao*. [ang_timmermann_2012, bulla_2011]
2. **Persistence là nguồn lợi nhuận, không phải khả năng dự báo chuyển regime.** Chiến lược regime "nhận ra regime đã đổi rồi hưởng lợi từ việc nó kéo dài" (Nystrup et al. 2015, trích trong Shu et al. 2024). Do đó *độ ổn định của tín hiệu* (số lần chuyển/năm, turnover) quan trọng ngang độ chính xác. HMM thường chuyển 8.5 lần/năm (S&P, dữ liệu ngày), jump model với λ = 35–70 chỉ 0.5–0.8 lần/năm. [shu_yu_mulvey_2024]
3. **Điểm cuối cửa sổ là điểm suy luận kém nhất (edge effect).** Tỉ lệ phân loại sai của Viterbi/smoothing tăng từ ~3.5% lên ~6.5% ở quan sát cuối (Bulla et al. 2011, mô phỏng). Smoothed probability Pr(s_t | I_T) dùng dữ liệu tương lai → chỉ để mô tả. Chỉ filtered Pr(s_t | I_t) hoặc online DP mới dùng cho giao dịch. [bulla_2011, ang_timmermann_2012]
4. **Độ trễ phát hiện là cái giá không tránh được:** ~nửa tháng (COVID-2020, JM) đến median 25 ngày lịch (Nystrup et al. 2018, trích trong Shu et al. 2024) → bỏ lỡ hồi phục hình chữ V. Lợi ích chính là **giảm drawdown**, còn cải thiện lợi suất phụ thuộc vào vài cuộc khủng hoảng lớn. [shu_yu_mulvey_2024]
5. **Baseline đơn giản rất mạnh:** volatility targeting (Moreira & Muir 2017: Sharpe thị trường tăng ~25%), trend-following/TSMOM (Moskowitz et al. 2012), và chỉ báo bear-market nhị phân + vol (Daniel & Moskowitz 2016). Nhưng chính những baseline này cũng có phản biện OOS (Cederburg et al. 2020: bản real-time của volatility-managed thua ở 72/103 chiến lược). → Một mô hình regime chỉ có giá trị nếu **thắng các baseline này OOS sau phí**. [moreira_muir_2017, moskowitz_ooi_pedersen_2012, daniel_moskowitz_2016]
6. **Dự báo mean của lợi suất chỉ số rất khó** (Welch & Goyal 2008); lợi ích chỉ xuất hiện khi kết hợp ràng buộc hợp lý (Campbell & Thompson 2008) hoặc **volatility thay đổi + estimation risk theo kiểu Bayes** (Johannes, Korteweg & Polson 2014: Sharpe 0.31 → 0.54). → Nhánh Bayes của dự án có lý do lý thuyết rõ: tích hợp bất định tham số. [welch_goyal_2008, campbell_thompson_2008, johannes_korteweg_polson_2014]

---

## 2. Bảng so sánh các phương pháp regime

Ký hiệu cột "Look-ahead": rủi ro look-ahead **nếu dùng đúng như bài gốc**; "Không" = có cách dùng real-time chuẩn.

| Phương pháp | Online hay offline? | Look-ahead khi fit? | Số tham số (univariate, K=2) | Độ ổn định tín hiệu | Bằng chứng OOS (đã đọc) | Độ khó (với nền ARIMA/GARCH) |
|---|---|---|---|---|---|---|
| **Gaussian HMM / Markov-switching** (Hamilton 1989; Bulla 2011) | Fit batch (EM) trên cửa sổ trượt; filtered prob là online | Không, nếu chỉ dùng filtered/Viterbi-điểm-cuối trên cửa sổ quá khứ. CÓ nếu dùng smoothed prob | 2µ + 2σ + 2 p_ii = 6 (+AR) | Kém: 8.5 lần chuyển/năm (S&P, ngày); cần median filter | Có: Bulla 2011 (5 chỉ số, Sharpe S&P 0.39 → 0.58 sau phí 10bp); Shu 2024 (HMM thua JM) | Thấp (`hmmlearn`, `statsmodels`) |
| **Statistical jump model** (Nystrup 2020; Shu, Yu & Mulvey 2024) | Fit batch 6 tháng/lần + DP online hằng ngày; có `predict_online` | Không (Shu 2024 làm chuẩn); chú ý chọn λ phải bằng online inference trên validation | K·D centroid + λ (+ halflife features) | Tốt: λ điều khiển trực tiếp; 0.5–0.8 lần chuyển/năm | Có, mạnh nhất: S&P Sharpe 0.48 → 0.68, MDD −55% → −27%; DAX, Nikkei tương tự (1990–2023, phí 10bp, trễ 1 ngày) | Trung bình (`jumpmodels`) |
| **Continuous JM** (Aydınhan et al. 2024) | Như JM, ra xác suất | Không | như JM + mode-loss | Tốt | Chỉ abstract; Shu 2024: không khác JM với chiến lược 0/1 | Trung bình |
| **JM + XGBoost** (Shu, Yu & Mulvey 2024b) | Nhãn JM quá khứ → classifier dự báo t+1 | Không (tác giả nhấn mạnh fit nhãn chỉ trên quá khứ, phê phán nghiên cứu trước gắn nhãn toàn mẫu) | Nhiều (XGBoost + macro features) | Trung bình (phải làm mượt xác suất) | Có: 12 tài sản 2007–2023, LargeCap 0/1 Sharpe 0.50 → 0.79; MinVar 0.70 → 1.12 | Trung bình–cao |
| **MS-GARCH** (Haas et al. 2004; Ardia et al. 2018, 2019) | Filtered prob online; refit mỗi 10 ngày đủ | Không (Hamilton filter one-step) | ~2×(4–5) + 2 + shape ≈ 12 | Trung bình | Có (dự báo rủi ro): 426 cổ phiếu + 11 chỉ số + 8 FX, OOS 2008–2016; MS tốt hơn cho cổ phiếu, ít lợi với chỉ số nếu đã dùng Student-t | Trung bình (R `MSGARCH`) — cầu nối tự nhiên từ GARCH |
| **MS-VAR đa biến** (Guidolin & Timmermann 2007) | Filtered; refit tháng | Có "look-ahead cấp thiết kế" (chọn số regime trên toàn mẫu — tác giả thừa nhận) | Rất nhiều (4 regime × VAR 4 biến) | Trung bình | Có (tháng, realized utility): RS tốt ở horizon 12–120 tháng; kém hơn 2000–2003 | Cao |
| **Sticky HDP-HMM** (Fox et al. 2011) | MCMC batch (blocked Gibbs); có thể refit định kỳ + forward filter | Không nếu refit trên quá khứ | Prior (γ, α+κ, ρ) + tham số phát xạ; số regime học từ dữ liệu | Tốt nhờ κ (stickiness) | Không có bằng chứng tài chính trong bài (ứng dụng speaker diarization) | Cao (MCMC, label switching) |
| **Wasserstein k-means** (Horvath et al. 2021) | Offline clustering các đoạn | **CÓ** nếu dùng nguyên bản (centroid fit toàn mẫu) | k, h1, h2 | Không có cơ chế persistence | Chỉ mô tả (SPY theo giờ) + mô phỏng: chính xác 90–91% vs HMM 58–75% | Trung bình |
| **PELT changepoint** (Killick et al. 2012) | Offline | **CÓ** (segmentation dùng toàn chuỗi; changepoint cuối thay đổi khi có dữ liệu mới) | penalty β (+ minimum segment) | Nhạy với β | Không (chỉ mô phỏng & dữ liệu sóng biển) | Thấp (`ruptures`) |
| **Volatility targeting** (Moreira & Muir 2017) | Online (RV tháng trước) | Không (chỉ c dùng toàn mẫu — không ảnh hưởng Sharpe); trọng số kết hợp tối ưu thì CÓ (Cederburg 2020) | 0–1 | Cao | Có nhưng tranh cãi (Cederburg 2020) | Rất thấp |
| **TSMOM / trend** (Moskowitz et al. 2012) | Online | Không (σ_{t−1} EWMA) | look-back, holding, halflife vol | Cao | Có: 58/58 futures dương (1985–2009), gross | Rất thấp |
| **Bear indicator + vol** (Daniel & Moskowitz 2016) | Online | Không (ex ante); cảnh báo Grundy–Martin dùng beta tương lai | 2–3 | Cao | Có (momentum) | Thấp |

---

## 3. Bài học thiết kế cho chiến lược dựa trên regime (dữ liệu ngày)

- **Định nghĩa tín hiệu:** dùng *xác suất lọc* hoặc *trạng thái online cuối* — không bao giờ smoothed. Exposure: 0/1 (Bulla 2011; Shu 2024) hoặc tuyến tính theo xác suất (Nystrup et al. 2016 — trích trong Shu 2024 — cho kết quả tương tự 0/1).
- **Trễ giao dịch:** tín hiệu cuối ngày t → giao dịch ở t+1 (đóng cửa) hoặc t+2. VN có T+2 settlement và biên độ giá → nên mô phỏng trễ ≥ 1 ngày và kiểm tra độ bền với trễ 5, 10 ngày (Shu 2024).
- **Chọn siêu tham số (λ, K, smoothing):** time-series CV trên **online inference** của cửa sổ validation trước đó (Shu 2024, footnote 14) — không chọn theo khớp in-sample.
- **Cửa sổ ước lượng:** S&P dùng 2000–3000 ngày; VN-Index chỉ có dữ liệu ngày dày đặc từ ~2007 → cần cửa sổ ngắn hơn (1000–1500 ngày) + prior Bayes để ổn định, và nói rõ trong phần giới hạn.
- **Features:** đơn giản & dùng chung cho mọi thị trường để tránh overfit (Shu 2024: EWM downside deviation hl 10, EWM Sortino hl 20, 60).
- **Đặc thù VN cần kiểm tra (phối hợp với phần lit review thị trường):** biên độ trần/sàn cắt đuôi phân phối → Gaussian HMM/MS-GARCH bị lệch; không short cơ sở → long/cash; phí + thuế bán cao hơn → turnover thấp càng quan trọng; tài sản "phi rủi ro" (lãi suất tiền gửi/T-bill VN) cần nguồn dữ liệu ngày.

---

## 4. Ý tưởng đề tài (3–5)

### Ý tưởng 1 — "Prior stickiness Bayes vs jump penalty": tín hiệu regime bền vững có cần tune bằng backtest không?
- **Câu hỏi:** Một HMM Bayes với prior "dính" (sticky, Fox et al. 2011 — bản truncated K nhỏ) suy luận online (forward filtering/particle filter) có tạo tín hiệu regime **ổn định và có lợi sau phí** tương đương jump model có λ được tune bằng Sharpe-CV (Shu 2024) không? Nếu có, ta tránh được một nguồn data snooping (tune λ theo Sharpe).
- **Mô hình:** (a) Gaussian HMM (MLE) + median filter; (b) JM (λ CV); (c) sticky Bayesian HMM với prior ρ cố định từ trước (không tune trên dữ liệu) — filtered posterior P(bear | y_{1:t}).
- **Tín hiệu:** exposure 0/1 hoặc w_t = 1 − P(bear).
- **Baseline:** buy-and-hold; volatility targeting; trend 200 ngày/TSMOM 12 tháng.
- **Metric:** Sharpe, MDD, Calmar, turnover, số lần chuyển/năm, latency; DSR & PBO theo nhật ký thử; SPA vs baseline; predictive log score của mô hình mật độ.
- **Rủi ro:** MCMC/SMC chậm với refit hằng ngày; dữ liệu VN ngắn; kết quả âm (Bayes không thắng) — vẫn công bố được dưới dạng so sánh trung thực.
- **Novelty:** so sánh trực tiếp *prior* (Bayes) vs *penalty được tune* (frequentist ML) như hai cách mã hoá persistence, trên thị trường cận biên (VN) và phát triển (Úc); chưa thấy trong các tài liệu đã đọc.

### Ý tưởng 2 — MS-GARCH Bayes vs GARCH cho dự báo rủi ro và volatility targeting ở VN30 & ASX
- **Câu hỏi:** Kết quả của Ardia et al. (2018) (MS tốt hơn cho cổ phiếu riêng lẻ, Bayes cải thiện đuôi trái) có tái lập ở thị trường cận biên có biên độ giá (VN30) và ở ASX top-50 không? Và cải thiện dự báo có chuyển thành giá trị kinh tế qua volatility targeting không?
- **Mô hình:** GARCH/GJR (Normal, Student-t) vs MS2-GJR; ML vs MCMC; refit mỗi 10 ngày, cửa sổ 1000–1500.
- **Tín hiệu:** w_t = σ_target / σ̂_{t+1|t} (giới hạn ≤ 1 cho VN).
- **Baseline:** EWMA vol (RiskMetrics), GARCH-t.
- **Metric:** VaR backtest (Kupiec, Christoffersen, DQ), QL/FZL/wCRPS, log score; DM với HAC; FDR qua nhiều cổ phiếu; GW conditional test với h_t = chỉ báo vol cao; Sharpe/MDD của volatility targeting sau phí.
- **Rủi ro:** R-only package (MSGARCH) — gọi qua `rpy2` hoặc chấp nhận R cho phần này; biên độ giá làm VaR 1% khó định nghĩa.
- **Novelty:** bằng chứng ngoài mẫu cho MS-GARCH trên VN (thị trường có price limit) — khoảng trống so với mẫu của Ardia et al. (Mỹ, châu Âu, Nhật, HK, Hàn).

### Ý tưởng 3 — Regime là "công tắc" cho trend-following/momentum: có hơn chỉ báo nhị phân đơn giản không?
- **Câu hỏi:** Xác suất regime (HMM/JM/Bayes) có dự báo crash của momentum/trend tốt hơn chỉ báo bear-market 24 tháng × volatility 126 ngày của Daniel & Moskowitz (2016) không?
- **Mô hình:** long-only momentum trên VN30 / ASX top-50 (winners vs thị trường) hoặc TSMOM trên chỉ số; tắt/giảm khi P(regime bất lợi) cao.
- **Baseline:** momentum tĩnh; momentum constant-vol; momentum + chỉ báo Daniel–Moskowitz.
- **Metric:** Sharpe, skewness, MDD, alpha (t ≥ 3 theo Harvey–Liu–Zhu), SPA/StepM.
- **Rủi ro:** survivorship bias trong thành phần VN30/ASX lịch sử (cần danh sách thành phần theo thời gian); số "crash" ít.
- **Novelty:** kiểm định trên hai thị trường châu Á–Thái Bình Dương khác cấu trúc nhà đầu tư (VN nhiều nhà đầu tư cá nhân).

### Ý tưởng 4 — Online vs offline: định lượng "cái giá của real-time" trong nhận diện regime
- **Câu hỏi:** Chênh lệch giữa regime ex post (PELT/WK-means/smoothed HMM trên toàn mẫu) và regime real-time (filtered HMM, online JM, Bayes) là bao nhiêu về độ trễ, báo động giả và Sharpe? Bao nhiêu phần "lợi nhuận regime" trong các nghiên cứu in-sample biến mất khi chuyển sang real-time?
- **Mô hình:** "oracle" offline (PELT với β theo BIC; WK-means) làm nhãn tham chiếu; các phương pháp online so với oracle.
- **Metric:** latency trung vị, precision/recall phát hiện điểm đổi trong cửa sổ ±10 ngày (Killick 2012 dùng tiêu chí tương tự), chênh lệch Sharpe oracle vs real-time.
- **Rủi ro:** nhãn oracle phụ thuộc β/k (không có "sự thật") — trình bày như phân tích độ nhạy.
- **Novelty:** đo trực tiếp look-ahead bias vốn hay bị bỏ qua (Bulla 2011 edge effect; Guidolin–Timmermann look-ahead cấp thiết kế; Uysal & Mulvey bị Shu et al. phê phán).

### Ý tưởng 5 — Mô hình phí dựa trên OHLC và độ bền của chiến lược regime trước chi phí giao dịch thực tế ở VN
- **Câu hỏi:** Lợi thế của chiến lược regime (vốn có turnover 44–290%/năm) còn lại bao nhiêu khi phí = phí + thuế + half-spread Corwin–Schultz thay đổi theo thời gian (tăng mạnh trong khủng hoảng — đúng lúc chiến lược giao dịch)?
- **Metric:** Sharpe sau phí theo nhiều kịch bản; điểm hoà vốn (break-even cost).
- **Novelty:** phần lớn tài liệu dùng phí cố định 5–10bp (Bulla 2011; Shu 2024) — không phản ánh việc spread tăng trong regime biến động cao.
- Có thể gộp làm một mục robustness trong đề tài 1 hoặc 2.

---

## 5. Gợi ý bộ 3 phương pháp cho mỗi thị trường (đầu vào cho lựa chọn cuối)

| | Phương pháp Bayes (bắt buộc ≥1) | Phương pháp 2 | Phương pháp 3 |
|---|---|---|---|
| **VN** | Sticky Bayesian HMM (truncated, K = 2–3) với filtered posterior — hoặc phương pháp SMC do nhánh Bayes đề xuất | Statistical jump model (`jumpmodels`) — baseline mạnh nhất về persistence | MS-GARCH (ML & Bayes) hoặc volatility targeting làm baseline kinh tế |
| **Úc** | Như VN (để so sánh chéo thị trường) | Jump model + XGBoost với macro features Úc (lợi suất AGB, A-VIX) | MS-GARCH / TSMOM trên ASX200 |

Lý do dùng cùng khung cho hai thị trường: so sánh chéo thị trường là đóng góp chính; dùng chung features và giao thức tránh overfit theo từng thị trường (Shu 2024 dùng features cố định cho 3 chỉ số).

---

## Giả định & ghi chú

- **Mức đọc khác nhau:** đọc full: Ang & Timmermann 2012, Shu–Yu–Mulvey 2024, Bulla 2011, Killick 2012 (phần chính). Đọc phần lớn/chọn lọc (phương pháp + kết quả + kết luận): Ardia 2018, 2019; Shu 2024b; Horvath 2021; Fox 2011; Guidolin–Timmermann (bản WP 2005); Moskowitz 2012; Daniel–Moskowitz (bản WP); Moreira–Muir; Welch–Goyal; Campbell–Thompson; Johannes–Korteweg–Polson. **Chỉ abstract:** Nystrup et al. 2020, Aydınhan et al. 2024, Cederburg et al. 2020. Các số liệu dẫn từ những bài này được ghi rõ nguồn thứ cấp trong note.
- Số liệu Guidolin–Timmermann và Daniel–Moskowitz lấy từ **bản working paper**, có thể khác bản tạp chí.
- Mọi so sánh "OOS" trong bảng là theo thiết kế của từng bài (thị trường, giai đoạn, phí khác nhau) — **không so sánh trực tiếp được** con số giữa các bài.
- Nhận định về đặc thù VN (biên độ giá, T+2, phí/thuế, không short) là giả định làm việc cần đối chiếu với phần lit review thị trường (`vietnam_market.md`, `australia_market.md`); tôi không đưa con số phí cụ thể cho VN/Úc.
- Các ý tưởng đề tài là đề xuất của tôi dựa trên khoảng trống quan sát được trong các tài liệu đã đọc; "novelty" chỉ khẳng định trong phạm vi các tài liệu này, chưa phải tổng quan đầy đủ.
- Package được nêu theo README/tài liệu đã xem; chưa cài đặt hay kiểm tra API (`jumpmodels`, `hmmlearn`, `MSGARCH`, `ruptures`, `arch`).
- Thiếu: Hamilton 1989 (gốc), Nystrup thesis/2020 full text, Haas et al. 2004, sách López de Prado 2018 — xem `manual_download/regime_backtest.md`.
