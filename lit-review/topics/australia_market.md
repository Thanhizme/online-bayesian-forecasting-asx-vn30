# Thị trường cổ phiếu Úc (ASX) — đặc thù cho dự án Bayes online / regime

> Phạm vi: dữ liệu NGÀY, chỉ số (S&P/ASX 200, All Ordinaries) và cổ phiếu vốn hóa lớn. Chỉ backtest/paper trading.
> Ngày truy cập nguồn web: 18/11/2026 (trừ khi ghi khác). Mục nào chưa kiểm chứng trực tiếp ghi **"chưa xác minh"**.
> Ghi chú từng paper: `lit-review/notes/australia/` (13 note). Tài liệu cần tải thủ công: `lit-review/manual_download/australia.md`.

---

## (a) Luật chơi & chi phí

| Hạng mục | Nội dung | Nguồn (ngày) |
|---|---|---|
| Phiên giao dịch cổ phiếu (giờ Sydney) | Pre-open 07:00–09:59:00 (±15s); **OSPA** (đấu giá mở cửa) từ 09:59:00, khớp liên tục từ 09:59:45 (±15s) đến 16:00; Pre-CSPA 16:00–16:10; **CSPA (đấu giá đóng cửa) 16:10–16:11** (bắt đầu ngẫu nhiên tới 30s); Post-close 16:11–16:21:30; Adjust 16:21:30–16:42 | ASX cash market trading hours (18/11/2026) |
| Mở cửa so le | **Bỏ từ 23/06/2025** (ASX Service Release 15). Trước đó mở theo 5 nhóm chữ cái (~10:00–10:09) → giá "open" lịch sử trước 06/2025 không đồng nhất giữa các mã | ASX notice 04/2025; ASX SR15 post-implementation report 11/2025; Motley Fool 23/06/2025 |
| Tỷ trọng đấu giá | Đấu giá ASX ≈ **24,3%** giá trị giao dịch (Q4/2025) → CSPA có thanh khoản sâu, phù hợp mô phỏng khớp "market-on-close" | ASIC Equity market data Q4/2025 |
| Bước giá | ≥ $2,00: **$0,01**; $0,10–<$2,00: **$0,005**; < $0,10: **$0,001** (rule 9.4.1) | ASIC Market Integrity Rules (Securities Markets) 2017, bản gốc F2017L01474 (chưa đối chiếu bản compilation mới nhất) |
| Biên độ giá cực đoan (ETR) | Giao dịch lệch khỏi giá tham chiếu quá ngưỡng (vd. >20% với giá ≥ 50 AUD; >25% với 20–49,99 AUD; >50% với 2–4,99 AUD) bị hủy; tạm dừng 2 phút | ASIC MIR 2017, rule 8.2.1, 8.2.2C |
| Thanh toán | **T+2** qua CHESS (quy ước hiện hành; chưa trích trang ASX trực tiếp). T+1 chỉ ≥ 12 tháng sau CHESS Release 2 | ASX Advisory Group communiqué 01/04/2026 |
| CHESS replacement | Release 1 (clearing) đã vận hành (tin 29/04/2026); **Release 2 (settlement & sub-register) mục tiêu 2029** | IT Brief Australia 29/04/2026; ASX Technical Committee 07/2026 |
| Đa sàn | Cboe Australia ≈ **18,5%** tổng giá trị giao dịch (Q4/2025) → khối lượng ASX-only trên Yahoo thiếu phần Cboe | ASIC Equity market data Q4/2025 |
| Spread niêm yết | Top-200 theo turnover (gia quyền turnover): **9,74 bps** (Q4/2025); **11,0 bps** (Q2/2026); tháng 07/08/09-2026: 11,20 / 10,94 / 11,90 bps. Toàn thị trường ≈ 18–21 bps. Effective spread top-200 ≈ 10,5 bps (Q4/2025) | ASIC Equity market data (Q4/2025, Q2/2026, Q3/2026) |
| Độ sâu giá tốt nhất | Top-200 ≈ $649k–$718k | ASIC Equity market data |
| Phí môi giới — CommSec | Online, thanh toán qua CDIA: ≤$1.000: $5; ≤$3.000: $10; ≤$10.000: $19,95; ≤$25.000: $29,95; **>$25.000: 0,12%**. Không CDIA: $29,95 (<$10k) / **0,31%** (≥$10k) | commsec.com.au/support/rates-and-fees (18/11/2026) |
| IBKR Australia | Tiered **0,08%** (≤ AUD 3 triệu/tháng), tối thiểu AUD 5; Fixed 0,08%, tối thiểu AUD 6 — **chưa xác minh** trực tiếp (trang IBKR chặn truy cập; số liệu qua kết quả tìm kiếm) | interactivebrokers.com.au |
| Stake / SelfWealth | Stake $3 tới $30.000, trên đó 0,01%; SelfWealth $9,50/lệnh — **chưa xác minh** trên trang chính thức | hellostake.com; peakifi.com (2026) |
| Chi phí thực thi tổ chức (học thuật) | Mua **0,34%**, bán **0,16%** (large caps, gồm price impact); quỹ small-cap khứ hồi ≈ **1,09%** | Comerton-Forde et al. (2005, 2006), qua Henker et al. (2011) |
| Bán khống | **Cấm naked short** (Corporations Act s1020B); covered short được phép nhưng phải khai báo giao dịch/vị thế; RG 196 phát hành 08/10/2018. (Trước đây ASX dùng "approved list" + tick rule — Ramiah et al. 2008) | ASIC RG 196; Hall & Wilcox; Clayton Utz |
| SPI 200 futures (ASX 24) | **A$25/điểm**; Mini SPI A$5/điểm; tick 1 điểm (= A$25, theo broker — chưa xác minh trên đặc tả ASX); giờ 09:50–16:30 và **17:10–07:00** (2nd Sun Mar–1st Sun Nov) / 17:10–08:00 (còn lại) → phiên đêm trùng phiên Mỹ | ASX index derivatives trading hours (18/11/2026) |
| Cổ tức & franking | Thuế công ty 30% (base-rate entity 25%); franking credit = cổ tức × 30/70; hoàn tiền nếu thuế suất cận biên < 30%; quy tắc **nắm giữ 45 ngày** (miễn cho cá nhân có tổng credit < $5.000) | ATO "You and your shares 2026" |
| Chỉ số | **XJO** (price; Yahoo `^AXJO`) vs **XJT** Gross Total Return (trước gọi Accumulation, XJOA): tái đầu tư cổ tức ngày ex-div, **không** gồm franking; S&P có phiên bản franking-adjusted (tax-exempt, super) từ 2014–2015 | ASX index page; Professional Planner (03/2015) |
| CGT (ghi chú) | Giảm 50% CGT cho cá nhân nắm giữ > 12 tháng (quy tắc ATO phổ biến — chưa trích trang ATO) | — |
| Năm tài chính | Kết thúc **30/06** (B/M thường xếp hạng vào tháng 6 — Henker et al. 2011); mùa báo cáo 2/8 và 8/2 | Henker et al. (2011) |

