# Nhật ký thử nghiệm: Úc, phương pháp 1 (AU-A)

Bản đầy đủ, tự động và chỉ ghi thêm: `trials.jsonl` (mỗi lần chạy script là một dòng). File này tóm tắt từng **lần thử có chủ đích**, kể cả lần thất bại, để báo cáo cuối có thể nói đúng số cấu hình đã thử (tránh overfitting do thử nhiều).

| # | Ngày | Thử gì | Split | Kết quả chính | Quyết định |
|---|---|---|---|---|---|
| 1 | 2026-11-19 | AU-A bước 1–5. 8 mô hình: EWMA, HAR-OLS (mở rộng / cuộn 1000), GARCH-t, BayesHAR λ ∈ {1; 0,999; 0,998; 0,995}. Vol targeting band 5%, phí 20/40/80 bps | dev | Forgetting cải thiện log score khoảng +0,003 so với λ = 1 (đơn điệu theo λ). HAR turnover 7–9 lần/năm làm Sharpe thấp hơn EWMA và mua-giữ | Bước 6: kiểm định DM/MCS. Xử lý turnover là lần thử mới |
| — | 2026-11-19 | Sửa dữ liệu, không phải lần thử chiến lược: bỏ cổ tức trùng 30/09/2024 (Yahoo ghi 2 lần; trang SSGA chỉ có 1 lần); thêm đối chiếu NAV của SSGA; ghi hash dữ liệu | dev | Kết quả dev không đổi (lỗi nằm trong giai đoạn holdout) | Giữ |
| — | 2026-11-19 | Sửa dữ liệu: cổ tức theo bảng SSGA (sửa ex-date 29/09/2016 bị Yahoo ghi thành 30/09; số tiền 09/2018) | dev | Log score mọi mô hình giảm khoảng 0,0007; thứ hạng và kết luận không đổi | Giữ |
| — | 2026-11-19 | Sửa dữ liệu: bảng SSGA đủ 06/2014–09/2026; sửa ex-date 03/2020 (Yahoo 20/03, đúng là 30/03) | dev | Thay đổi ≤ 0,0005 log score; kết luận không đổi | Giữ |
| — | 2026-11-19 | Sửa dữ liệu: nguồn giá chính chuyển sang DatAnalysis (UTS); 2 kỳ cổ tức 2013 đã đối chiếu với DatAnalysis, khớp Yahoo | dev | QLIKE giảm khoảng 0,004 ở mọi mô hình; log score gần như không đổi; kết luận không đổi | Giữ. Chạy `--source yahoo` làm kiểm tra độ vững |
| 2 | 2026-11-19 | **Đăng ký trước khi chạy.** Thêm tín hiệu S&P 500 qua đêm (z = tổng lợi suất log ^GSPC của các phiên Mỹ từ ngày ASX trước đến D−1). 2 biến cố định: \|z\| và max(−z, 0). Thêm HAR-OLS+US và BayesHAR+US (λ ∈ {1; 0,999; 0,998; 0,995}); các mô hình cũ giữ nguyên. Giả thuyết: +US cải thiện log score và QLIKE so với bản không có US. Không thử dạng biến khác trong lần này | dev | **Giả thuyết được ủng hộ (chưa kiểm định):** +US tăng log score khoảng +0,008 (HAR-OLS 3,3829 → 3,3908) và giảm QLIKE khoảng 7% (0,484 → 0,450), lớn hơn hẳn lợi ích của forgetting. **Khi có US, forgetting không còn giúp:** λ = 1 và 0,999 tốt nhất; λ = 0,995 kém hơn (3,3898; QLIKE 0,460). Backtest: turnover tăng (8,6–9,9 lần/năm), Sharpe không cải thiện | Giữ biến US cho bước 6 (kiểm định DM). Ghi nhận tương tác US × forgetting như một phát hiện |
| — | 2026-11-19 | Sửa backtest, không phải lần thử mô hình: phần tiền mặt hưởng lãi theo **RBA Cash Rate Total Return Index** (bảng F1, FIRMMCTRI) thay cho 0%; Sharpe tính trên lợi suất **vượt lãi tiền mặt** | dev | Lãi tiền mặt trung bình khoảng 2,1%/năm; lợi suất các chiến lược tăng khoảng 0,1–0,15%/năm. Sharpe giờ là Sharpe vượt lãi nên mọi con số thấp hơn trước (mua-giữ 0,45; EWMA 0,42); thứ hạng không đổi | Giữ |
| 3 | 2026-11-19 | **Đăng ký trước khi chạy.** Thêm biến A-VIX: iv = log((trung vị 3 ngày gần nhất của ^AXVI / 100)² / 252), giá trị đóng cửa ngày t, biết trước quyết định. Nguồn Yahoo (không có nguồn chính thức miễn phí); trung vị 3 ngày để loại giá lỗi một ngày. Thêm HAR-OLS+US+IV và BayesHAR+US+IV (λ ∈ {1; 0,999; 0,998; 0,995}). Giả thuyết: +IV cải thiện log score và QLIKE so với +US. Không thử dạng biến A-VIX khác | dev | **Giả thuyết được ủng hộ (chưa kiểm định):** log score 3,3908 → 3,3951 (+0,004), QLIKE 0,450 → 0,432 (−4%). Forgetting vẫn không giúp khi có US+IV (λ = 0,995 kém nhất). Backtest: BayesHAR+US+IV turnover giảm còn khoảng 6,9 lần/năm, Sharpe vượt lãi khoảng 0,33, vẫn dưới EWMA (0,42) và mua-giữ (0,45). Trung vị 3 ngày khác giá gốc > 10% ở 303 ngày, nghĩa là bộ lọc làm A-VIX trễ khi thị trường biến động nhanh | Giữ cho bước 6. Ghi chú: dạng không lọc chưa thử |
| — | 2026-11-19 | Kiểm tra toàn bộ: thêm `australia/audit_data.py` (29/29 đạt); kiểm tra căn ngày US và A-VIX bằng tương quan (đúng); mở rộng test chống nhìn trước tương lai cho US/A-VIX; **purge** 2 quyết định cuối 2023 có kết quả rơi vào holdout; σ\* chỉ dùng lợi suất kết thúc trong warm-up | dev | Log score mọi mô hình giảm khoảng 0,001; khoảng cách và kết luận không đổi. Ghi nhận giới hạn: proxy lệch thấp khoảng 13% | Giữ. Hiệu chỉnh proxy là ứng viên cho lần thử 4 |
| 4 | 2026-11-19 | **Đăng ký trước khi chạy.** Hiệu chỉnh proxy: nhân phương sai dự báo của mọi mô hình dựa trên proxy (EWMA, HAR-OLS, BayesHAR, kể cả bản +US, +US+IV) với c_i = Σ y² / Σ proxy trên mọi ngày đã biết (cộng dồn từ đầu mẫu, chỉ quá khứ). GARCH không áp dụng. Giả thuyết: cover90 tiến gần 0,90 và log score tăng. **QLIKE không dùng** để so bản hiệu chỉnh với bản gốc (QLIKE đo khoảng cách tới proxy, vốn bị lệch). Không thử cách hiệu chỉnh khác (cửa sổ cuộn, trung vị…) | dev | **Giả thuyết được ủng hộ:** log score tăng +0,005 đến +0,0075 ở mọi mô hình dựa trên proxy; cover90 lên khoảng 0,90. **Phát hiện quan trọng:** sau khi hiệu chỉnh, lợi ích của forgetting **biến mất cả ở mô hình gốc** (λ = 1: 3,3895; λ = 0,995: 3,3897). Lợi ích +0,003 trước đây phần lớn đến từ việc forgetting làm dự báo rộng hơn, tức vô tình bù lệch proxy. Có US+IV thì λ = 1 tốt nhất (3,4016). HAR đã hiệu chỉnh vượt GARCH-t (3,3894 so với 3,3849). Backtest: Sharpe giảm nhẹ, turnover tăng (hệ số c thay đổi theo thời gian, nhảy mạnh sau COVID) | Giữ hiệu chỉnh cho mọi so sánh tiếp theo. Bước 6: kiểm định DM trên các bản +cal |
| DM | 2026-11-19 | **Phân tích, không phải lần thử mô hình. Đăng ký trước khi chạy.** Kiểm định Diebold–Mariano trên chênh lệch log score hằng ngày; HAC Newey–West, lag = ⌊4(T/100)^(2/9)⌋; hiệu chỉnh HLN; p hai phía theo t(T−1). 11 phép so sánh chốt trước (đều trên bản +cal, trừ H4 và GARCH): H1a–c: BayesHAR λ ∈ {0,999; 0,998; 0,995} vs λ = 1 (mô hình gốc); H1d–f: tương tự trên +US+IV; H2: λ=1+US vs λ=1; H3: λ=1+US+IV vs λ=1+US; H4: λ=1+US+IV+cal vs λ=1+US+IV (không cal); H5: λ=1+US+IV+cal vs GARCH-t; H6: λ=1+US+IV+cal vs EWMA+cal. Hiệu chỉnh Holm trên 11 phép. MCS (Hansen–Lunde–Nason, phương pháp R, mức 10%, block bootstrap 10.000 lần, block = 10 ngày) trên toàn bộ 31 mô hình với loss = −log score. **Dev đã dùng cho 4 lần thử, nên kết quả chỉ mang tính khám phá** *(Sửa sau khi chạy: MCS thực tế gồm 34 mô hình, không phải 31; lúc đăng ký đếm sót các bản +cal. Không thay đổi gì khác.)* | dev | Sau Holm (5%): **hiệu chỉnh** (p = 0,0003) và **HAR tốt nhất vs EWMA** (p = 0,009) có ý nghĩa. US (p thô 0,014; Holm 0,11), A-VIX (0,008; 0,07), HAR vs GARCH (0,013; 0,11): có ý nghĩa nếu xét riêng, **không** còn ý nghĩa sau hiệu chỉnh đa kiểm định. **Forgetting: không có bằng chứng** (mô hình gốc p ≈ 0,92; +US+IV nghiêng về kém hơn, p 0,12–0,22). MCS 90%: chỉ còn 5 mô hình +US+IV+cal (mọi λ) | Kết luận khám phá; chờ holdout |
| 5 | 2026-11-20 | **Đăng ký trước khi chạy.** Quy tắc giao dịch giảm turnover (chỉ lớp giao dịch, dự báo không đổi). R0: hằng ngày, band 5% (gốc); R1: làm mượt variance bằng EWMA α = 0,2; R2: band 10%; R3: chỉ đổi tỉ trọng mỗi 5 quyết định. Áp cho mọi mô hình, phí 20/40/80 bps. **Quy tắc chính** = quy tắc có Sharpe trung bình cao nhất (40 bps) trên 5 mô hình MCS ở dev; holdout vẫn báo cáo cả 4 | dev | Trung bình trên 5 mô hình MCS (40 bps): R0 Sharpe 0,29 / turnover 8,2; R1 0,38 / 1,6; R2 0,35 / 5,7; **R3 0,41 / 2,9**, nên **chọn R3**. BayesHAR λ=1+US+IV+cal với R3: Sharpe 0,42, turnover 2,8. Để tham khảo: mua-giữ 0,46; GARCH-t với R1 0,47; EWMA 0,42–0,44 | R3 là quy tắc chính cho holdout |
| 6 | 2026-11-20 | **Đăng ký trước khi chạy.** Tầng SMC (IBIS, resample–move) cho HAR+US+IV. x = zᵀβ + σε. **SMC-N:** ε Normal, prior giống BayesHAR (β\|σ² ~ N(0, 100σ²I), σ² ~ IG(2,1)); dùng để **kiểm chứng** với lời giải đóng. **SMC-t:** ε ~ t_ν (thang σ), thêm prior ν − 2 ~ Gamma(shape 2, scale 10). Forgetting: log-weight tăng thêm = log p(x_n\|θ) + (λ − 1)·S_{n−1}(θ), S_n = λS_{n−1} + log p(x_n\|θ); prior không chiết khấu. N = 1000 hạt, resample hệ thống khi ESS < N/2, 5 bước random-walk Metropolis (đề xuất 2,38²/d × hiệp phương sai có trọng số), seed cố định. Mô hình: SMC-N và SMC-t, λ ∈ {1; 0,995}, đều +cal. **Kiểm chứng (phải đạt):** SMC-N λ=1 so với BayesHAR λ=1+US+IV+cal: trung bình \|Δ log score\| < 0,001. **Giả thuyết:** SMC-t tốt hơn SMC-N cùng λ. Chẩn đoán đã xem trước trên 2013–2023: sai số gần Normal (độ nhọn dư 0,25, đuôi phải hơi dày), nên kỳ vọng mức cải thiện nhỏ. Chẩn đoán riêng (không phải mô hình): SMC-N với lỗi log-weight của Menictas–Oates–Wand (bỏ số hạng −x²/2σ²) để đo ESS sụp. **Sai lệch so với kế hoạch (ghi trước khi chạy bộ chính):** với N = 1.000, kiểm chứng SMC-N λ=1 có trung bình \|Δ log score\| = 0,00156 (seed 12345) và 0,00133 (seed 777), **chưa đạt** ngưỡng 0,001 đã đăng ký; chênh lệch trung bình chỉ khoảng 0,00001–0,00006 (không lệch hệ thống). Với N = 4.000: 0,00061, giảm khoảng một nửa, đúng như nhiễu Monte Carlo (∝ 1/√N), nên **đạt**. Bộ chính dùng **N = 4.000** (tham số độ chính xác, không chọn theo kết quả dự báo) | dev | **Kiểm chứng đạt:** SMC-N λ=1 vs công thức đóng: \|Δ\| trung bình 0,00058 < 0,001; chênh lệch trung bình 0,00002 (p = 0,34). **Giả thuyết Student-t KHÔNG được ủng hộ:** SMC-t vs SMC-N: −0,00015 (λ=1, p = 0,52) và −0,00023 (λ=0,995, p = 0,65). ν hậu nghiệm lớn, đúng như chẩn đoán: sai số gần Normal. Chẩn đoán SMC: λ=1: 61 lần resample–move/2.637 bước; λ=0,995: 147–151 lần (forgetting làm ESS giảm nhanh hơn khoảng 2,5 lần); ESS trung bình khoảng 74–75% N; tỉ lệ chấp nhận MH khoảng 0,26. Lỗi log-weight của bài Wand (chạy trên warm-up, `smc_logweight_check.py`): ESS sụp về 1, resample ở 335/484 bước, σ hậu nghiệm 0,18 so với đúng 0,79 | Tầng (c) cho kết quả null về dự báo; giữ làm đóng góp phương pháp |

