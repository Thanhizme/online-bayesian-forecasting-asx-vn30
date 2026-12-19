# Giao thức đánh giá backtest chuẩn nghiên cứu cho dự án

Mục tiêu: một giao thức **được cố định trước khi chạy thí nghiệm**, để kết quả (dù dương hay âm) đứng vững trước phản biện kiểu RA/PhD. Áp dụng cho VN (VN-Index/VN30) và Úc (ASX200), dữ liệu ngày, chỉ backtest/paper trading.
Notes chi tiết: `lit-review/notes/regime_backtest/` (tên file trong ngoặc vuông).

---

## 0. Nguyên tắc nền (vì sao cần giao thức)

- Data snooping gần như không tránh được với chuỗi thời gian tài chính vì chỉ có **một lịch sử** (White 2000). Ví dụ của White: mô hình tốt nhất trong 3,654 mô hình chỉ báo kỹ thuật dự báo hướng S&P 500 có p-value naive 0.0036 nhưng p-value Reality Check 0.204. [white_2000_reality_check]
- Một lần chia train/test theo thời gian **không đủ**: chiến lược "alpha-bet" theo chữ cái mã cổ phiếu vẫn "được xác nhận" OOS 1989–2015 (Arnott, Harvey & Markowitz 2019). Pseudo-OOS không miễn nhiễm data mining nếu nhà nghiên cứu lặp lại trên phần OOS (Diebold 2015). [arnott_harvey_markowitz_2019, diebold_2015_dm]
- Ngưỡng t > 2 là quá thấp khi cả ngành đã thử hàng trăm factor; HLZ đề xuất t > 3.0 (Harvey, Liu & Zhu 2016). [harvey_liu_zhu_2016]
- Hiệu quả backtest bị thổi phồng bởi (i) chọn cấu hình tốt nhất trong nhiều lần thử và (ii) lợi suất không chuẩn → cần Deflated Sharpe (Bailey & López de Prado 2014) và PBO (Bailey et al. 2017). [bailey_lopezdeprado_2014_dsr, bailey_borwein_lopezdeprado_zhu_2017_pbo]

---

## 1. Checklist giao thức (thứ tự thực hiện)

### A. Trước khi chạm dữ liệu test (pre-registration nội bộ)
- [ ] **A1. Viết giả thuyết & cơ chế kinh tế trước** (vd. "regime biến động cao có Sharpe thấp → giảm exposure cải thiện Sharpe/MDD"). *Lý do:* Arnott et al. (2019) điểm 1; Hansen (2005) khuyên giới hạn tập mô hình vào những gì có cơ sở lý thuyết.
- [ ] **A2. Cố định danh sách phương pháp, lưới siêu tham số, features, phép biến đổi dữ liệu, quy tắc outlier** trong file cấu hình có version (git). Chỉ một quy tắc winsorize/outlier. *Lý do:* Arnott et al. điểm 2–3.
- [ ] **A3. Chia dữ liệu 3 tầng theo thời gian:**
  1. *Development* (đầu mẫu → ~T−4 năm): walk-forward để phát triển.
  2. *Validation OOS* (walk-forward tiếp nối): báo cáo kết quả chính.
  3. *Holdout cuối* (vd. 2024-01 → cuối dữ liệu, ~2–3 năm): **khoá, chạy đúng một lần** sau khi đóng băng thiết kế. *Lý do:* Guidolin & Timmermann (2005/2007) thừa nhận việc chọn đặc tả có thể hưởng lợi từ toàn mẫu và phải thêm giai đoạn hậu mẫu 2000–2003; Arnott et al. điểm 4b (cấm "lặp OOS"). [guidolin_timmermann_2007]
- [ ] **A4. Chọn baseline trước:** buy-and-hold; volatility targeting 1/RV (Moreira & Muir 2017); trend/TSMOM 12 tháng với vol scaling EWMA 60 ngày (Moskowitz et al. 2012); Gaussian HMM 0/1 + median filter (Bulla et al. 2011); với dự báo lợi suất: trung bình lịch sử (Welch & Goyal 2008); với dự báo vol: EWMA/GARCH-t. [moreira_muir_2017, moskowitz_ooi_pedersen_2012, bulla_2011, welch_goyal_2008]