**Đặc điểm cấu trúc:**
- Tập trung ngành: Financials ≈ **28%** S&P/ASX 200 (05/2024, Motley Fool — nguồn thứ cấp), Materials lớn thứ hai (BHP, RIO, FMG); ASX 200 ≈ **79%** vốn hóa thị trường Úc (06/2026, Market Index — qua kết quả tìm kiếm). Số liệu tỷ trọng chính xác hiện hành: **chưa xác minh** (cần factsheet S&P DJI).
- Hàng hóa & Trung Quốc: ngành energy/materials tăng khi dầu tăng, 8/10 ngành còn lại ngược chiều (Ratti & Hasan 2013); quặng sắt là động lực chính của lãi suất & AUD (Hoang & Nguyen 2018, abstract); tương quan ngành Úc–Shanghai thay đổi theo thời gian và ngành (Gunay et al. 2021).
- AUD: đồng tiền nhạy rủi ro; tương quan với S&P 500 và với chỉ số giá hàng hóa **thay đổi theo thời gian** (≈ 0 giai đoạn 2017–2019) (Atkin et al. 2021, RBA).
- Lệch múi giờ: ASX đóng cửa trước khi Mỹ mở; **phần lớn thông tin ảnh hưởng cổ phiếu Úc đến khi ASX đóng cửa, chủ yếu từ Mỹ** (Mian & Adam 2000, abstract); hệ số S&P 500 (t−1) → ASX 200 (t) ≈ **0,23** (t ≈ 10) giai đoạn 2002–2012 (Allen et al. 2012); tương quan cùng ngày lịch ≈ 0 (−0,03) do lệch giờ.
- RBA: công bố lúc **14:30** (từ 2008; trước đó 9:30); cú sốc thắt chặt 100 bps (OIS) → ASX 200 −3% (He 2021).