Ghi chú: dòng thứ 2 trong `trials.jsonl` (2026-11-19) là lần chạy lại sau khi đổi cấu trúc thư mục, không phải lần thử mới; kết quả trùng khớp hoàn toàn với lần 1.

## Kế hoạch holdout (đăng ký trước khi mở; 2026-11-21)

**Thiết kế chốt:** toàn bộ 38 mô hình trong `run.py` hiện tại (gồm 4 mô hình SMC, N = 4.000, seed 12345), dữ liệu như lần chạy dev cuối, quy tắc giao dịch chính **R3**, phí 40 bps khứ hồi. Không thay đổi gì sau khi mở.

**Lệnh chạy (một lần):**
1. `python australia/method1_bayes_forgetting/run.py --unseal-holdout`
2. `python australia/method1_bayes_forgetting/significance.py --split holdout --unseal-holdout`

**Phép kiểm định xác nhận** (Diebold–Mariano trên log score, HAC Newey–West, HLN, **Holm trên 6 phép**). Mô hình chính là BEST = BayesHAR λ=1 +US+IV+cal:
- C1: λ=0,995+US+IV+cal vs BEST (forgetting)
- C2: BEST vs λ=1+cal (US + A-VIX cùng lúc)
- C3: BEST vs λ=1+US+IV (hiệu chỉnh)
- C4: BEST vs GARCH(1,1)-t
- C5: BEST vs EWMA(0,94)+cal
- C6: SMC-t λ=1 vs SMC-N λ=1 (Student-t)

