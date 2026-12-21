# Úc, phương pháp 1 (AU-A): dự báo volatility Bayes có forgetting

Hướng dẫn đọc code, bước 1–5.

Tài liệu này giải thích code của chiến lược AU-A. Đọc theo thứ tự các mục.

## 1. Chiến lược làm gì (nói bằng lời thường)

1. Mỗi tối, dự báo **độ biến động** (variance) của lợi suất ngày mai của STW (ETF theo ASX 200).
2. Dự báo bằng mô hình kiểu **HAR**: biến động ngày mai phụ thuộc biến động hôm nay, hôm qua, trung bình tuần và trung bình tháng.
3. Phiên bản Bayes cập nhật hệ số **mỗi ngày** và **quên dần** dữ liệu cũ với hệ số λ. Nó cho ra **cả một phân phối dự báo**, không chỉ một con số.
4. **Giao dịch (volatility targeting):** tỉ trọng STW = min(1, σ\* / σ̂). Biến động dự báo cao thì giữ ít, thấp thì giữ nhiều. Phần còn lại để tiền mặt.
5. So sánh với: EWMA, HAR (OLS), GARCH(1,1)-t và mua-giữ STW.

## 2. Dòng thời gian (quan trọng nhất: không nhìn trước tương lai)

```
 open_t ... close_t | tối ngày t: QUYẾT ĐỊNH | open_{t+1}: GIAO DỊCH ......... open_{t+2}
                                            |<------ giữ vị thế: y_{t+1} ------>|
```

- **y_t** = log(open_{t+1} / open_t) là lợi suất open-to-open của ngày t (cộng cổ tức vào ngày giao dịch không hưởng quyền).
- Tối ngày t ta biết OHLC của ngày t. Nhưng **chưa biết** y_t, vì y_t cần giá mở cửa ngày mai.
- Vị thế quyết định tối ngày t được mua ở open_{t+1} và hưởng **y_{t+1}**. Vì vậy mọi mô hình dự báo y_{t+1}.

Mô hình không bao giờ nhận cả bảng dữ liệu. Ở mỗi ngày quyết định, nó chỉ nhận một `InfoSet` chứa những gì đã biết tối hôm đó ([base.py](../../core/models/base.py)). Test [test_no_lookahead.py](../../tests/test_no_lookahead.py) thay đổi ngẫu nhiên toàn bộ giá sau ngày k, rồi kiểm tra rằng mọi dự báo đến ngày k **không đổi một chữ số nào**.

## 3. Đọc code theo thứ tự

| # | File | Nội dung | Kiến thức cần |
|---|---|---|---|
| 1 | [australia/data.py](../data.py) | Đọc giá STW (DatAnalysis; Yahoo dự phòng), làm sạch, sửa cổ tức (xem mục 5) | pandas |
| 1b | [australia/us_signal.py](../us_signal.py), [au_vix.py](../au_vix.py), [rates.py](../rates.py) | Tín hiệu S&P 500 qua đêm, A-VIX, lãi tiền mặt RBA (căn ngày) | — |
| 1c | [australia/audit_data.py](../audit_data.py) | 29 kiểm tra dữ liệu (chạy lại sau mỗi lần cập nhật dữ liệu) | — |
| 2 | [core/features.py](../../core/features.py) | Lợi suất, proxy variance, các biến HAR | HAR |
| 3 | [core/models/base.py](../../core/models/base.py) | `InfoSet` (chống look-ahead) và các dạng dự báo phân phối | MIT 18.05 bài 06 (CLT) |
| 4 | [core/models/baselines.py](../../core/models/baselines.py) | EWMA, HAR-OLS, GARCH-t | — |
| 5 | [core/models/bayes_har.py](../../core/models/bayes_har.py) | **HAR Bayes có forgetting**: phần mới | MIT 18.05 bài 01–07 |
| 5b | [core/models/calibration.py](../../core/models/calibration.py) | Hiệu chỉnh phương sai theo Σy²/Σproxy (lần thử 4) | — |
| 6 | [core/walkforward.py](../../core/walkforward.py) | Vòng lặp ngày qua ngày | — |
| 7 | [core/evaluate.py](../../core/evaluate.py) | Log score, QLIKE, coverage | Mục 6 bên dưới |
| 8 | [core/backtest.py](../../core/backtest.py) | Volatility targeting có phí | — |
| 9 | [core/splits.py](../../core/splits.py), [trials.py](../../core/trials.py) | Chia giai đoạn, khóa holdout, nhật ký thử nghiệm | — |
| 10 | [run.py](run.py) | Chạy tất cả | — |

## 4. Các khái niệm mới, giải thích ngắn

**Proxy variance.** Variance thật của một ngày không quan sát được, nên ta dùng một ước lượng nhiễu nhưng gần không chệch: proxy_t = GK_t + (lợi suất qua đêm)². Trong đó GK (Garman–Klass) ước lượng variance trong phiên từ Open/High/Low/Close, chính xác hơn nhiều so với chỉ dùng lợi suất bình phương. Mô hình HAR dự báo x = log(proxy).

**Các biến HAR (không chồng lấn).** Tối ngày t, các biến gồm:
- `g` = log GK hôm nay (đã biết);
- `d` = x hôm qua;
- `w` = trung bình x từ t−5 đến t−2;
- `m` = trung bình x từ t−21 đến t−6.