---

## (b) Giả định phí/trượt giá đề xuất cho backtest

**1. Cổ phiếu ASX 200 large caps, lệnh ≥ $25k, broker kiểu CommSec (CDIA)/IBKR:**

| Thành phần | Mỗi chiều | Căn cứ |
|---|---|---|
| Hoa hồng | 10 bps | 0,08% (IBKR) – 0,12% (CommSec >$25k) |
| Nửa spread | 5–6 bps | quoted spread top-200 ≈ 10–12 bps (ASIC 2025–2026) |
| Trượt giá / impact (quy mô cá nhân, khớp ở đấu giá) | 5 bps | bảo thủ; độ sâu ~$650k ≫ quy mô lệnh |
| **Tổng** | **≈ 20 bps** | ⇒ **≈ 40 bps khứ hồi (kịch bản cơ sở)** |

- Độ nhạy: **20 bps** khứ hồi (lạc quan, mega caps BHP/CBA khớp CSPA) và **80 bps** khứ hồi (bi quan; > mức tổ chức 0,34% + 0,16% = 50 bps của Comerton-Forde et al.). Mã nhỏ trong ASX 200 (top 150–200): cộng thêm spread theo mã; nếu không có dữ liệu spread, dùng 60–100 bps khứ hồi.
- Mô hình trượt giá: chi phí = hoa hồng + ½·spread_i + k·σ_i·√(lệnh/ADV_i) (dạng square-root impact; k ≈ 0,1 là giả định, **chưa hiệu chỉnh cho Úc**). Với quy mô nghiên cứu, thành phần impact ≈ 0 → chủ yếu hoa hồng + spread.
- Lệnh nhỏ (<$5k): phí cố định CommSec ($10–19,95) chiếm 20–40+ bps mỗi chiều → backtest phải mô phỏng quy mô vốn thực tế.

**2. Thời điểm khớp lệnh (chống look-ahead):** tín hiệu dùng thông tin đến close t ⇒ khớp ở **open t+1 (OSPA)** hoặc **CSPA t+1**; tín hiệu dùng S&P 500 phiên đêm (đóng cửa ~06:00–07:00 Sydney) ⇒ chỉ khớp được ở **OSPA ngày đó**, không ở close hôm trước. Trước 23/06/2025, "open" là đấu giá so le → kiểm tra độ nhạy (bỏ 10 phút đầu không khả thi với dữ liệu ngày; ghi nhận như giới hạn).

**3. Short:** mặc định **không short cổ phiếu riêng lẻ** (cấm naked short, phí vay chứng khoán không quan sát được, rủi ro recall). Vị thế âm/hedge thị trường dùng **SPI 200 futures** (chi phí: ~1 tick = A$25 trên danh nghĩa ~A$200k ⇒ ≈ 1–2 bps + phí broker vài AUD/hợp đồng — **chưa xác minh** biểu phí cụ thể) hoặc ETF đảo chiều (chưa tra phí quản lý/tracking). Chiến lược long/flat trên chỉ số qua ETF (vd. ETF ASX 200) là lựa chọn đơn giản nhất cho paper trading.

**4. Lợi suất & benchmark:** dùng **total return** (tự dựng từ close + cổ tức; Yahoo adjusted dùng công thức c_t/(c_{t−1}−d_t) — Gow 2025); benchmark **XJT** (không phải XJO). Franking credits: báo cáo tách riêng như "giá trị thuế tùy nhà đầu tư" — không cộng vào lợi suất chính (giá trị ước lượng chưa xác minh).