**Kèm theo:** MCS 90% trên mọi mô hình. Giao dịch theo R3: Sharpe vượt lãi của BEST, GARCH-t, EWMA, SMC-t so với mua-giữ, kèm khoảng tin cậy 90% bằng stationary bootstrap (block 20, 5.000 lần), chỉ để mô tả.

**Kỳ vọng ghi trước (dựa trên dev):** C1, C6 không khác biệt; C2, C3, C5 có lợi cho BEST; C4 không chắc. Holdout chỉ có khoảng 731 ngày (khoảng 2,9 năm), nên **độ mạnh kiểm định thấp**: không bác bỏ không có nghĩa là bằng nhau.

### Bổ sung sau phản biện độc lập (2026-11-21, trước khi mở holdout)

Một lượt phản biện độc lập đã rà toàn bộ code và dữ liệu, kết luận "an toàn để mở sau vài sửa nhỏ". Đã sửa:
- **F2:** `run.py` khi chạy holdout trước đây tự chọn lại quy tắc giao dịch trên dữ liệu holdout và in nhãn "pre-registered". Nay cố định **R3** khi chạy holdout; bảng in ra là R3.
- **F3:** phân tích holdout dừng ngay nếu có log score NaN (mọi phép so sánh phải cùng T).
- **F4, F5:** tín hiệu Mỹ và lãi tiền mặt trả NaN thay vì 0 khi dữ liệu cache kết thúc sớm; `clean()` chạy được với mẫu bị cắt ngắn. Đã kiểm tra: không thay đổi giá trị nào trên dữ liệu hiện tại.
- **F6 (công khai):** trước đây `audit_data.py` đã tính trên **cả mẫu gồm 2024–2026** các thống kê mô tả sau: tỉ lệ y²/proxy, tương quan căn ngày của tín hiệu Mỹ và A-VIX. Docstring của `au_vix.py` cũng có liệt kê giá lỗi A-VIX năm 2024. Đây là thống kê mô tả dữ liệu, không phải điểm dự báo hay lợi nhuận, nhưng vẫn là "nhìn" vào holdout nên ghi lại. Từ nay `audit_data.py` chỉ dùng dữ liệu ≤ 2023. Con số "proxy lệch khoảng 13%" dùng để đặt lần thử 4 được tính trên cả mẫu; trên dev, mean(y²)/mean(proxy) = **1,173**.
- **F7:** sửa tài liệu (xem README).