### B. Chống look-ahead bias (kỹ thuật)
- [ ] **B1. Mọi đại lượng tại t chỉ dùng thông tin ≤ t:** features, chuẩn hoá (mean/std của z-score tính trên cửa sổ train, không toàn mẫu), volatility σ_{t−1} cho lợi suất t (Moskowitz et al. 2012 làm đúng như vậy). Hằng số chuẩn hoá/trọng số kết hợp phải ước lượng expanding window (bài học Cederburg et al. 2020 với Moreira & Muir). [moskowitz_ooi_pedersen_2012, moreira_muir_2017]
- [ ] **B2. Chỉ dùng filtered probability hoặc trạng thái online cuối cùng** — không smoothed/Viterbi toàn mẫu (Ang & Timmermann 2012; Bulla 2011 edge effect). Không gắn nhãn regime trên toàn mẫu rồi train classifier (Shu, Yu & Mulvey 2024b phê phán Uysal & Mulvey 2021). [ang_timmermann_2012, shu_yu_mulvey_2024_assetspecific]
- [ ] **B3. Không dùng tham số "nhìn về tương lai"** (vd. beta ex post — Grundy & Martin bị Daniel & Moskowitz 2016 chỉ ra là không triển khai được). [daniel_moskowitz_2016]
- [ ] **B4. Trễ thực thi:** tín hiệu dùng giá đóng cửa ngày t → giao dịch tại đóng cửa t+1 (trễ 1 ngày, như Shu et al. 2024) hoặc mở cửa t+1; chạy độ nhạy trễ 1/5/10 ngày. VN: chú ý T+2 settlement và giới hạn bán (cần đối chiếu phần thị trường).
- [ ] **B5. Dữ liệu:** total return index (có cổ tức) cho chỉ số; giá điều chỉnh corporate actions cho cổ phiếu; **danh sách thành phần chỉ số theo thời gian (point-in-time)** để tránh survivorship bias khi làm trên VN30/ASX top-N; ghi ngày công bố của dữ liệu macro (dữ liệu bị sửa đổi/vintage — Diebold 2015).
- [ ] **B6. Purging & embargo khi tune siêu tham số bằng CV bên trong tập train:** loại quan sát train có cửa sổ nhãn chồng lấn với test, embargo ≥ độ dài trí nhớ dài nhất của features (vd. EWM halflife 60 → vài trăm ngày trí nhớ hiệu dụng; chọn embargo bảo thủ). *Nguồn:* López de Prado (2018) — **chưa đọc sách, nắm qua nguồn thứ cấp**. [lopezdeprado_2018_purged_cv]

### C. Walk-forward
- [ ] **C1. Sơ đồ chính: walk-forward rolling** (cửa sổ cố định, vd. 1000–1500 ngày cho VN; 2000–3000 cho ASX) — vừa thích nghi với thay đổi cấu trúc, vừa hợp với kiểm định Giacomini–White (yêu cầu rolling window hữu hạn để so mô hình lồng nhau). Báo cáo thêm expanding window làm độ nhạy. [giacomini_white_2006]
- [ ] **C2. Tần suất refit:** mô hình nặng refit định kỳ (JM 6 tháng/lần — Shu 2024; MS-GARCH 10 ngày/lần cho kết quả tương tự refit hằng ngày — Ardia 2018), nhưng **suy luận/filter hằng ngày**. [shu_yu_mulvey_2024, ardia_et_al_2018_ijf]
- [ ] **C3. Tune siêu tham số bằng hiệu quả của online inference trên cửa sổ validation trước đó** (λ, smoothing, K), cập nhật định kỳ (tháng) — không tune theo khớp in-sample. [shu_yu_mulvey_2024]
- [ ] **C4. Phân tích bổ sung CSCV/CPCV** để có phân phối Sharpe OOS và PBO thay vì một đường duy nhất. [bailey_borwein_lopezdeprado_zhu_2017_pbo, lopezdeprado_2018_purged_cv]