**5. Giới hạn khác:** tạm ngừng giao dịch (trading halt) và hủy niêm yết → giữ lợi suất cuối/thu hồi thực tế, không xóa mã (Henker et al. 2011).

---

## (c) Tóm tắt literature

### Đã đọc kỹ (note riêng)
| # | Bài | Chủ đề | Thông điệp chính cho dự án |
|---|---|---|---|
| 1 | Henker, Henker & Huynh (2011) | Momentum, survivorship | Momentum Úc biến mất khi bỏ "perfect foresight"; 6/1/6 top-300 1993–2008 ≈ −0,75%/tháng; chi phí tổ chức 0,34%/0,16% |
| 2 | Tan & Cheng (2019) | Momentum ngành/thanh khoản | Momentum cổ phiếu yếu (0,72%/tháng), mất trong GFC, mạnh hơn sau GFC; momentum ngành ~12%/năm giải thích gần hết momentum cổ phiếu |
| 3 | Ramiah et al. (2008) | Contrarian ngày | "6,54%/ngày" = ảo ảnh vi cấu trúc → cảnh báo backtest dữ liệu ngày |
| 4 | He (2021, RBA RDP) | Chính sách tiền tệ | Sốc thắt chặt 100 bps → ASX 200 −3%; thay đổi lãi suất dự đoán được không có tác động |
| 5 | Atkin et al. (2021, RBA) | AUD | ToT +10% → AUD +5–7%; tương quan AUD–hàng hóa, AUD–S&P 500 thay đổi theo thời gian |
| 6 | Ratti & Hasan (2013) | Dầu & ngành | Energy/materials cùng chiều dầu, 8/10 ngành ngược chiều; gãy GFC 03/10/2008 |
| 7 | Gunay et al. (2021) | COVID, regime | Gãy volatility đồng loạt 18–21/02/2020; tương quan với Trung Quốc thay đổi theo ngành |
| 8 | Allen et al. (2012) | Lan tỏa US→AUS, MS-GARCH | β(S&P t−1) ≈ 0,23; regime biến động cao kéo dài 2007–2012 |
| 9 | Siliverstovs (2015) / Rapach et al. (2013) | Dự báo từ Mỹ (tháng) | R²_OS Úc −0,7% cả mẫu, +11% trong suy thoái Mỹ → phụ thuộc trạng thái |
| 10 | Bissoondoyal-Bheenick et al. (2023) | Markov switching, super funds | Volatility cổ phiếu dẫn dắt chuyển chiến lược của quỹ lớn |
| 11 | Choppala et al. (2016) | PMCMC, SV All Ords | φ ≈ 0,983; PF với 80–1.600 hạt khả thi trên ~3.500 ngày |
| 12 | Gellert & Schlögl (2021, UTS) | PF thích nghi nhanh | Liu–West + nhiễu tiến hóa phát hiện regime shift; chưa thử dữ liệu thật |
| 13 | Gow (2025) | Dữ liệu Yahoo | Công thức adjusted close không chuẩn; kiểm tra dữ liệu |
| — | Bissoondoyal-Bheenick, Brooks, Chi & Do (2018, AJM — chỉ abstract, không có note) | Lan tỏa US–China–AUS theo ngành | Nhân quả 2 chiều chỉ số; khác biệt theo ngành |

Chỉ đọc tóm tắt (paywalled, xem manual_download): Hurn & Pavlov (2003), Demir et al. (2004), Durand et al. (2006), Chiah et al. (2016), Brooks, Faff & McKenzie (1998), Dou et al. (2012), Mian & Adam (2000), Hoang & Nguyen (2018), Wen et al. (2023), Jurdi (2022).