**Ghi nhận, không sửa trước holdout:**
- **F8:** backtest giả định tỉ trọng không đổi giữa các lần cân bằng (bỏ qua trượt tỉ trọng), khoảng 0,1%/năm chi phí chưa tính, hơi có lợi cho chiến lược so với mua-giữ.
- **F9:** C1 và C2 so sánh hai mô hình lồng nhau ước lượng trên cửa sổ mở rộng, nên kiểm định DM có xu hướng **bảo thủ**; không bác bỏ lại càng không có nghĩa là bằng nhau.
- **So sánh giao dịch:** mốc so sánh EWMA trong bảng giao dịch là **EWMA(0,94) không hiệu chỉnh** (mốc chuẩn của ngành); C5 dùng EWMA+cal cho log score.

**Độ mạnh kiểm định ước tính** (người phản biện tính từ hiệu ứng và phương sai trên dev, T = 731; lạc quan vì BEST là mô hình thắng trên dev):

| | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---|---|---|---|---|---|
| Độ mạnh ở mức 5% | 0,15 | 0,50 | 0,70 | 0,30 | 0,50 | 0,07 |
| Độ mạnh ở mức chặt nhất của Holm (α/6) | 0,04 | 0,25 | 0,44 | 0,11 | 0,25 | 0,01 |