### D. Chi phí giao dịch & trượt giá (dữ liệu ngày)
- [ ] **D1. Mô hình chi phí một chiều = phí môi giới + thuế/phí giao dịch theo quy định (VN có thuế khi bán) + half-spread + impact/slippage.** Tham số phí/thuế lấy từ phần lit review thị trường (không bịa ở đây).
- [ ] **D2. Half-spread thay đổi theo thời gian** ước lượng từ OHLC ngày bằng Corwin & Schultz (2012) (tương quan 0.873 với spread TAQ ở Mỹ) hoặc Abdi & Ranaldo (2017, chưa đọc). Spread tăng mạnh trong regime biến động cao — đúng lúc chiến lược giao dịch. [corwin_schultz_2012]
- [ ] **D3. Báo cáo theo lưới phí** (vd. 0, 10, 25, 50, 100 bp một chiều) và **chi phí hoà vốn**; tài liệu regime thường dùng 5–10bp (Bulla 2011; Shu 2024; Shu 2024b) — quá lạc quan cho nhà đầu tư cá nhân VN.
- [ ] **D4. Ràng buộc thực tế:** long-only/cash cho VN cơ sở; đòn bẩy ≤ 1 trừ khi dùng futures (VN30F, SPI 200); ngày chạm trần/sàn có thể không khớp lệnh (cần quy tắc mô phỏng); thanh khoản (giới hạn % khối lượng ngày khi làm cổ phiếu riêng).

### E. Metric báo cáo
- [ ] **E1. Hiệu quả:** CAGR, vol, Sharpe (annualize đúng; báo cáo cả SR theo tần suất gốc dùng cho DSR), Sortino, **MDD**, Calmar, ES 5%, skewness/kurtosis lợi suất chiến lược, turnover/năm, tỉ lệ thời gian trong thị trường (leverage trung bình — Shu 2024 nhắc rằng giảm exposure ngẫu nhiên cũng giảm Sharpe theo √l), số lần chuyển regime/năm, độ trễ phát hiện.
- [ ] **E2. Giá trị kinh tế:** certainty equivalent (CRRA γ = 3–5) như Guidolin & Timmermann và Johannes, Korteweg & Polson (2014); alpha so với baseline với t-stat HAC, so ngưỡng 3.0 (HLZ). [johannes_korteweg_polson_2014, harvey_liu_zhu_2016]
- [ ] **E3. Dự báo (nếu mô hình cho dự báo mật độ/vol/xác suất):** predictive log score (proper scoring rule — so sánh mô hình Bayes và frequentist trên cùng thang); QLIKE/MSE cho volatility; VaR backtest (Kupiec UC, Christoffersen CC, DQ của Engle–Manganelli) và loss FZL/QL/wCRPS như Ardia et al. (2018); OOS R² so với trung bình lịch sử + đồ thị cumulative SSE difference (Welch & Goyal 2008; Campbell & Thompson 2008). [ardia_et_al_2018_ijf, campbell_thompson_2008]
- [ ] **E4. Phân tích theo giai đoạn/regime:** kết quả theo subperiod (vd. trước/sau 2008, COVID 2020, 2022), vì lợi ích regime tập trung ở vài khủng hoảng (Shu 2024).

### F. Kiểm định thống kê
| Câu hỏi | Kiểm định | Ghi chú triển khai |
|---|---|---|
| Dự báo A có tốt hơn B (một cặp)? | **Diebold–Mariano** trên chuỗi loss differential, SE HAC | Hợp lệ cho so sánh *dự báo*; không dùng để "chứng minh mô hình đúng" (Diebold 2015). [diebold_2015_dm] |
| A tốt hơn B *trong điều kiện nào* (vd. khi vol cao)? Có mô hình lồng nhau? | **Giacomini–White** conditional test, test function h_t = (1, chỉ báo regime_t) | Cần rolling window hữu hạn. [giacomini_white_2006] |
| Có cấu hình nào trong tất cả cấu hình đã thử thắng benchmark không? | **Hansen SPA** (báo cáo SPA_l, SPA_c, SPA_u), kèm White RC | Stationary bootstrap; loss = −lợi suất ngày sau phí hoặc −log score. RC dễ bị "pha loãng" bởi mô hình kém (p 10.6% → 96.3% trong ví dụ của Hansen). [hansen_2005_spa, white_2000_reality_check] |
| *Những* phương pháp nào thắng benchmark? | **Romano–Wolf StepM** (kiểm soát FWER) | [romano_wolf_2005] |
| Nhiều tài sản/cổ phiếu cùng lúc (vd. 30 mã VN30) | Holm (FWER) hoặc Benjamini–Hochberg/BHY (FDR) | Ardia et al. (2018) dùng FDR cho 426 cổ phiếu. [harvey_liu_zhu_2016, ardia_et_al_2018_ijf] |
| Sharpe của chiến lược cuối cùng có ý nghĩa sau khi tính số lần thử & non-normality? | **Deflated Sharpe Ratio** (yêu cầu DSR ≥ 0.95) | Xem mục 2. [bailey_lopezdeprado_2014_dsr] |
| Quy trình chọn cấu hình có overfit không? | **PBO qua CSCV** (S = 8–16; bác bỏ nếu PBO > 0.05 theo gợi ý của tác giả), performance degradation, probability of loss | Mỗi cột M = chuỗi P&L OOS walk-forward của một cấu hình. [bailey_borwein_lopezdeprado_zhu_2017_pbo] |
| Khoảng tin cậy cho Sharpe/CE/MDD | Block bootstrap (độ dài khối ≈ horizon; Guidolin & Timmermann dùng 50,000 lần) hoặc stationary bootstrap | |