### Điều đã biết
1. **Hiệu ứng cross-sectional ở Úc kém robust** hơn Mỹ: momentum phụ thuộc mạnh vào universe, survivorship, giai đoạn; tồn tại chủ yếu ở large/mid caps và ở cấp **ngành**; FF5 với HML không thừa (Chiah et al. 2016).
2. **Dự báo chuỗi thời gian khó**: hầu hết predictor kinh điển thất bại out-of-sample (Dou et al. 2012); lợi suất Mỹ trễ chỉ giúp trong suy thoái Mỹ (Siliverstovs 2015).
3. **Thông tin qua đêm từ Mỹ** là kênh lớn nhất ở tần suất ngày (Mian & Adam 2000; Allen et al. 2012) nhưng chủ yếu được hấp thụ ở giá mở cửa.
4. **Regime biến động** rõ rệt và bền (GFC 2007–2012, COVID 02/2020; φ_SV ≈ 0,98); gãy cấu trúc xác định được bằng Bai–Perron/M-ICSS ex-post.
5. **Hệ số liên kết thay đổi theo thời gian**: US–AUS, AUD–hàng hóa, Úc–Trung Quốc, dầu–ngành đều không ổn định.
6. **Kênh vĩ mô**: lãi suất RBA (phần bất ngờ), AUD/terms of trade, quặng sắt/Trung Quốc.

### Research gap
- Các nghiên cứu regime ở Úc gần như toàn bộ là **in-sample, offline** (MS-GARCH, MRSR, DCC, Bai–Perron); **chưa thấy** nghiên cứu dùng **Bayes online/SMC** (particle filter học tham số, Liu–West, SMC², BOCPD) cho ASX với **đánh giá dự báo out-of-sample + backtest có chi phí** (tìm kiếm 11/2026 không ra kết quả — kết luận "chưa thấy", không phải "không tồn tại").
- Hệ số lan tỏa Mỹ→Úc thường được ước lượng cố định hoặc cửa sổ trượt; **mô hình β_t ngẫu nhiên với cập nhật Bayes** và phân tách close→open vs open→close cho ASX chưa được khai thác.
- Phương pháp PF thích nghi của UTS (Gellert & Schlögl 2021) chưa được áp dụng cho dữ liệu thị trường thật.

---

## (d) Nguồn dữ liệu & rủi ro

| Nguồn | Dữ liệu | Độ tin cậy / rủi ro |
|---|---|---|
| yfinance (`.AX`, `^AXJO`, `^AORD`, `^GSPC`, `AUDUSD=X`) | OHLCV ngày | Miễn phí; **không có mã đã hủy niêm yết** (survivorship); `Adj Close` dùng công thức c_t/(c_{t−1}−d_t) (Gow 2025) và có lỗi điều chỉnh (yfinance có module "price repair"); `auto_adjust=True` mặc định từ v0.2.28; khối lượng chỉ ASX (thiếu Cboe ~18%); ticker bị tái sử dụng; giá open trước 06/2025 là đấu giá so le. Ticker chỉ số accumulation XJT trên Yahoo: **chưa xác minh** |
| Stooq | Chuỗi chỉ số/cổ phiếu ngày | Dự phòng chéo cho yfinance; mã ASX trên Stooq **chưa xác minh** |
| ASX website / Market Index | Danh sách thành phần hiện tại, thông báo thay đổi chỉ số (rebalance quý) | Không có lịch sử thành phần miễn phí đầy đủ → phải tự dựng từ thông báo S&P DJI hoặc dùng dữ liệu trả phí |
| RBA statistical tables | **F1** (lãi suất thị trường tiền tệ, ngày), **F2** (lợi suất trái phiếu chính phủ — dữ liệu ngày, phát hành hàng tuần), **f11.1** (tỷ giá ngày, TWI + song phương), **I2** (chỉ số giá hàng hóa, **tháng**) | Chính thức, miễn phí; có thể chậm phát hành (thông báo RBA); không có giá quặng sắt **ngày** miễn phí ở RBA |
| Giá quặng sắt ngày | SGX/DCE futures, Platts | Thường trả phí; nguồn miễn phí đáng tin **chưa xác minh** → proxy: cổ phiếu BHP/RIO/FMG, chỉ số Materials (XMJ), AUD |
| ASIC equity market data (quý) | Spread, độ sâu, thị phần | Chính thức; dùng cho giả định chi phí |
| SPI 200 futures | Giá ngày/đêm | Dữ liệu lịch sử miễn phí đáng tin **chưa xác minh**; thay thế: S&P 500 futures/ chỉ số Mỹ đóng cửa |
| CRIF/SIRCA (Refinitiv), Morningstar DatAnalysis, Datastream | Có mã hủy niêm yết, lịch sử thành phần, total return | Trả phí — kiểm tra quyền truy cập qua **UTS Library** |