**HAR Bayes, phần mới.** Với mỗi ngày, mô hình là hồi quy x = zᵀβ + ε. Ba bước:
1. **Prior liên hợp Normal–Inverse-Gamma.** Cập nhật dữ liệu mới chỉ là **cộng dồn vài tổng** (sufficient statistics): Σzzᵀ, Σzx, Σx², số quan sát. Đây là bản nhiều chiều của ví dụ "đếm ngày tăng/giảm" (MIT bài 07).
2. **Forgetting.** Trước khi cộng ngày mới, nhân các tổng cũ với λ, giống hệt EWMA. λ = 0,995 nghĩa là nhớ khoảng 1/(1−0,995) = 200 ngày. **Prior không bị nhân λ**, nên luôn còn đó làm lưới an toàn.
3. **Dự báo.** Posterior predictive của x là **Student-t** (vì tính cả độ bất định của β và σ²). Sau đó chuyển thành phân phối của lợi suất: r ~ N(0, eˣ), lấy trung bình trên 200 giá trị x theo phân vị (hàm `mixture_from_logvar`).

λ = 1 nghĩa là không quên. Khi đó kết quả gần như trùng HAR-OLS: đây là một kiểm tra đúng đắn, và kết quả thực tế khớp (bảng mục 7).

## 5. Giả định (ghi lại theo nguyên tắc dự án)

| Giả định | Lý do |
|---|---|
| **Nguồn giá: Morningstar DatAnalysis Premium** (qua thư viện UTS), giá ngày chưa điều chỉnh, xuất tay ra `data/raw/STW_datanalysis_daily_unadjusted.csv`. Yahoo dùng để đối chiếu và lấy cổ tức 2013 | Nguồn có giấy phép. So với Yahoo: khớp trong 0,005 ở 3.377/3.392 ngày. Ở 2 chỗ lệch lớn nhất (30/08/2013, 05/08/2019), NAV ủng hộ DatAnalysis. Yahoo thiếu ngày 24/10/2025. DatAnalysis có dòng trống ở 2 ngày lễ (14/06/2021, 13/06/2022), đã bỏ |
| Dữ liệu từ 01/07/2013 | Trước 2013, giá mở cửa của STW thường bị "đứng" (bằng giá đóng cửa hôm trước ở 20–30% số ngày). Năm 2009 có giá lỗi (đóng cửa 38,00 rồi bật lại). Yahoo không có cổ tức STW trước 24/06/2013 |
| Cổ tức lấy từ bảng chính thức của SSGA (06/2014–09/2026), trước đó dùng Yahoo; bỏ cổ tức Yahoo ghi trùng | Yahoo ghi sai ngày ex-date 09/2016 và 03/2020 (sớm 10 ngày), sai số tiền 09/2018, ghi trùng 09/2024. Xem [australia/reference/README.md](../reference/README.md) |
| Bỏ dòng có volume = 0 và High = Low | Ngày nghỉ lễ bị Yahoo ghi nhầm (28/12/2015) |
| Bỏ dòng của ngày chưa đóng phiên | Tải dữ liệu giữa phiên sẽ có một nến chưa hoàn chỉnh |
| Giao dịch ở giá mở cửa, không tính trượt giá riêng | Trượt giá gộp trong phí: 20/40/80 bps khứ hồi (giữa là 40) |
| Tiền mặt hưởng lãi qua đêm theo **RBA Cash Rate Total Return Index** (bảng F1); Sharpe tính trên lợi suất vượt lãi tiền mặt | Nguồn chính thức của Ngân hàng Dự trữ Úc. Lãi trung bình khoảng 2,1%/năm trong giai đoạn dev |
| No-trade band 5%, tỉ trọng tối đa 100%, không vay | Giảm giao dịch vặt; tài khoản nhỏ |
| σ\* = độ lệch chuẩn ngày của y trong giai đoạn warm-up | Cố định trước, không tối ưu trên dữ liệu đánh giá |
| λ ∈ {1; 0,999; 0,998; 0,995}, prior (V₀ = 100·I, a₀ = 2, b₀ = 1) | Chọn trước theo PROPOSALS, **không tinh chỉnh** |
| Proxy có sàn 1e-7 | Để log không ra −∞ (thực tế chưa ngày nào chạm sàn) |

**Chia giai đoạn:**
- Warm-up: 07/2013 – 06/2015.
- Development: 07/2015 – 12/2023. Mọi so sánh và lựa chọn đều làm trên giai đoạn này.
- **Holdout: 01/2024 – nay.** Code báo lỗi nếu không có cờ `--unseal-holdout`. **Đã mở một lần** ngày 2026-11-21 với thiết kế đã chốt; kết quả ở mục 7i.

## 6. Đọc kết quả thế nào

- **logscore** (chỉ số chính): trung bình log mật độ dự báo tại lợi suất thật. **Cao hơn là tốt hơn.** Nó chấm cả phân phối, không chỉ một con số. Chênh 0,01 nghĩa là trung bình mật độ dự báo cao hơn khoảng 1% tại giá trị thật.
- **qlike**: sai số giữa variance dự báo và proxy. **Thấp hơn là tốt hơn** (Patton 2011).
- **cover90**: tỉ lệ ngày lợi suất thật rơi vào khoảng dự báo 90%. Lý tưởng là 0,90.
- **Backtest:** Sharpe chỉ để **mô tả**. Với khoảng 8,5 năm dữ liệu, chênh lệch Sharpe nhỏ hơn khoảng 0,5–1,0 không phân biệt được với may rủi.

## 7. Kết quả (dev 07/2015 – 27/12/2023, 2.151 ngày sau khi purge ranh giới; giá DatAnalysis, cổ tức SSGA, tiền mặt RBA)