### G. Robustness bắt buộc
- [ ] Độ nhạy: trễ thực thi (1/5/10 ngày), phí (lưới D3), độ dài cửa sổ, K (2 vs 3), λ/prior, ngày bắt đầu backtest.
- [ ] Hai thị trường (VN, Úc) dùng **cùng giao thức và cùng features** (Shu 2024 dùng features cố định cho 3 chỉ số) — khác biệt giữa thị trường là kết quả, không phải lý do để tune riêng.
- [ ] Mô phỏng (synthetic data từ HMM/MS-GARCH đã biết regime) để kiểm tra bộ code: phương pháp có phục hồi đúng regime và không có leakage (chiến lược trên random walk phải có Sharpe ≈ 0 sau DSR).

---

## 2. Nhật ký thử nghiệm (experiment log) & cách tính Deflated Sharpe

### 2.1 Cấu trúc nhật ký (mỗi lần chạy backtest = 1 dòng, append-only, có trong git)
| Trường | Ví dụ / ghi chú |
|---|---|
| `run_id`, `timestamp`, `git_commit` | ràng buộc kết quả với đúng phiên bản code |
| `market`, `asset`, `data_version` | VN / VNINDEX / snapshot 2026-12-01 |
| `method`, `family` | `jump_model` / `regime` (dùng để gom cụm khi ước tính số lần thử độc lập) |
| `hyperparams` (JSON) | λ, K, halflife, prior ρ, window, refit freq |
| `cost_model` | phí bp, mô hình spread |
| `sample_split` | dev / validation / holdout — **holdout chỉ được xuất hiện đúng 1 lần cho mỗi thiết kế cuối** |
| `purpose` | exploratory / tuning / final / robustness |
| Kết quả | SR (theo ngày), SR năm, CAGR, vol, MDD, turnover, skew, kurtosis, T (số quan sát) |
| Đường dẫn chuỗi P&L ngày | lưu Parquet để dựng ma trận M cho PBO/SPA và tính tương quan giữa các lần thử |
| `notes` | lý do chạy, thay đổi so với lần trước |

Quy tắc: **ghi cả lần thất bại**, kể cả chạy lỗi logic được sửa (đánh dấu `invalid` kèm lý do, không xoá) — Arnott et al. (2019) điểm 2a; Bailey et al. (2017) nhấn mạnh file-drawer problem làm PBO bị đánh giá thấp.

### 2.2 Tính DSR cho chiến lược được chọn (theo Bailey & López de Prado 2014)
1. M = tổng số cấu hình đã thử trong cùng "họ" quyết định (từ nhật ký, mọi `purpose` trừ `invalid` do bug).
2. Tính ma trận tương quan của các chuỗi P&L → ρ̂ trung bình → số lần thử độc lập **N̂ = ρ̂ + (1 − ρ̂)·M** (Phụ lục A.3 của bài). Báo cáo thêm N = M (bảo thủ nhất).
3. V[{SR̂_n}] = phương sai Sharpe (theo tần suất ngày, không annualize) giữa các lần thử.
4. SR̂_0 = √V · ((1−γ)·Φ⁻¹(1 − 1/N̂) + γ·Φ⁻¹(1 − 1/(N̂·e))), γ ≈ 0.5772.
5. DSR = Φ( (SR̂ − SR̂_0)·√(T−1) / √(1 − γ̂_3·SR̂ + (γ̂_4 − 1)/4·SR̂²) ), với γ̂_3, γ̂_4 = skewness, kurtosis lợi suất ngày của chiến lược chọn.
6. Báo cáo: M, N̂, V, T, γ̂_3, γ̂_4, SR̂, SR̂_0, DSR. Ngưỡng 0.95.
*Ví dụ trong bài:* SR năm 2.5 trên 5 năm dữ liệu ngày vẫn chỉ có DSR ≈ 0.90 sau khi tính số lần thử và skew/kurtosis.