**Rủi ro chính & cách giảm:** (1) survivorship → dùng chỉ số (XJO/XJT, ETF) cho đề tài cấp chỉ số, hoặc danh sách thành phần point-in-time; (2) căn chỉnh múi giờ → mọi biến Mỹ/hàng hóa dùng giá trị **ngày t−1** cho ASX ngày t; (3) ngày nghỉ khác nhau Úc/Mỹ → forward-fill có kiểm soát; (4) điều chỉnh cổ tức → tự tính total return.

---

## (e) Ý tưởng đề tài riêng cho Úc

### Ý tưởng 1 (Bayes online — ưu tiên số 1): Beta qua đêm thay đổi theo thời gian giữa S&P 500 và ASX 200
- **Câu hỏi:** Độ nhạy của ASX 200 với lợi suất S&P 500 phiên trước (β_t) thay đổi theo regime thế nào, và ước lượng online có cải thiện dự báo **open→close** (phần còn khai thác được sau khi giá mở cửa đã phản ánh tin Mỹ) so với hệ số cố định?
- **Mô hình:** r^{oc}_{AUS,t} = α_t + β_t r_{SPX,t−1} + γ_t r^{co}_{AUS,t} + δ_t ΔAUD_{t−1} + ε_t, σ_t theo SV; (α_t, β_t, γ_t) random walk. Ước lượng bằng Kalman (baseline Gauss) → particle filter học tham số (Liu–West / PF thích nghi Gellert–Schlögl / SMC²).
- **Tín hiệu:** vào/ra vị thế ETF ASX 200 hoặc SPI tại OSPA khi kỳ vọng hậu nghiệm open→close vượt chi phí khứ hồi (40 bps cơ sở) với xác suất hậu nghiệm > ngưỡng.
- **Baseline:** buy-and-hold XJT; OLS cố định; rolling OLS 250 ngày; EWMA.
- **Metric:** log predictive score, CRPS, R²_OS (Campbell–Thompson, Clark–West), Sharpe/Sortino sau phí, turnover, max drawdown; tách theo regime (suy thoái Mỹ, GFC, COVID).
- **Rủi ro:** hiệu ứng có thể đã nằm hết trong giá mở cửa (open→close ~ không dự báo được); dữ liệu open trước 06/2025 là đấu giá so le; ngày nghỉ lệch.
- **Novelty:** chưa thấy nghiên cứu Bayes online cho kênh qua đêm Mỹ→Úc; nối trực tiếp Mian & Adam (2000), Allen et al. (2012), Siliverstovs (2015).

### Ý tưởng 2 (Bayes online/regime): Phát hiện regime biến động online cho ASX 200 và điều chỉnh mức đầu tư (volatility targeting có điều kiện regime)
- **Câu hỏi:** Phát hiện regime biến động online (BOCPD hoặc PF cho Markov-switching SV) có phát hiện GFC/COVID sớm hơn và cho phân bổ rủi ro tốt hơn MS-GARCH offline/EWMA?
- **Mô hình:** SV với tham số thay đổi; Markov-switching SV qua particle filter (Carvalho & Lopes 2007; Bao, Chiarella & Kang 2012); BOCPD làm đối chứng.
- **Tín hiệu:** tỷ trọng ASX 200 = min(1, σ*/σ̂_t) hoặc theo xác suất regime cao.
- **Baseline:** EWMA vol-targeting, GARCH(1,1), MS-GARCH ước lượng cửa sổ mở rộng.
- **Metric:** độ trễ phát hiện so với ngày gãy tham chiếu (03/10/2008 — Ratti & Hasan; 18–21/02/2020 — Gunay et al.), log score dự báo phương sai (QLIKE), Sharpe/Calmar sau phí.
- **Rủi ro:** lợi ích vol-targeting có thể nhỏ với chỉ số; nhiều tham số; regime xác định ex-post.
- **Novelty:** đánh giá online (thời gian thực) thay vì in-sample như literature Úc hiện có.

