# AU-C: beta cổ phiếu ASX theo mô hình Bayes phân tầng có forgetting — kế hoạch bản 2 (nháp, chưa khóa; §9 ưu tiên hơn §0–§8)

Viết 2026-11-30, trước khi tải dữ liệu từng cổ phiếu hay chạy mô hình nào cho AU-C. Các chỗ đánh dấu **[Thanh chọn]** cần quyết định trước khi phản biện và khóa.

## 0. Tóm tắt một đoạn

Mỗi cổ phiếu lớn trên ASX có một **beta**: cổ phiếu tăng/giảm bao nhiêu khi thị trường tăng/giảm 1%. Beta thay đổi theo thời gian và ước lượng từng mã riêng lẻ thì rất nhiễu. AU-C hỏi: nếu ước lượng **cùng lúc 20 mã** bằng mô hình Bayes **phân tầng** (mỗi mã có beta riêng nhưng được "kéo" về mức chung của nhóm) và **cập nhật mỗi ngày có quên dần dữ liệu cũ** (forgetting), thì beta có **dự báo tốt hơn** và **phòng hộ (hedge) tốt hơn** so với các cách giới thực hành vẫn dùng (hồi quy cuộn 1 năm, điều chỉnh Blume, co rút Vasicek) không?

Đây là phần mở rộng tự nhiên của AU-A (cùng ý tưởng forgetting, cùng hạ tầng) và gắn trực tiếp với Algorithm 6 của Menictas–Oates–Wand (2025) và prior Huang–Wand (2013). Novelty thật: thấp–vừa (2/5): đóng góp là so sánh cẩn thận, có đăng ký trước.

## 1. Câu hỏi và giả thuyết ghi trước

- **Q1 (gộp thông tin):** mô hình phân tầng có dự báo tốt hơn mô hình từng mã riêng lẻ không? Kỳ vọng: có, nhưng nhỏ, vì mỗi mã đã có nhiều năm dữ liệu ngày.
- **Q2 (forgetting):** quên dần có tốt hơn giữ mọi dữ liệu như nhau không? Kỳ vọng: có, vì beta thay đổi theo thời gian (khác với AU-A, nơi forgetting chủ yếu bù sai lệch của proxy).
- **Q3 (so với thực hành):** có tốt hơn hồi quy cuộn 252 ngày và co rút Vasicek không? Kỳ vọng: không chắc; co rút Vasicek là đối thủ mạnh.
- **Q4 (kinh tế, mô tả):** phòng hộ từng mã bằng STW theo beta ước lượng thì phương sai danh mục đã phòng hộ có nhỏ hơn không?

## 2. Dữ liệu

- **Danh sách mã [Thanh chọn]:**
  - (A, khuyên dùng) **20 mã vốn hóa lớn nhất ASX ngày 30/06/2015** (đầu giai đoạn dev), giữ đến khi bị hủy niêm yết hay sáp nhập (ngày đó bỏ khỏi mẫu, không thay mã). Chọn theo dữ liệu tại thời điểm đó nên không nhìn trước tương lai. Cần DatAnalysis (UTS) có vốn hóa lịch sử và mã đã hủy niêm yết.
  - (B) ASX20 hiện tại: dễ lấy nhưng có **survivorship bias** (chỉ gồm mã còn sống và đã lớn lên). Chỉ dùng làm kiểm tra phụ.
  - **Đã chọn A (2026-11-30).** Nguồn: DatAnalysis Advanced Search, phạm vi All Companies (gồm mã đã hủy niêm yết), Market Cap History = 20150630; file `data/raw/asx20/mcap_20150630.csv` (2.131 dòng, 2.057 có vốn hóa; giá × số cổ phiếu khớp vốn hóa trong 1% ở 30 mã đầu). **Quy tắc ghi trước:** xếp theo vốn hóa tại 30/06/2015; loại quỹ (ETF, quỹ niêm yết chéo: IVE, IVV, IRU, IEM, IJP, IJH); lấy 20 mã công ty đầu tiên. Mã đổi tên hay tái cấu trúc (WPL → WDS; Amcor Ltd → Amcor plc năm 2019) được nối thành một chuỗi nếu là cùng công ty; mã hủy niêm yết (WFD, 2018) bỏ khỏi mẫu từ ngày hủy, không thay mã. Mã dự phòng (IAG, ORG, RHC, VCX) chỉ dùng nếu một mã trong 20 không có dữ liệu giá đủ cho giai đoạn khởi động.
  - **20 mã:** CBA, WBC, ANZ, NAB, BHP, TLS, WES, CSL, WOW, WDS (WPL), MQG, RIO, SCG, WFD, QBE, AMP, TCL, SUN, BXB, AMC.