**Phân tích phụ, chỉ mô tả (đăng ký thêm trước khi mở):**
1. Với mỗi C1–C6: DM sau khi bỏ 5 ngày có |chênh lệch| lớn nhất. Trên dev, vài ngày cực đoan chi phối C4 và C5; holdout có cú sốc thuế quan 04/2025.
2. Chênh lệch log score trung bình theo từng năm.
3. MCS khi bỏ các mô hình SMC-N, vì chúng là bản sao Monte Carlo của BayesHAR.
4. **Kiểm tra tái lập:** các dòng dev trong lần chạy holdout phải trùng file dev đã lưu (chênh lệch tương đối của var ≈ 0).
5. QLIKE trong bảng của `run.py` đo khoảng cách tới proxy bị lệch, nên **không** dùng làm bằng chứng.

### Đóng băng trước khi mở holdout (commit + tag `pre-holdout-au-a`)

Code, tài liệu và kế hoạch trên được commit trên máy và gắn tag `pre-holdout-au-a` **trước khi** mở holdout. Mã commit được ghi tự động vào `trials.jsonl` ở lần chạy holdout (trường `git_commit`). SHA-256 (16 ký tự đầu) của các file không lưu trong git:

- `australia/method1_bayes_forgetting/results/au_a_forecasts_dev_daily.csv`: `89d8cd4cb32255e8`
- `data/raw/STW_datanalysis_daily_unadjusted.csv`: `5a33679cad2ad7c1`
- `data/raw/STW_AX.csv`: `ec3c7054e7accab4`
- `data/raw/GSPC.csv`: `0d055c082ce72779`
- `data/raw/AXVI.csv`: `b57f9579b22e61e4`
- `data/raw/RBA_F1.csv`: `82c1af742ce1e1cb`
- `data/raw/STW_nav.xlsx`: `c67273e9c343b5ab`