### Ý tưởng 3: Độ nhạy ngành tài nguyên với hàng hóa/AUD/Trung Quốc thay đổi theo thời gian
- **Câu hỏi:** Hệ số của XMJ/BHP/RIO/FMG với AUD, chỉ số Trung Quốc (t−1), dầu (t−1) có biến động theo regime cung/cầu hàng hóa (Atkin et al. 2021) không; có dùng được để phân bổ giữa Materials và Financials?
- **Mô hình:** hồi quy hệ số thay đổi theo thời gian (Kalman/PF) + shrinkage prior vì đa cộng tuyến (AUD, S&P, hàng hóa cùng phản ánh risk sentiment).
- **Baseline:** hệ số cố định; tỷ trọng thị trường; momentum ngành đơn giản (Tan & Cheng 2019).
- **Rủi ro:** thiếu dữ liệu quặng sắt ngày miễn phí; dùng proxy làm giảm sức mạnh.

### Ý tưởng 4: Momentum ngành có điều kiện regime (so sánh Úc–Việt Nam)
- **Câu hỏi:** Momentum ngành ở Úc (mạnh ngoài khủng hoảng, mất trong GFC) có thể được "bật/tắt" bởi xác suất regime online? Kết quả có khác ở Việt Nam (thị trường mới nổi) không?
- **Mô hình:** chỉ số ngành S&P/ASX 200 (11 GICS) hoặc ETF ngành; tín hiệu momentum 3–12 tháng; trọng số theo xác suất regime từ Ý tưởng 2.
- **Baseline:** momentum ngành không điều kiện; equal-weight ngành; XJT.
- **Rủi ro:** ít ngành (11) → ít bậc tự do; turnover; cần lịch sử chỉ số ngành (dữ liệu Yahoo cho chỉ số ngành ASX: chưa xác minh).

### Ý tưởng 5 (phụ): Phản ứng quanh ngày họp RBA với tham số "nhảy"
- Cho phép process noise lớn hơn vào ngày công bố RBA (14:30) trong mô hình Ý tưởng 1/2; kiểm tra cải thiện dự báo. Hạn chế: không có dữ liệu OIS miễn phí để đo bất ngờ (He 2021).

**Khuyến nghị chọn đề tài cho Úc:** Ý tưởng 1 (chính) + Ý tưởng 2 (bổ trợ, dùng chung hạ tầng SMC). Cả hai chỉ cần dữ liệu chỉ số miễn phí (giảm rủi ro survivorship), có câu hỏi nghiên cứu rõ, baseline rõ, và khoảng trống được hỗ trợ bởi literature.

---

## (f) Giả định & ghi chú
- Mọi số chi phí là ước lượng tại 2025–2026; spread thay đổi theo thời gian — với backtest dài (2000–2026), spread đầu kỳ lớn hơn (ASIC: ~15 bps cho ASX 200 năm 2013, 13,3 bps năm 2015) → dùng chi phí theo thời kỳ hoặc kịch bản bi quan.
- Một số số liệu trong Henker et al. (2011) được giải mã thủ công từ PDF lỗi font — đối chiếu PDF gốc trước khi trích trong báo cáo.
- Nhiều bài kinh điển (Hurn & Pavlov 2003; Demir et al. 2004; Durand et al. 2006; Mian & Adam 2000; Rapach et al. 2013) chỉ đọc tóm tắt/qua trích dẫn thứ cấp — cần tải qua UTS Library (xem manual_download) trước khi viết báo cáo.
- Quy định (tick size, short selling) trích từ bản gốc 2017/2018; kiểm tra bản hiện hành trước khi công bố.
- Không giao dịch tiền thật; mọi chiến lược chỉ backtest/paper trading.
- Nguồn bên thứ ba (Motley Fool, peakifi, hellostake, Market Index) chỉ dùng cho thông tin phụ, đã ghi rõ.