- **Giá:** giá đóng cửa ngày và **cổ tức** từng mã, để tính **tổng lợi suất** (không có cổ tức thì ngày giao dịch không hưởng quyền trông như lỗ). Nguồn chính **[Thanh chọn]**: DatAnalysis (UTS, như STW của AU-A) hoặc LSEG ở UEH. Yahoo dùng để đối chiếu.
- **Thị trường:** tổng lợi suất STW (đã có, sạch, từ AU-A), đóng cửa → đóng cửa.
- **Lợi suất:** log, đóng cửa → đóng cửa, có cổ tức. Ngày nghỉ ASX bỏ.
- **Giai đoạn:** khởi động 07/2012 – 06/2015; dev 07/2015 – 12/2023; holdout 01/2024 – 11/2026.
- **Holdout không hoàn toàn mù:** holdout STW của AU-A đã mở (đã biết thị trường chung 2024–2026). Chưa mô hình nào chấm beta từng mã trên giai đoạn này. Thêm một **kiểm tra tiến (forward test)** từ 12/2026 đến hết 02/2027: dữ liệu thật sự chưa ai thấy, ghi trước, chạy một lần.

## 3. Mô hình

Ký hiệu: r_it là lợi suất mã i ngày t, m_t là lợi suất STW cùng ngày.

**Mô hình chính (POOL-F):**

  r_it = α_i + β_i · m_t + ε_it,  ε_it ~ N(0, σ_i²)

  (α_i, β_i) ~ N(μ, Σ) — các mã có hệ số riêng nhưng cùng một "phân phối chung" (đây là phần "phân tầng")

  Σ ~ prior Huang–Wand (ν = 2: mọi độ lệch chuẩn có phân phối Half-t, tương quan đều Uniform(−1, 1)); μ ~ N(0, 10²·I); σ_i ~ Half-Cauchy.

- **Forgetting:** mỗi quan sát cũ k ngày được tính với trọng số λ^k (stabilized forgetting, như AU-A; prior không bị chiết khấu). λ chính = **0,995** (nửa đời khoảng 138 ngày, tương đương cửa sổ hiệu dụng khoảng 200 ngày, gần với cách thực hành dùng 1 năm). Chọn trước, không tinh chỉnh.
- **Biến động thay đổi:** lợi suất mỗi mã được chia cho độ lệch chuẩn EWMA (0,94) tính từ quá khứ của chính mã đó trước khi đưa vào mô hình (thay cho mô hình hóa biến động riêng). Beta được đổi về thang gốc khi dự báo.
- **Suy luận:**
  - Nếu biết Σ và σ_i: mọi thứ là Gauss, có **lời giải đóng** (kiểu Kalman) → dùng làm phép kiểm chứng.
  - Đầy đủ: **SMC kiểu Algorithm 6** (resample–move, Gibbs) với thống kê đủ có chiết khấu, **log-weight đã sửa** (thêm số hạng −y²/(2σ²) mà bản in bỏ sót), M = 2.000 hạt, khởi tạo bằng MCMC batch trên giai đoạn khởi động.

**Các mô hình so sánh:**

| Tên | Mô tả |
|---|---|
| POOL-S | Như POOL-F nhưng λ = 1 (không quên) |
| SEP-F | Từng mã riêng (không phân tầng), λ = 0,995 |
| OLS-252, OLS-126 | Hồi quy cuộn 252 / 126 ngày từng mã |
| BLUME | 0,67 · β_OLS-252 + 0,33 (cách điều chỉnh của Bloomberg) |
| VASICEK | Co rút β_OLS-252 về trung bình chéo, theo sai số chuẩn (Vasicek 1973) |
| EWMA-β | Hiệp phương sai / phương sai EWMA (0,97) |

## 4. Đánh giá

- **Dự báo chính (thước đo chính):** mỗi ngày t, dùng ước lượng đến hết ngày t để dự báo **phân phối của r_i,t+1 khi đã biết m_t+1** (dự báo có điều kiện: đo đúng chất lượng beta, không lẫn với việc đoán thị trường). Chấm bằng **log score có điều kiện**, trung bình qua các mã mỗi ngày.
- **Thước đo phụ:** sai số bình phương của r_i,t+1 − α̂ − β̂·m_t+1; độ ổn định beta (trung bình |β̂_t − β̂_{t−1}|).
- **Kiểm định ghi trước (DM trên chuỗi ngày của chênh lệch log score trung bình chéo, HAC, Holm trên 4 phép):**
  - D1 POOL-F vs SEP-F (Q1)
  - D2 POOL-F vs POOL-S (Q2)
  - D3 POOL-F vs OLS-252 (Q3)
  - D4 POOL-F vs VASICEK (Q3)