Holdout (2024-01-01 → nay): **đã mở một lần**, ngày 2026-11-21, từ code ở commit `63ed87b` (tag `pre-holdout-au-a`). Kết quả ở mục dưới.

## Kết quả holdout (mở một lần, 2026-11-21)

**Kiểm tra trước khi đọc kết quả:**
- `git diff pre-holdout-au-a` không có thay đổi code nào, chỉ có 2 dòng được nối vào `trials.jsonl`, cả hai ghi `git_commit` 63ed87b.
- 7 hash dữ liệu khớp danh sách đóng băng.
- Các dòng dev trong lần chạy holdout trùng file dev đã lưu: 81.814 dòng, chênh lệch tương đối của var tối đa 0.

**Mẫu holdout:** 731 quyết định, 2024-01-02 → 2026-11-17. Quyết định cuối có kỳ nắm giữ kết thúc 2026-11-19, đúng ngày cuối của dữ liệu. Hai quyết định 28 và 29/12/2023 có kết quả rơi vào 2024 nên không thuộc mẫu nào (purge). Độ trễ Newey–West = 6.

**Kiểm định xác nhận** (d = log score A − B; Holm trên 6 phép):

| | So sánh | Chênh lệch TB | p | p (Holm) | Kỳ vọng ghi trước | Kết quả |
|---|---|---|---|---|---|---|
| C1 | λ=0,995 vs BEST (forgetting) | −0,00055 | 0,867 | 1,000 | không khác | không khác ✓ |
| C2 | BEST vs λ=1+cal (US + A-VIX) | +0,00656 | 0,188 | 0,563 | BEST tốt hơn | cùng chiều, **không có ý nghĩa** |
| C3 | BEST vs λ=1+US+IV (hiệu chỉnh) | +0,01310 | 0,00007 | **0,0004** | BEST tốt hơn | **BEST tốt hơn** ✓ |
| C4 | BEST vs GARCH(1,1)-t | +0,00361 | 0,723 | 1,000 | không chắc | không khác |
| C5 | BEST vs EWMA(0,94)+cal | +0,05526 | 0,100 | 0,479 | BEST tốt hơn | cùng chiều, **không có ý nghĩa** |
| C6 | SMC-t vs SMC-N (λ=1) | −0,00044 | 0,096 | 0,479 | không khác | không khác ✓ (chiều nghiêng về Normal) |

**Phân tích phụ (mô tả):**

| | Bỏ 5 ngày lớn nhất: TB | p | TB 2024 | TB 2025 | TB 2026 |
|---|---|---|---|---|---|
| C1 | −0,00164 | 0,580 | +0,00590 | −0,00742 | −0,00009 |
| C2 | +0,00354 | 0,321 | −0,00161 | +0,01792 | +0,00300 |
| C3 | +0,01085 | 0,0003 | +0,01949 | +0,00818 | +0,01141 |
| C4 | +0,00026 | 0,978 | −0,01170 | +0,02743 | −0,00592 |
| C5 | +0,03069 | 0,059 | −0,00895 | +0,15847 | +0,01149 |
| C6 | −0,00016 | 0,414 | −0,00094 | −0,00026 | −0,00005 |

- MCS 90% (38 mô hình): 33 mô hình ở lại. Bị loại có 4 bản +US+IV không hiệu chỉnh (λ = 1; 0,999; 0,998 và HAR-OLS) và BayesHAR λ=0,998+US. Bỏ SMC-N thì kết quả tương tự.
- Mô hình đứng đầu theo log score là HAR-OLS+US+cal (3,5174). BEST đạt 3,5141 và độ phủ khoảng 90% là 0,9015.