### 2.3 Báo cáo số lần thử trong bài viết cuối
- Bảng "Experimental budget": số cấu hình theo phương pháp × thị trường, số lần chạy holdout (phải = 1), DSR, PBO, p-value SPA/StepM.
- Câu chuẩn: "Chúng tôi đã đánh giá M cấu hình (N̂ độc lập ước tính) trước khi chọn …; mọi kết quả, kể cả âm, có trong phụ lục/nhật ký."

---

## 3. Bộ kết quả tối thiểu cho báo cáo 3–5 trang
1. Bảng hiệu quả OOS (validation + holdout) cho mỗi thị trường: phương pháp × {Sharpe, CAGR, vol, MDD, Calmar, turnover, % thời gian đầu tư} sau phí — tham khảo định dạng Table 4 của Shu et al. (2024).
2. Đồ thị wealth + vùng regime real-time (không smoothed) + cumulative SSE/log-score difference.
3. Bảng kiểm định: DM/GW cho dự báo; SPA & StepM cho chiến lược; DSR & PBO.
4. Độ nhạy phí & trễ.
5. Checklist 7 điểm Arnott et al. (2019) — dự án đáp ứng thế nào.

---

## Giả định & ghi chú

- **Mức đọc:** DSR (phương pháp, ví dụ, phụ lục A.1, A.3), PBO (thuật toán CSCV, thống kê, hạn chế), White RC (cài đặt, ví dụ, kết luận), Hansen SPA (tóm tắt, ý tưởng, ứng dụng, kết luận), Diebold 2015 (giả định DM, kết luận), Arnott–Harvey–Markowitz (ví dụ + giao thức 7 điểm), Corwin–Schultz (tóm tắt + giới thiệu), Romano–Wolf / Giacomini–White / Harvey–Liu–Zhu (tóm tắt + giới thiệu + định nghĩa chính). **Purged/embargoed CV và CPCV chưa đọc từ nguồn gốc** (sách López de Prado 2018) — nội dung đánh dấu cần đối chiếu.
- Công thức DSR: SR dùng theo tần suất gốc (không annualize), kurtosis không trừ 3 — theo bài gốc; đã đối chiếu với bản báo cáo "online tools" (Bailey et al. 2015). Công thức N̂ từ tương quan trung bình là xấp xỉ của tác giả.
- Ngưỡng "PBO > 0.05 thì bác bỏ" là gợi ý của tác giả theo khung Neyman–Pearson, không phải chuẩn bắt buộc.
- Không có con số phí/thuế cụ thể cho VN/Úc trong file này — lấy từ phần lit review đặc thù thị trường; mọi số liệu phí ở đây là của các bài báo (thị trường Mỹ/Âu/Nhật, 5–10bp).
- Kiểm định SPA/RC giả định chuỗi loss differential dừng; với thay đổi cấu trúc mạnh ở VN (thay đổi quy định), nên báo cáo theo subperiod.
- Package dự kiến (chưa kiểm tra API): `arch` (SPA, StepM, MCS, bootstrap), `statsmodels` (HAC, multipletests), `jumpmodels`, `hmmlearn`; PBO tự cài đặt hoặc `pypbo`; R `MSGARCH`, `GAS`, `bidask`.
- Chưa đọc nhưng nên bổ sung: Lo (2002) "The Statistics of Sharpe Ratios" (SE Sharpe khi tự tương quan); Hansen, Lunde & Nason (2011) Model Confidence Set; Cederburg et al. (2020) full text; Abdi & Ranaldo (2017).