- **Kinh tế (mô tả):** mỗi tuần, phòng hộ từng mã bằng bán khống STW theo β̂; báo phương sai danh mục đã phòng hộ, turnover, chi phí (phí ASX như AU-A: 20/40/80 bps khứ hồi). Không tuyên bố lợi nhuận.
- **Mô phỏng trước dữ liệu thật:** 20 mã với beta thay đổi theo thời gian đã biết; kiểm tra SMC khớp lời giải đóng, đo lợi ích của phân tầng và forgetting khi biết sự thật.

## 5. Kiểm tra tính đúng (bắt buộc)

SMC khớp lời giải đóng khi Σ, σ_i cố định; log-weight đúng (so với tính trực tiếp); λ = 1 khớp MCMC batch; không look-ahead (đổi dữ liệu sau t không đổi dự báo tại t); danh sách mã chỉ dùng thông tin đến 30/06/2015.

## 6. Quy trình (như VN-C)

1. Thanh chọn các điểm **[Thanh chọn]**; tải dữ liệu đến hết 2023 trước (phần 2024+ tải riêng, không mở).
2. Phản biện kế hoạch (độc lập), sửa, khóa bằng mã băm.
3. Viết code, test, mô phỏng; chạy dev một lần.
4. Review, sửa, review lại.
5. Khóa holdout (tag, freeze); mở holdout khi Thanh yêu cầu; forward test sau 02/2027.

## 7. Cần học (cho Thanh)

Mô hình hỗn hợp / phân tầng (random effects) và co rút; prior Huang–Wand (đã có ghi chú ở `lit-review/notes/wand/foundations-short-notes.md` §9); Algorithm 6 (ghi chú `menictas-oates-wand-2025-online-smc.md`); beta và Vasicek 1973, Blume 1971.

## 8. Rủi ro

Dữ liệu từng mã có cổ tức cần xuất tay nhiều file; giấy phép DatAnalysis / LSEG; SMC với 40+ tham số (20 × (α, β) cộng Σ) có thể cần nhiều hạt hơn — nếu không ổn định, phương án dự phòng ghi trước là Gibbs có forgetting trên cửa sổ (không thuần online).

## 9. Bản 2: sửa sau phản biện vòng 1 (2026-12-01; ưu tiên hơn §0–§8)

Phản biện bằng mô phỏng (không dùng giá thật): 4 lỗi chặn, 6 điểm quan trọng. Các thay đổi:

1. **Bỏ α (chặn).** Mọi phương pháp dự báo với α = 0 (beta qua gốc). Mô hình chính không có α_i; bản có α_i chỉ là độ nhạy, không vào kiểm định. Lý do: trong mô phỏng, sai số ước lượng α lớn hơn mọi cải thiện của beta, và Blume/Vasicek vốn không có α.
2. **Thước đo chính chỉ đo beta (chặn).** L_i,t+1 = (r_i,t+1 − β̂_i,t·m_t+1)² / ŝ²_i,t, ŝ_i,t là độ lệch chuẩn EWMA(0,94) của r_i chỉ dùng quá khứ, **giống nhau cho mọi phương pháp**. Log score (mọi phương pháp dùng chung một quy tắc phương sai) là thước đo phụ.
3. **Tổng lợi suất phải gồm mọi phân phối (chặn).** Nguồn chính: chỉ số tổng lợi suất của nhà cung cấp (LSEG / Datastream RI). Nếu tự dựng từ giá chưa điều chỉnh thì phải cộng giá trị phần chia cổ phiếu công ty tách ra (giá đóng cửa đầu tiên của mã mới), capital return, và xử lý hợp nhất cổ phiếu. Danh sách sự kiện cần đối chiếu (chưa kiểm chứng, từ trí nhớ): BHP → South32 (05/2015), BHP → WDS (06/2022), NAB → CYBG (02/2016), WES → Coles (11/2018), WOW → Endeavour (06/2021), BXB → Recall (12/2013), AMC → Orora (12/2013); hoàn vốn kèm hợp nhất ở WES, MQG, SUN; Amcor Ltd → Amcor plc (2019). Mọi ngày |r| > 8% được đối chiếu với thông báo ASX và ghi vào trials.md **trước khi** chạy mô hình.
4. **Chuẩn hóa (chặn).** Dùng bình phương tối thiểu có trọng số: chia **cả** r_it và m_t cho cùng ŝ_i,t−1 (EWMA của phần dư, chỉ dùng quá khứ). Beta giữ đúng nghĩa; thống kê đủ Σλ^k·x x'/ŝ² vẫn liên hợp.
5. **Log-weight và khởi động.** Tăng log-weight = log p(y_t|θ) + (λ−1)·log L_{t−1}(θ), log L_{t−1} = Σ_i[−(n_eff,i/2)·log σ_i² − RSS^λ_i/(2σ_i²)] từ thống kê đủ đã chiết khấu (như `core/models/smc.py` của AU-A). MCMC khởi động nhắm đúng hậu nghiệm có chiết khấu. Khởi động bắt đầu 01/07/2013 (như AU-A).
6. **SMC.** Khoảng 87 tham số, mọi khối có bước Gibbs dạng đóng (β_i Normal; σ_i² Inverse-Gamma qua biến phụ; Σ Inverse-Wishart; biến phụ Inverse-Gamma). M = 2.000; resample khi ESS < M/2; mỗi lần di chuyển 5 vòng Gibbs; nếu ESS sau một ngày < M/10 thì chèn bước tempering. Huang–Wand ν = 2, A_β = 1; độ nhạy A_β ∈ {0,5; 2}. Chẩn đoán: ESS, số lần resample, so với Gibbs batch tại 4 thời điểm.
7. **Thêm đối thủ.** KF-RW: β_t = β_{t−1} + η, phương sai Q ước lượng trên khởi động rồi cố định (đây là đối thủ tự nhiên của forgetting). EB-F: co rút dạng đóng với cùng λ, τ² ước lượng bằng moment mỗi ngày (tách lợi ích "Bayes đầy đủ" khỏi "co rút"). VASICEK: tiên nghiệm = trung bình chéo của 20 β̂_OLS-252, τ² = max(var chéo − trung bình se², 0), trọng số τ²/(τ² + se_i²). BLUME ghi là "quy tắc 2/3–1/3 kiểu Bloomberg". EWMA-β: α = 0.
8. **Kiểm định và công suất.** Dev chỉ mang tính khám phá; kiểm định xác nhận (D1–D4, Holm) chạy **một lần trên holdout**. Thêm D5: POOL-F vs EB-F; D6: POOL-F vs KF-RW (Holm trên 6). Công suất mô phỏng (chỉ beta): D4 khoảng 0,5 trên dev, 0,25 trên holdout; D1 khoảng 0,1–0,35. Báo cáo kèm: tỉ trọng 1% ngày đóng góp lớn nhất, bỏ từng mã, theo năm, bỏ 03/2020. Không có ý nghĩa → "không có bằng chứng", kèm công suất.
9. **Phụ thuộc chéo.** DM trên trung bình chéo mỗi ngày (giữ). Không dùng kiểm định dấu hay nhị thức qua các mã. Ghi chú: STW chứa chính các mã này (khoảng 50% trọng số).
10. **Đuôi dày.** Độ nhạy ghi trước: winsorize phần dư chuẩn hóa ở ±4ŝ (chỉ dùng quá khứ); bản sai số Student-t chỉ mô tả.
11. **Phòng hộ.** β̂ tính đến đóng cửa thứ Năm, thực hiện ở đóng cửa thứ Sáu, giữ một tuần. Báo Var(r − β̂·m) theo tuần, trung bình đều qua các mã, tỉ lệ so với OLS-252; chi phí = |Δβ̂| × phí một chiều (10/20/40 bps), ghi riêng. Chỉ mô tả.
12. **Kiểm tra tiến** (12/2026–02/2027): chỉ để chứng minh pipeline chạy thật, không kiểm định.
13. **Dữ liệu:** kiểm tra vốn hóa DatAnalysis của mã niêm yết kép (BHP, RIO) là phần trên ASX; WFD rời sàn → mẫu còn 19 mã, ghi lại; cổ tức USD đổi theo tỷ giá ngày giao dịch không hưởng quyền, kiểm tra trùng lặp AUD/USD; độ nhạy dùng chỉ số tích lũy S&P/ASX 200 thay STW làm m.
14. **Holdout:** ghi thêm rằng Thanh có hiểu biết chung về tin doanh nghiệp 2024–2026.
15. **Định vị:** Vasicek (1973), Blume (1971), Karolyi (1992), Cosemans et al. (2016), Levi & Welch (2017) đã có co rút tĩnh hoặc empirical Bayes. Đóng góp bảo vệ được: so sánh chỉ-beta có đăng ký trước, cho thấy Bayes đầy đủ có hơn EB-F và Kalman không. Mô phỏng cho thấy lợi ích của phần phân tầng rất nhỏ (0,03–0,05%) với 20 mã và lịch sử dài, nên kết quả "không khác" là khả năng cao và được chấp nhận. Trích dẫn cần kiểm tra trước khi dùng: Brooks, Faff & McKenzie (1998), Jostova & Philipov (2005), Adrian & Franzoni (2009), Gamerman & Migon (1993).