**Giao dịch** (R3, 40 bps khứ hồi, Sharpe vượt lãi tiền mặt RBA; chỉ mô tả):

| | Sharpe | Lợi nhuận/năm | Biến động/năm | Sụt giảm tối đa | Sharpe − mua-giữ [CI 90%] |
|---|---|---|---|---|---|
| BEST | 0,224 | 6,25% | 11,8% | −15,2% | −0,169 [−0,305; −0,035] |
| SMC-t λ=1 | 0,224 | 6,25% | 11,8% | −15,2% | −0,169 [−0,305; −0,035] |
| EWMA(0,94) | 0,152 | 5,32% | 11,2% | −14,8% | −0,240 [−0,490; −0,020] |
| GARCH(1,1)-t | 0,086 | 4,54% | 11,2% | −15,3% | −0,307 [−0,563; −0,072] |
| Mua-giữ STW | 0,393 | 8,74% | 13,0% | −15,6% | — |

Bảng "Trial 5" trong log của `run.py` là Sharpe trung bình của 5 mô hình nằm trong MCS dev ở lần chạy 34 mô hình, tức đúng tập đã dùng để chọn quy tắc. Trên holdout, thứ hạng **không lặp lại** kết quả dev:

| R1 | R2 | R3 | R0 |
|---|---|---|---|
| 0,245 | 0,239 | 0,217 | 0,200 |

R3 chỉ đứng thứ 3/4. Bảng này **chỉ mô tả**; quy tắc chính vẫn là R3 theo đăng ký, không chọn lại.

**Phản biện vòng 1** (phản biện độc lập, chỉ đọc). Người phản biện tự tính lại C1–C6, MCS (arch 8.0.0, lệch 0) và mọi Sharpe: tất cả trùng khớp. Không thấy nhìn trước tương lai và không thấy lỗi code. Các lưu ý về diễn giải (loại (a), đã đưa vào README mục 7i):
- **C5:** riêng quyết định ngày 03/04/2025 (lợi suất từ giá mở cửa 04/04 đến giá mở cửa 07/04 là −7,15%, cú sốc thuế quan) đóng góp khoảng 52% chênh lệch trung bình; cả tháng 04/2025 chiếm khoảng 72%.
  - Bỏ những ngày có d **dương** lớn nhất (có lợi nhất cho BEST): bỏ 1 ngày p = 0,072; bỏ 3 ngày 0,13; bỏ 10 ngày 0,40. Bỏ cả tháng 04/2025: 0,245 (T = 712).
  - Nếu bỏ theo |d| lớn nhất thì p lần lượt là 0,072, 0,082 và 0,134.
  - Con số "bỏ 5 ngày |d| lớn nhất" (p = 0,059) thấp hơn vì phép cắt đó loại cả 3 ngày âm lớn, nên **không** được dùng làm bằng chứng độ vững.
  - C4 cũng vậy: bỏ 04/2025 thì chiều đảo sang GARCH (−0,0075; p = 0,38).
- **Giao dịch:** khoảng 56% chênh lệch lợi nhuận so với mua-giữ đến từ 04/2025. BEST giữ tỉ trọng 1,0 suốt cú sập, tính đến quyết định 04/04/2025 (R3 chỉ đổi tỉ trọng mỗi 5 quyết định). Sau đó tỉ trọng giảm còn 0,48 (quyết định 07–11/04), rồi 0,64 (14–22/04), 0,84 (23–30/04), và trở lại 1,0 từ 01/05. Chẳng hạn, ngày hồi +6,57% (quyết định 08/04) chỉ được hưởng khoảng một nửa. Bỏ 04–05/2025 thì chênh lệch Sharpe còn −0,095. F8 (bỏ qua trượt tỉ trọng) có lợi cho chiến lược, nên chênh lệch thật có thể còn lớn hơn một chút.
- **MCS** giữ 33/38 mô hình, kể cả EWMA, nên ở trong MCS **không** có nghĩa là chính xác như nhau.
  - Holdout không ủng hộ việc A-VIX có giá trị thêm: BEST − λ=1+US+cal = −0,003, và C2 không có ý nghĩa.