| Mô hình | logscore | so với EWMA | QLIKE | cover90 | Sharpe vượt lãi (40 bps) | Turnover/năm |
|---|---|---|---|---|---|---|
| EWMA(0,94) | 3,3366 | 0 | 0,518 | 0,894 | 0,42 | 1,4 |
| HAR-OLS | 3,3820 | +0,045 | 0,484 | 0,875 | 0,33 | 7,8 |
| GARCH(1,1-t | 3,3849 | +0,048 | 0,497 | 0,898 | 0,42 | 5,0 |
| BayesHAR λ=1 | 3,3820 | +0,045 | 0,484 | 0,875 | 0,33 | 7,8 |
| BayesHAR λ=0,999 | 3,3829 | +0,046 | 0,482 | 0,876 | 0,32 | 8,1 |
| BayesHAR λ=0,998 | 3,3836 | +0,047 | 0,480 | 0,879 | 0,30 | 8,5 |
| BayesHAR λ=0,995 | 3,3847 | +0,048 | 0,478 | 0,885 | 0,30 | 8,7 |
| Mua-giữ STW | — | — | — | — | 0,46 | 0,1 |

**Nhận xét (chưa có kiểm định thống kê, đó là bước 6):**
1. Họ HAR tốt hơn EWMA rõ rệt về dự báo (log score +0,046, QLIKE thấp hơn).
2. ⚠️ *(Đã bị lần thử 4 bác bỏ, xem mục 7e: lợi ích này phần lớn là ảo, do proxy lệch.)* **Forgetting giúp, nhưng rất ít**, và đơn điệu: λ càng nhỏ thì log score và QLIKE càng tốt. Mức cải thiện so với λ = 1 chỉ khoảng +0,003 log score và −1,2% QLIKE. Điều này khớp với literature (lợi ích của TVP khoảng 0,1–2%).
3. BayesHAR λ = 1 trùng HAR-OLS: kiểm tra đúng đắn đạt.
4. HAR hơi **thiếu độ phủ** (cover90 0,876–0,884 < 0,90): đuôi dự báo hơi mỏng. GARCH-t phủ tốt hơn.
5. **Về giao dịch:** volatility targeting giảm biến động (11–12% so với 16,6%/năm) và drawdown (−16 đến −20% so với −35%), nhưng **Sharpe không hơn mua-giữ**. Các mô hình HAR **giao dịch quá nhiều** (7–9 lần vốn/năm, do biến `g` của ngày hôm nay làm dự báo giật), nên phí ăn mất 1,5–1,7%/năm. Đây là phát hiện cần xử lý (mục 8), không phải lý do để chỉnh tham số trên dữ liệu dev.

## 7b. Lần thử 2: thêm tín hiệu S&P 500 qua đêm

**Ý tưởng.** Phiên Mỹ đóng cửa lúc 6:00–8:00 sáng giờ Sydney, trước khi phiên đấu giá mở cửa ASX kết thúc (khoảng 10:00). Vì vậy lợi suất S&P 500 đêm qua là thông tin **đã biết** khi đặt lệnh vào phiên mở cửa. Thời điểm quyết định dời từ "tối ngày t" sang "sáng ngày t+1, trước phiên mở cửa"; lệnh vẫn khớp ở open. Code: [australia/us_signal.py](../us_signal.py) (căn ngày; có test cho cuối tuần, ngày lễ Úc, ngày lễ Mỹ) và `features.build(..., overnight=z)`.

**Biến thêm vào HAR** (chốt trước khi chạy): |z| (độ lớn cú sốc ở Mỹ) và max(−z, 0) (riêng phần giảm).

| Mô hình | logscore | QLIKE | cover90 | Sharpe vượt lãi (40 bps) | Turnover/năm |
|---|---|---|---|---|---|
| HAR-OLS | 3,3820 | 0,484 | 0,875 | 0,33 | 7,8 |
| HAR-OLS+US | 3,3899 | 0,450 | 0,879 | 0,27 | 10,0 |
| BayesHAR λ=1 +US | 3,3897 | 0,452 | 0,876 | 0,30 | 9,0 |
| BayesHAR λ=0,999 +US | 3,3899 | 0,452 | 0,878 | 0,30 | 8,8 |
| BayesHAR λ=0,998 +US | 3,3897 | 0,454 | 0,881 | 0,31 | 8,7 |
| BayesHAR λ=0,995 +US | 3,3890 | 0,460 | 0,883 | 0,31 | 8,6 |

**Nhận xét (chưa kiểm định thống kê):**
1. Tín hiệu Mỹ cải thiện dự báo **rõ hơn nhiều** so với forgetting: log score +0,008 so với +0,003, QLIKE −7% so với −1%.
2. **Tương tác đáng chú ý:** khi đã có biến Mỹ, forgetting **không còn giúp**, thậm chí λ = 0,995 làm kém đi. Một cách giải thích: một phần "thay đổi chế độ" mà forgetting bắt được trước đây thật ra đến từ cú sốc Mỹ; khi đã đưa thẳng cú sốc đó vào mô hình, việc quên dữ liệu chỉ làm tăng nhiễu ước lượng (7 hệ số, bộ nhớ hiệu dụng khoảng 200 ngày). Đây là một kết quả nghiên cứu cần kiểm định ở bước 6.
3. **Dự báo tốt hơn nhưng giao dịch không tốt hơn:** dự báo phản ứng với tin Mỹ hằng ngày nên tỉ trọng đổi nhiều hơn và phí tăng. Volatility targeting chỉ có lợi với biến động **kéo dài**, không phải với nhiễu từng ngày.

## 7c. Lần thử 3: thêm A-VIX (biến động kỳ vọng từ quyền chọn)

**Biến** (chốt trước khi chạy): iv = log((A-VIX/100)² / 252), tức biến động ngày mà thị trường quyền chọn kỳ vọng, cùng thang log với x. Dùng giá đóng cửa ngày t (đã biết lúc quyết định). Nguồn: Yahoo `^AXVI`, vì không có nguồn chính thức miễn phí: ASX chỉ công bố theo thời gian thực, DatAnalysis không có chỉ số. Yahoo có giá lỗi một ngày (ví dụ 04/06/2018 = 7,39 rồi hôm sau 12,01), nên dùng **trung vị 3 ngày gần nhất**. Bộ lọc này chỉ dùng quá khứ, có test kèm theo. Code: [australia/au_vix.py](../au_vix.py).

| Mô hình | logscore | QLIKE | cover90 | Sharpe vượt lãi (40 bps) | Turnover/năm |
|---|---|---|---|---|---|
| HAR-OLS+US | 3,3899 | 0,450 | 0,879 | 0,27 | 10,0 |
| HAR-OLS+US+IV | 3,3940 | 0,430 | 0,877 | 0,28 | 8,4 |
| BayesHAR λ=1 +US+IV | 3,3941 | 0,432 | 0,874 | 0,33 | 7,0 |
| BayesHAR λ=0,999 +US+IV | 3,3942 | 0,432 | 0,875 | 0,34 | 6,9 |
| BayesHAR λ=0,998 +US+IV | 3,3940 | 0,432 | 0,878 | 0,34 | 6,9 |
| BayesHAR λ=0,995 +US+IV | 3,3932 | 0,436 | 0,881 | 0,34 | 6,8 |
| EWMA(0,94) | 3,3366 | 0,518 | 0,894 | 0,42 | 1,4 |
| Mua-giữ STW | — | — | — | 0,46 | 0,1 |

**Nhận xét (chưa kiểm định):**
1. A-VIX thêm một mức cải thiện nữa: log score +0,004, QLIKE −4% so với +US.
2. Forgetting vẫn không giúp khi đã có biến Mỹ và A-VIX. Cùng kiểu kết quả như lần thử 2.
3. Về giao dịch, các bản Bayes+US+IV giao dịch ít hơn bản OLS (6,9 so với 8,4 lần/năm). Nhưng Sharpe vẫn thấp hơn EWMA và mua-giữ. Lý do vẫn là phí và việc dự báo phản ứng với biến động ngắn hạn.

## 7d. Kiểm tra toàn bộ (2026-11-19) và giới hạn đã biết

**Đã kiểm tra:**
- 29 kiểm tra dữ liệu ([audit_data.py](../audit_data.py)): 29/29 đạt.
- **Căn ngày dữ liệu bên ngoài** (bằng tương quan):
  - Tín hiệu Mỹ của ngày D tương quan 0,68 với khoảng nhảy giá qua đêm của ASX đúng ngày D, và khoảng 0,02 với ngày D±1.
  - A-VIX ngày t tương quan −0,52 với lợi suất ASX cùng ngày, và −0,05 với ngày hôm sau.
  - Không có dấu hiệu dữ liệu bị ghi lệch ngày.
- Test chống nhìn trước tương lai giờ bao cả giá, tín hiệu Mỹ và A-VIX (tổng cộng 41 test).

**Kiểm tra lần 2 (sau lần thử 4): tính lại độc lập.** Viết code riêng, không dùng `core/`, tính lại từ file giá gốc rồi so với kết quả pipeline đã lưu:
- Lợi suất, ngày kết thúc kết quả, proxy và lãi tiền mặt của 25 ngày ngẫu nhiên: khớp tuyệt đối.
- Toàn bộ 8 biến đầu vào HAR trên mọi ngày: khớp tuyệt đối.
- Dự báo HAR-OLS+US+IV (hồi quy làm lại bằng tay) và BayesHAR λ = 0,995 +US+IV (công thức gộp có trọng số λ thay cho cập nhật từng bước): lệch ≤ 10⁻¹¹, chỉ là sai số làm tròn.
- Hệ số hiệu chỉnh, log score và Sharpe backtest: khớp.
- Holdout: 731 ngày đủ dữ liệu, sẵn sàng khi mở khóa. Chỉ đếm dữ liệu, không chấm điểm.

**Đã sửa sau khi kiểm tra:**
- **Purge ranh giới dev/holdout.** Hai quyết định cuối năm 2023 có kết quả rơi vào 01/2024 (holdout), nên bị loại khỏi cả hai giai đoạn. σ\* cũng chỉ dùng lợi suất kết thúc trong warm-up. Log score giảm khoảng 0,001 ở mọi mô hình; khoảng cách giữa các mô hình không đổi.

**Giới hạn đã biết (chưa sửa; muốn sửa phải là một lần thử mới):**
1. **Proxy lệch thấp** (đã xử lý ở lần thử 4, mục 7e). Trên dev (2013–2023), mean(y²)/mean(proxy) = 1,173, dao động 0,86–1,40 theo năm. Con số "khoảng 13%" ghi trước đây được tính trên cả mẫu, gồm 2024–2026 (xem trials.md, F6). Lý do: những ngày cực đoan chi phối y², và Garman–Klass trên dữ liệu ngày đánh giá thấp biến động. Hệ quả: các mô hình HAR dự báo hơi "hẹp" (cover90 khoảng 0,875 < 0,90). Hướng sửa: nhân dự báo với một hệ số hiệu chỉnh ước lượng theo thời gian, chỉ từ quá khứ.
2. **A-VIX từ Yahoo** có giá lỗi. Bộ lọc trung vị 3 ngày làm A-VIX trễ ở 303 ngày (lệch > 10% so với giá gốc).
3. **Chi phí giao dịch** là giả định (20/40/80 bps khứ hồi), không phải đo thật.
4. **Một tài sản, một thị trường.** Mới chỉ có STW; VN-A sẽ kiểm tra lại trên thị trường thứ hai.

## 7e. Lần thử 4: hiệu chỉnh proxy

**Cách làm** (chốt trước khi chạy): nhân phương sai dự báo của mọi mô hình dựa trên proxy với c = Σy² / Σproxy, tính trên mọi ngày đã biết (cộng dồn, chỉ quá khứ). Code: [core/models/calibration.py](../../core/models/calibration.py). Chấm bằng log score và cover90; không dùng QLIKE, vì QLIKE đo khoảng cách tới chính proxy bị lệch.

| Mô hình | logscore gốc | logscore +cal | cover90 gốc | cover90 +cal |
|---|---|---|---|---|
| EWMA(0,94) | 3,3366 | 3,3392 | 0,894 | 0,917 |
| HAR-OLS | 3,3820 | 3,3894 | 0,875 | 0,895 |
| BayesHAR λ=1 | 3,3820 | 3,3895 | 0,875 | 0,895 |
| BayesHAR λ=0,995 | 3,3847 | 3,3897 | 0,885 | 0,904 |
| BayesHAR λ=1 +US | 3,3897 | 3,3964 | 0,876 | 0,899 |
| BayesHAR λ=0,995 +US | 3,3890 | 3,3940 | 0,883 | 0,904 |
| BayesHAR λ=1 +US+IV | 3,3941 | **3,4016** | 0,874 | 0,897 |
| BayesHAR λ=0,995 +US+IV | 3,3932 | 3,3982 | 0,882 | 0,903 |
| GARCH(1,1)-t (không cần hiệu chỉnh) | 3,3849 | — | 0,898 | — |

**Nhận xét (chưa kiểm định):**
1. Hiệu chỉnh cải thiện log score ở **mọi** mô hình dựa trên proxy (+0,005 đến +0,0075), và đưa cover90 về khoảng 0,90.
2. **Phát hiện quan trọng nhất đến giờ:** sau khi hiệu chỉnh, forgetting **không còn giúp, kể cả ở mô hình gốc** (λ = 1 và λ = 0,995 gần như bằng nhau). Lợi ích +0,003 ở mục 7 phần lớn là ảo: forgetting làm dự báo rộng hơn (biến động trung bình 12,7% → 13,3%), vô tình bù cho proxy bị lệch thấp. Đây là ví dụ điển hình về việc cải thiện "nhìn thấy" đến từ một lỗi khác trong pipeline.
3. Sau hiệu chỉnh, HAR vượt GARCH-t rõ ràng. Mô hình tốt nhất là BayesHAR λ = 1 +US+IV +cal.
4. Lớp giao dịch: dự báo rộng hơn nên tỉ trọng thấp hơn. Hệ số c nhảy mạnh sau COVID nên tỉ trọng dao động nhiều hơn; Sharpe giảm nhẹ.

## 7f. Bước 6: kiểm định thống kê (Diebold–Mariano, Model Confidence Set)

**Cách làm** (chốt trước khi chạy, [significance.py](significance.py), [core/stats_tests.py](../../core/stats_tests.py)):
- **Kiểm định Diebold–Mariano.** Chuỗi so sánh là chênh lệch log score từng ngày giữa 2 mô hình. Sai số chuẩn dùng Newey–West (lag 7) để tính đến tự tương quan, kèm hiệu chỉnh mẫu nhỏ HLN.
- 11 phép so sánh chốt trước, hiệu chỉnh đa kiểm định **Holm**.
- **Model Confidence Set** (Hansen–Lunde–Nason) trên 34 mô hình: tập mô hình không phân biệt được với mô hình tốt nhất ở mức 10%.
- T = 2.151 ngày.

| # | Câu hỏi | Chênh log score/ngày | p thô | p Holm | Kết luận (5%) |
|---|---|---|---|---|---|
| H1a–c | Forgetting λ = 0,999 / 0,998 / 0,995 vs λ = 1 (mô hình gốc, cal) | +0,0001 đến +0,0003 | 0,92 | 1,00 | Không khác biệt |
| H1d–f | Forgetting trên +US+IV (cal) | −0,0007 đến −0,0033 | 0,12–0,22 | 0,74–0,87 | Không khác biệt (nghiêng về **kém hơn**) |
| H2 | Thêm tín hiệu Mỹ | +0,0070 | 0,014 | 0,11 | Không khác biệt sau Holm |
| H3 | Thêm A-VIX | +0,0051 | 0,008 | 0,07 | Không khác biệt sau Holm |
| H4 | Hiệu chỉnh proxy | +0,0074 | 0,00003 | **0,0003** | **Có** |
| H5 | HAR tốt nhất vs GARCH-t | +0,0166 | 0,013 | 0,11 | Không khác biệt sau Holm |
| H6 | HAR tốt nhất vs EWMA | +0,0623 | 0,0009 | **0,009** | **Có** |

**Model Confidence Set 90%** (lần chạy với 34 mô hình, trước lần thử 6): chỉ còn **5 mô hình +US+IV+cal** (λ = 1; 0,999; 0,998; 0,995 và HAR-OLS). Mọi mô hình thiếu tín hiệu Mỹ, A-VIX hoặc hiệu chỉnh đều bị loại; GARCH-t bị loại ở p = 0,07. Sau lần thử 6 (38 mô hình, gồm 4 SMC), MCS dev giữ **11** mô hình: 9 mô hình +US+IV+cal (gồm cả SMC), HAR-OLS+US+cal và GARCH-t (p = 0,11). Danh sách 5 mô hình dùng để chọn quy tắc giao dịch là danh sách của lần 34 mô hình.

**Đọc kết quả thế nào:**
1. **Forgetting không giúp**, kể cả trước khi tính đa kiểm định. Đây là câu trả lời (khám phá) cho câu hỏi nghiên cứu chính của AU-A: một kết quả null, có giải thích cơ chế (mục 7e).
2. Từng biến US, A-VIX, nếu xét riêng thì có ý nghĩa, nhưng không còn ý nghĩa sau Holm. Tuy vậy MCS chỉ giữ lại các mô hình có **đủ cả US + A-VIX + hiệu chỉnh**, nghĩa là cả nhóm có giá trị.
3. Hiệu chỉnh proxy là cải thiện chắc chắn nhất.
4. **Vì dev đã dùng cho 4 lần thử, mọi p-value ở đây chỉ mang tính khám phá.** Kết luận chính thức cần holdout (01/2024 trở đi), mở **một lần** sau khi chốt thiết kế. Holdout đã mở ngày 2026-11-21; kết quả ở mục 7i.

## 7g. Lần thử 5 và 6: quy tắc giảm turnover và tầng SMC

**Lần thử 5: quy tắc giao dịch** (chỉ lớp giao dịch, dự báo không đổi). Trung bình trên 5 mô hình MCS, phí 40 bps:

| Quy tắc | Sharpe vượt lãi | Turnover/năm |
|---|---|---|
| R0: hằng ngày, band 5% (gốc) | 0,29 | 8,2 |
| R1: làm mượt variance (EWMA α = 0,2) | 0,38 | 1,6 |
| R2: band 10% | 0,35 | 5,7 |
| **R3: đổi tỉ trọng mỗi 5 phiên** (được chọn theo tiêu chí đã đăng ký) | **0,41** | 2,9 |

Để tham khảo: mua-giữ 0,46; EWMA 0,42–0,44; GARCH-t 0,42–0,47 tùy quy tắc. **Volatility targeting vẫn chưa vượt mua-giữ** trong giai đoạn 2015–2023.

**Lần thử 6: tầng SMC** ([core/models/smc.py](../../core/models/smc.py)): IBIS resample–move có forgetting, N = 4.000 hạt.

| Mô hình (+US+IV, đã hiệu chỉnh) | logscore | cover90 |
|---|---|---|
| BayesHAR λ=1 (công thức đóng) | 3,4016 | 0,897 |
| SMC-N λ=1 (phải trùng dòng trên) | 3,4016 | 0,897 |
| SMC-t λ=1 (Student-t) | 3,4014 | 0,896 |
| SMC-N λ=0,995 | 3,3983 | 0,903 |
| SMC-t λ=0,995 | 3,3981 | 0,901 |

- **Kiểm chứng đạt:** SMC với sai số Normal trùng công thức đóng. Chênh lệch tuyệt đối trung bình 0,00058 log score/ngày, chỉ là nhiễu Monte Carlo (giảm theo 1/√N), không lệch hệ thống. Có test riêng cho cả λ = 1 và λ = 0,98.
- **Student-t không giúp** (p = 0,52 và 0,65): sai số của mô hình log-variance gần Normal, nên đuôi dày không có thêm thông tin.
- **Forgetting làm SMC tốn công hơn:** số lần resample–move tăng từ 61 lên khoảng 150 khi λ = 0,995, vì quên dữ liệu cũ làm trọng số phân tán nhanh hơn. Đây là câu trả lời cho câu hỏi Q3 của PROPOSALS.
- **Lỗi log-weight của Menictas–Oates–Wand (2025)** ([smc_logweight_check.py](smc_logweight_check.py), chỉ dùng dữ liệu warm-up):

  | | σ hậu nghiệm | ESS nhỏ nhất | Số lần resample–move |
  |---|---|---|---|
  | Công thức đóng | 0,791 | — | — |
  | SMC, log-weight đã sửa | 0,791 | 22 | 34 |
  | SMC, log-weight như bản in | **0,180** | **1** | 335/484 |

  Với bước move random-walk lấy độ rộng từ đám hạt, lỗi làm đám hạt co về một điểm và posterior sai hoàn toàn. Vòng phản biện R1 kết luận rằng với bước move Gibbs, posterior gần như không lệch, nên mức độ nghiêm trọng của lỗi **phụ thuộc vào loại bước move**. Đây là nội dung cho reproduction note.

## 7h. Phản biện độc lập trước khi mở holdout (2026-11-21)

Một lượt phản biện độc lập (chỉ đọc, xem mục "Use of AI tools" trong README chính) đã rà code, dữ liệu và thiết kế thống kê. Người phản biện chỉ dùng dữ liệu dev hoặc dữ liệu giả và không đụng tới holdout.
- **Kết luận:** không có nhìn trước tương lai, không có công thức sai, không có lỗi dữ liệu làm hỏng kết quả.
  - Người phản biện dựng lại độc lập mọi biến trên dev: lệch tối đa 3,6·10⁻¹⁵.
  - Tự cài lại kiểm định DM: trùng đến 5 chữ số.
  - Chạy thử toàn bộ quy trình holdout trên một "holdout giả" 2022–2023: chạy hết.
- **Đã sửa:**
  - Quy tắc giao dịch bị chọn lại trên holdout: nay cố định R3.
  - Chặn log score NaN.
  - Dữ liệu cache cũ giờ trả NaN thay vì 0.
  - Kiểm tra dữ liệu chỉ dùng dữ liệu ≤ 2023.
  - Sửa tài liệu.
- **Công khai:** một số thống kê mô tả trên 2024–2026 đã từng được tính (tỉ lệ proxy, tương quan căn ngày, giá lỗi A-VIX); không phải điểm dự báo.
- **Đăng ký thêm:**
  - Độ mạnh kiểm định ước tính: thấp với C1, C4, C6.
  - Các phân tích phụ mô tả: bỏ 5 ngày cực đoan; theo từng năm; MCS bỏ SMC-N.
  - Kiểm tra tái lập dev.
- **Giới hạn ghi nhận:**
  - Backtest bỏ qua trượt tỉ trọng giữa các lần cân bằng (khoảng 0,1%/năm).
  - C1, C2 là so sánh mô hình lồng nhau, nên DM bảo thủ.

Chi tiết: trials.md, mục "Bổ sung sau phản biện độc lập".

## 7i. Kết quả holdout (01/2024 – 11/2026, 731 ngày; mở một lần ngày 2026-11-21)

Holdout được chạy **đúng một lần** từ code đã đóng băng (tag `pre-holdout-au-a`, commit `63ed87b`). Đã kiểm tra: code không đổi, hash dữ liệu khớp, các dòng dev tái lập chính xác. Bảng đầy đủ ở trials.md, mục "Kết quả holdout".

**Kiểm định xác nhận** (Diebold–Mariano trên log score, Holm trên 6 phép):

| | Câu hỏi | p (Holm) | Kết luận |
|---|---|---|---|
| C1 | Forgetting λ=0,995 có tốt hơn λ=1? | 1,00 | không có bằng chứng |
| C2 | Thêm S&P 500 + A-VIX có tốt hơn? | 0,56 | cùng chiều dev, không có ý nghĩa |
| C3 | Hiệu chỉnh proxy có tốt hơn? | **0,0004** | **có** |
| C4 | BEST có tốt hơn GARCH(1,1)-t? | 1,00 | không có bằng chứng |
| C5 | BEST có tốt hơn EWMA+cal? | 0,48 | cùng chiều dev, không có ý nghĩa |
| C6 | Sai số Student-t có tốt hơn Normal? | 0,48 | không có bằng chứng |

**Đọc kết quả thế nào:**
- **Phát hiện duy nhất được xác nhận ngoài mẫu là hiệu chỉnh proxy (C3).** Đây là việc sửa một độ lệch đã biết của biến proxy: trên dev, trung bình y² cao hơn trung bình proxy khoảng 17%, tỉ lệ 1,173. Nó **không** phải bằng chứng cho phần Bayes hay forgetting. C3 có lợi đều ở cả 3 năm.
- **Forgetting (C1) và Student-t (C6)** vẫn không có tác dụng, giống trên dev. Holdout ngắn, độ mạnh kiểm định thấp (khoảng 0,15 với C1, 0,07 với C6), nên kết luận đúng là "không có bằng chứng", **không** phải "chứng minh không có tác dụng". Với C6, chiều hơi nghiêng về Normal.
- **Tín hiệu Mỹ + A-VIX (C2)** và **thắng EWMA (C5)** cùng chiều với dev nhưng không còn ý nghĩa sau Holm.
  - Khoảng một nửa lợi thế của C5 đến từ **một ngày**: quyết định 03/04/2025, lợi suất từ 04 đến 07/04 là −7,15%, do cú sốc thuế quan Mỹ. Cả tháng 04/2025 chiếm khoảng 72%. Bỏ tháng 04/2025 thì p = 0,25.
  - Con số "bỏ 5 ngày cực đoan" (p = 0,059) thấp hơn chỉ vì phép cắt đó loại cả vài ngày bất lợi cho BEST, nên không dùng làm bằng chứng độ vững.
- **MCS** giữ 33/38 mô hình, kể cả EWMA, tức là holdout quá ngắn để phân biệt phần lớn các mô hình. Mô hình đứng đầu là HAR-OLS+US+cal (không có A-VIX). Holdout không ủng hộ việc A-VIX có giá trị thêm.
- **Bayes so với OLS:** BayesHAR λ=1 và HAR-OLS cho kết quả gần như trùng nhau (prior yếu, nhiều dữ liệu). SMC-N λ=1 trùng BayesHAR λ=1: chênh lệch log score tuyệt đối trung bình là 0,00044, dưới ngưỡng 0,001 đã đăng ký. Đây là bước kiểm tra tính đúng của SMC. SMC-t là một mô hình khác, nên không kỳ vọng trùng.

**Giao dịch** (nhắm mục tiêu biến động, R3, 40 bps, chỉ mô tả):

| | BEST | EWMA(0,94) | GARCH-t | Mua-giữ |
|---|---|---|---|---|
| Sharpe (vượt lãi tiền mặt) | 0,22 | 0,15 | 0,09 | **0,39** |

- Mọi chiến lược nhắm mục tiêu biến động đều **thua mua-giữ** trong 2024–2026. Khoảng tin cậy 90% của chênh lệch Sharpe giữa BEST và mua-giữ là [−0,31; −0,03].
- Hơn một nửa chênh lệch **lợi nhuận** (khoảng 56%) đến từ 04/2025. Bỏ cả 04 và 05/2025 thì chênh lệch Sharpe chỉ thu hẹp từ −0,169 còn −0,095. Chiến lược chịu trọn cú sập 04–07/04 ở tỉ trọng 1,0, vì R3 chỉ đổi tỉ trọng mỗi 5 quyết định. Sau đó nó giảm tỉ trọng xuống 0,48 đúng lúc thị trường hồi.
- Đây là **một giai đoạn**, không đủ để kết luận chung về nhắm mục tiêu biến động; các nghiên cứu về chủ đề này cho kết quả trái chiều. Moreira & Muir (2017, *Journal of Finance*) thấy có lợi. Cederburg, O'Doherty, Wang & Yan (2020, *Journal of Financial Economics*) thấy lợi thế phần lớn không giữ được ngoài mẫu. Xem thêm Harvey và cộng sự (2018, *Journal of Portfolio Management*).
- Thứ hạng các quy tắc giảm turnover cũng **không lặp lại** trên holdout: R3, quy tắc chọn trên dev, chỉ đứng thứ 3/4 (R1 0,245; R2 0,239; R3 0,217; R0 0,200). Đây là thông tin mô tả; không chọn lại quy tắc.
- Dự báo tốt hơn (log score cao hơn) **không** tự động chuyển thành lợi nhuận giao dịch tốt hơn.

**Kết luận cho câu hỏi nghiên cứu:**
- **Forgetting.** Phép kiểm định xác nhận (λ=0,995 so với λ=1 trên mô hình BEST) **không tìm thấy bằng chứng** rằng forgetting cải thiện dự báo biến động một ngày trên STW. Các giá trị λ khác chỉ là mô tả (bảng đủ 6 họ ở trials.md):
  - Trong các mô hình đã hiệu chỉnh, ước lượng điểm phần lớn là **âm**, tức forgetting hơi kém hơn, có chỗ tới −0,006 (λ=0,995 +US+cal). Chỉ có +US+IV+cal ở λ=0,999 và 0,998 là hơi dương (+0,001; p > 0,4).
  - **Khi chưa hiệu chỉnh**, forgetting trên họ +US+IV có ích trên holdout (+0,0045; p = 0,004, chưa hiệu chỉnh đa kiểm định). Lợi thế đó **biến mất sau hiệu chỉnh**. Điều này khớp với cơ chế đã thấy trên dev: forgetting chủ yếu bù cho độ lệch của proxy.
  - Trên dev: với HAR cơ bản (không US/A-VIX) chưa hiệu chỉnh, forgetting có vẻ giúp một chút (+0,003). Lợi thế đó biến mất sau hiệu chỉnh (mục 7e). Với US/A-VIX, forgetting không giúp ngay cả khi chưa hiệu chỉnh.
- **Hiệu chỉnh.** Điều tạo khác biệt kiểm chứng được là hiệu chỉnh độ lệch của proxy. Nhưng lợi thế này chỉ là so với chính các mô hình dùng proxy khi chưa hiệu chỉnh: BEST không tốt hơn GARCH-t một cách có ý nghĩa (C4).
- **Độ mạnh.** Vì độ mạnh kiểm định thấp, mọi kết quả "không khác" chỉ có nghĩa là không tìm thấy bằng chứng.

**Phản biện sau khi mở:** 4 vòng, mỗi vòng do một người phản biện độc lập mới thực hiện, chỉ đọc và tự tính lại bằng code riêng.
- **Vòng 1:** tính lại DM, MCS và Sharpe, kết quả trùng khớp; không có lỗi code, không nhìn trước tương lai.
- **Vòng 2:** soát từng con số trong tài liệu; tìm ra 1 số sai (dải tỉ trọng) và vài câu diễn giải quá rộng.
- **Vòng 3:** bổ sung bảng forgetting đủ các họ mô hình, thu hẹp câu kết luận về dev và cập nhật các dòng lỗi thời.
- **Vòng 4:** xác nhận các sửa đổi trên và kiểm tra trích dẫn. Chỉ còn 3 sửa nhỏ: thống nhất một con số giữa hai file và 2 dòng lỗi thời, đã sửa. Kết luận: không còn vấn đề đáng kể.

Mọi sửa đổi đều nằm trong tài liệu; code và kết quả không đổi. Chi tiết ở trials.md.

## 8. Bước tiếp theo (chưa làm)

- ~~Bước 6: kiểm định Diebold–Mariano~~ (đã làm, mục 7f).
- ~~Chốt thiết kế rồi mở holdout một lần~~ (đã làm, mục 7i). Không được chỉnh mô hình AU-A rồi chấm lại trên holdout này: mọi thay đổi sau đây là **lần thử mới** và cần dữ liệu ngoài mẫu mới (từ 12/2026 trở đi) để kiểm chứng.
- ~~Giảm turnover~~: đã thử ở lần thử 5 (mục 7g); thứ hạng các quy tắc không lặp lại trên holdout. Quy tắc mới nào cũng là một lần thử mới và cần dữ liệu sau 11/2026 để kiểm chứng.
- ~~Đuôi dày hơn: phần dư Student-t (tầng (c), SMC)~~: đã làm ở lần thử 6; kết quả không khác biệt trên cả dev lẫn holdout (C6).
- Học λ online (Masegosa 2017) hoặc trung bình trên nhiều λ (DMA, Raftery 2010).

## 9. Chạy lại

```
cd <project folder>
python -m pytest -q                         # 41 test
python australia/method1_bayes_forgetting/run.py             # dùng dữ liệu đã cache
python australia/method1_bayes_forgetting/run.py --refresh   # tải lại Yahoo (DatAnalysis phải xuất tay)
python australia/method1_bayes_forgetting/run.py --source yahoo  # chạy kiểm tra độ vững chỉ với Yahoo
python australia/method1_bayes_forgetting/significance.py   # bước 6: DM + MCS (chạy sau run.py)
# holdout (đã mở 2026-11-21; khoảng 3 giờ vì 4 mô hình SMC):
#   run.py --unseal-holdout, rồi significance.py --split holdout --unseal-holdout
python australia/audit_data.py                               # 29 kiểm tra dữ liệu
```

Mỗi lần chạy tự ghi một dòng vào [trials.jsonl](trials.jsonl) (tóm tắt ở [trials.md](trials.md)). Dữ liệu giá nằm ở `data/` và không được commit lên git.