- **C1** không bác bỏ khi độ mạnh chỉ khoảng 0,15, nên đọc là "không có bằng chứng", không phải "không có tác dụng".
- **SMC:** ESS nhỏ nhất khoảng 22/4.000 (SMC-N) và 23/4.000 (SMC-t). Con số này tính trên **toàn bộ 3.368 bước cập nhật** từ đầu mẫu, không riêng holdout. ESS trung bình khoảng 0,75N. Khi ESS tụt thấp, bước resample–move được kích hoạt: 68 lần với λ=1, 182–186 lần với λ=0,995. Nguồn: `au_a_smc_diagnostics_holdout.csv`.

**Phản biện vòng 2** (phản biện độc lập mới, chỉ đọc) soát lại mọi con số trong tài liệu: tất cả đúng, trừ dải tỉ trọng "0,48–0,77" (đã sửa thành 0,48 / 0,64 / 0,84 ở trên). Lượt này cũng xác nhận mua-giữ và chiến lược dùng cùng khoảng ngày, cùng chuỗi lãi tiền mặt và cùng phí, và không chiến lược nào thắng mua-giữ ở bất kỳ quy tắc hay mức phí nào. Các câu diễn giải quá rộng trong README 7i đã được sửa theo góp ý:
- kết luận về forgetting chỉ áp dụng cho phép kiểm định λ=0,995;
- cơ chế lỡ nhịp hồi là của một giai đoạn, không khái quát;
- "SMC-N" thay cho "SMC";
- định nghĩa phép cắt ngày đã nêu rõ.
**Phản biện vòng 3** (phản biện độc lập mới) xác nhận mọi số liệu sửa ở vòng 2 và xác nhận mọi mục trong kế hoạch holdout và phần bổ sung (1–5) đều đã được báo cáo. Có 2 lỗi lớn và vài dòng lỗi thời, đã sửa:
- bảng forgetting bên dưới trước đây chỉ có 2/6 họ mô hình;
- câu về dev quá rộng: chỉ HAR cơ bản mới được lợi từ forgetting trước khi hiệu chỉnh;
- các dòng lỗi thời trong README đã cập nhật.

**Forgetting theo từng họ mô hình trên holdout** (chênh lệch log score trung bình so với λ=1 cùng họ; p chưa hiệu chỉnh; **chỉ mô tả**, ngoài C1):

| Họ mô hình | λ=0,999 | λ=0,998 | λ=0,995 |
|---|---|---|---|
| cơ bản +cal | −0,0011 (0,13) | −0,0021 (0,14) | −0,0036 (0,16) |
| +US+cal | −0,0016 (0,015) | −0,0031 (0,021) | −0,0060 (0,052) |
| +US+IV+cal | +0,0011 (0,44) | +0,0007 (0,74) | −0,00055 (0,87) = C1 |
| cơ bản, chưa cal | +0,0003 | −0,0002 | −0,0020 |
| +US, chưa cal | −0,0006 | −0,0017 | −0,0046 |
| +US+IV, chưa cal | **+0,0045 (0,004)** | **+0,0056 (0,012)** | +0,0059 (0,094) |

- Trong các mô hình đã hiệu chỉnh, 7/9 ước lượng điểm là âm, tức forgetting hơi kém hơn, có chỗ tới −0,006.
- Với họ +US+IV, forgetting có ích khi chưa hiệu chỉnh nhưng mất tác dụng sau hiệu chỉnh (+0,0011, p = 0,44). Điều này khớp với cơ chế "forgetting chỉ bù độ lệch của proxy" thấy trên dev (README 7e). Đây là quan sát mô tả, p chưa hiệu chỉnh.
- Thêm cho đủ: SMC-t so với SMC-N ở λ=0,995 cho chênh lệch +0,0002 (p = 0,67). C6 chỉ kiểm định λ=1.

**Phản biện vòng 4 (cuối cùng):** xác nhận đủ 18 ô của bảng forgetting, câu về dev, SMC-t so với SMC-N ở λ=0,995, và 3 trích dẫn. Chỉ còn 3 sửa nhỏ trong tài liệu, đã sửa: thống nhất con số "khoảng 56%" và 2 dòng lỗi thời trong README. Kết luận của người phản biện: không còn vấn đề đáng kể. Qua 4 vòng không tìm thấy lỗi code nào; code và kết quả holdout giữ nguyên như lúc chạy.
