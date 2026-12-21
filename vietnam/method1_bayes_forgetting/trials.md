# Nhật ký thử nghiệm: Việt Nam, phương pháp 1 (VN-A)

Mỗi lần chạy `run.py` hoặc `significance.py` tự ghi một dòng vào `trials.jsonl`. File này tóm tắt bằng lời.

## Đăng ký trước (2026-11-22, trước khi chạy bất kỳ mô hình nào trên dữ liệu dev của VN)

**Bối cảnh.** VN-A là một **nghiên cứu lặp lại (replication) có đăng ký trước** của AU-A. Mọi lựa chọn thiết kế đều lấy từ AU-A, vốn đã chốt và đã mở holdout ngày 2026-11-21. Chỉ đổi những gì thị trường hoặc dữ liệu bắt buộc. Trước thời điểm đăng ký này:
- Chưa chạy mô hình nào trên dữ liệu dev 2015–2023 của VN.
- ~~Chưa xem bất kỳ dữ liệu VN nào từ 2024 trở đi.~~ **Đính chính 2026-11-25: sai theo nghĩa đen.** Khi dò nguồn (21/11, 22:36 UTC), phản hồi của CafeF kèm giá đóng cửa VN-Index ngày 20/11/2026 và mức thay đổi trong ngày; một ảnh chụp trang lịch sử VN30 của CafeF cũng có thể hiện vài dòng tháng 11/2026 (không mở lại ảnh để kiểm tra). Chưa tính thống kê hay chạy mô hình nào trên dữ liệu VN từ 2024. Danh sách "đã xem" ngay dưới cũng chưa đủ: còn số ngày lệch giá cao/thấp trên 0,5%, tương quan log proxy với log y² (0,385), giá mở cửa đứng yên theo năm và khoảng trống của ETF.
- Đã xem các thống kê dữ liệu ≤ 2023 dùng để chọn quy tắc ghép nguồn và proxy:
  - số ngày lệch giữa các nguồn;
  - tỉ lệ giá mở cửa bị điền sẵn;
  - mean(y²)/mean(proxy) = 0,85;
  - tương quan VN30–VN-Index 0,957.
- Đã chạy thử code (smoke test) chỉ trên giai đoạn khởi động 03–12/2014. Chỉ kiểm tra không có lỗi hay NaN, không xem điểm số.

**Dữ liệu.**
- **Nguồn:** VN30 ghép từ 3 nguồn miễn phí (CafeF, VCI, DNSE), quy tắc ở `vietnam/data.py`:
  - một ngày là ngày giao dịch nếu có ít nhất 2 nguồn;
  - giá đóng cửa lấy theo đồng thuận (lệch ≤ 0,05%), nếu không thì phân xử bằng lợi suất VN-Index cùng ngày;
  - mỗi ngày được gắn nhãn trạng thái.
- **Đến 2023:** 2.975 ngày, gồm 2.933 đồng thuận, 20 phân xử, 22 chỉ một nguồn.
- **Mẫu:** từ 06/02/2012 (VN30 chính thức). Khởi động 02/2012 – 12/2014; dev 2015-01-01 → 2023-12-31; **holdout ≥ 2024-01-01, khóa**.
- **Purge như AU-A:** một quyết định dev chỉ được tính nếu kỳ nắm giữ kết thúc trước 2024.
- **Cắt dữ liệu khi chạy dev:** bảng giá bị cắt ở 2023-12-31 trước mọi tính toán.

**Thời điểm và biến.**
- **Lịch giao dịch:** quyết định tối ngày t (hoặc sáng t+1 khi dùng tín hiệu Mỹ), khớp ở phiên ATC ngày t+1, giữ đến ATC ngày t+2.
- **Lợi suất:** y là lợi suất đóng cửa → đóng cửa của chỉ số (không cổ tức).
- **Proxy:** Garman–Klass trên khoảng giá thật của kỳ đóng cửa → đóng cửa (`core.features.true_range_gk`):
  - "giá mở cửa" thay bằng giá đóng cửa hôm trước;
  - khoảng giá được mở rộng cho chứa cả hai giá đóng cửa;
  - giá cao nhất và thấp nhất là trung vị của các nguồn.
- **Biến HAR:** const, d = x_{t−1}, w = trung bình x_{t−5..t−2}, m = trung bình x_{t−21..t−6}. Không có g, vì không có phần trong ngày nào biết trước lệnh ATC. TARGET_DELAY = 2.
- **Tín hiệu Mỹ:** tổng lợi suất ^GSPC của các phiên Mỹ trong khoảng [ngày VN trước, D−1]; biến |z| và max(−z, 0).
- **Không có A-VIX:** VN không có chỉ số biến động.

**Mô hình (28), cố định:**
- **Cơ bản:** EWMA(0,94); HAR-OLS (mở rộng và cuộn 1000); GARCH(1,1)-t; BayesHAR với λ ∈ {1; 0,999; 0,998; 0,995}.
- **Thêm tín hiệu Mỹ:** HAR-OLS+US và BayesHAR+US với 4 giá trị λ.
- **Bản hiệu chỉnh** (c = Σy²/Σproxy trên các dòng đã biết) của EWMA, HAR-OLS, BayesHAR, HAR-OLS+US và BayesHAR+US.
- **SMC** (N = 4.000, seed 12345), Normal và Student-t, λ ∈ {1; 0,995}, +US, đã hiệu chỉnh.
- **Prior** giống AU-A.

**Phép so sánh đăng ký trước** (Diebold–Mariano trên log score, HAC Newey–West, HLN, **Holm trên 6 phép**). BEST = BayesHAR λ=1 +US+cal:

| | So sánh | Kỳ vọng (từ AU-A) |
|---|---|---|
| C1 | λ=0,995+US+cal vs BEST (forgetting) | không khác |
| C2 | BEST vs λ=1+cal (tín hiệu Mỹ) | BEST tốt hơn (tín hiệu Mỹ có lợi ở Úc trên dev) |
| C3 | BEST vs λ=1+US (hiệu chỉnh) | BEST tốt hơn |
| C4 | BEST vs GARCH(1,1)-t | không chắc |
| C5 | BEST vs EWMA(0,94)+cal | BEST tốt hơn |
| C6 | SMC-t vs SMC-N, λ=1 | không khác |

- **Kiểm tra tính đúng V1:** SMC-N λ=1 so với BEST phải có |chênh lệch log score| trung bình < 0,001.
- **Giả thuyết cơ chế, chỉ mô tả:** nếu forgetting chỉ bù độ lệch của proxy, thì forgetting có thể giúp ở bản **chưa hiệu chỉnh** nhưng không giúp sau hiệu chỉnh. Ở VN, proxy *cao hơn* y² (0,85 trên khởi động; **số này sai, xem các đính chính bên dưới**), ngược với Úc (1,17). Vì vậy chiều tác động trước hiệu chỉnh có thể khác Úc.

**Phân tích phụ (mô tả):**
1. Bảng forgetting: mọi λ so với λ=1 trong từng họ mô hình (cơ bản, +US, có và không hiệu chỉnh).
2. Với C1–C6:
   - DM sau khi bỏ 5 ngày |d| lớn nhất;
   - DM chỉ trên những ngày có dữ liệu đồng thuận;
   - trung bình theo từng năm.
3. **Độ vững theo nguồn:** chạy lại toàn bộ mô hình (trừ SMC) với dữ liệu chỉ từ VCI và chỉ từ CafeF.
4. MCS 90% trên mọi mô hình: phương pháp R, stationary bootstrap, block 10, 10.000 lần lặp, seed 20261122.

**Giao dịch (chỉ mô tả).**
- Nhắm mục tiêu biến động trên **chỉ số VN30**, coi như giao dịch qua ETF. E1VFVN30 trên CafeF thiếu dữ liệu 04/2017–01/2019.
- σ* tính từ giai đoạn khởi động; band 5%.
- Quy tắc **R3 lấy từ AU-A, không chọn lại**.
- Phí 30/55/110 bps khứ hồi, mức chính 55.
- Tiền mặt sinh lãi 0, vì không có chuỗi lãi suất phi rủi ro hằng ngày cho VN.
- So với mua-giữ, kèm khoảng tin cậy 90% của chênh lệch Sharpe (stationary bootstrap, block 20, 5.000 lần).

**Holdout.** Mở **một lần**, sau khi phân tích dev xong, với đúng 6 phép so sánh trên và các phân tích phụ như trên. Mọi thay đổi thiết kế sau đăng ký này được ghi là sai lệch.

**Đóng băng:** đăng ký này được commit và gắn tag `pre-dev-vn-a` trước khi chạy.

## Đính chính bản đăng ký (2026-11-22; tiêu đề sửa ngày 2026-11-25)

> **Tiêu đề cũ ghi "ghi trước khi xem bất kỳ điểm số nào". Câu đó SAI.** Nhật ký phiên cho thấy bảng điểm của lần chạy chỉ VCI đã được in ra lúc 05:17:21 UTC, còn mục này viết lúc 05:17:46 UTC. Điểm của lần chạy dữ liệu ghép thì chưa có (08:24 UTC). Mục này không đổi thiết kế.

Bản đăng ký ghi "mean(y²)/mean(proxy) = 0,85 trên khởi động". Số 0,85 thật ra được tính trên **toàn bộ 2012–2023**. Trên giai đoạn khởi động 02/2012–12/2014, log của lần chạy dev cho tỉ lệ **1,53**: proxy *thấp hơn* y², cùng chiều với Úc (1,17), không ngược chiều. Câu "ngược với Úc" trong giả thuyết cơ chế vì vậy sai với giai đoạn khởi động.

Không có gì trong thiết kế thay đổi: mô hình, phép so sánh, quy tắc và ngưỡng giữ nguyên. (Câu này cũng sai vì 0,85 là do lỗi dữ liệu, xem dưới.) Tỉ lệ dao động mạnh theo thời gian (1,53 ở khởi động so với 0,85 trên cả mẫu), nên hệ số hiệu chỉnh mở rộng sẽ thay đổi dần trong dev. Đây là lưu ý khi đọc C3.

## Lần chạy dev đầu tiên (2026-11-22): phát hiện lỗi dữ liệu

Lần chạy dev đầu tiên dùng đúng thiết kế đã đăng ký. Bảng kết quả được lưu nguyên ở `results/pre_deviation1/`. Tóm tắt (Holm, 5%):

| | Kết quả lần đầu | Chỉ VCI | Chỉ CafeF |
|---|---|---|---|
| C1 forgetting | λ=0,995 tốt hơn (+0,0102, p_holm 0,0007) | không khác (−0,0008) | không khác (+0,239, p_holm 0,14) |
| C2 tín hiệu Mỹ | có lợi (+0,0045, p_holm 0,039) | không khác | không khác |
| C3 hiệu chỉnh | **có hại** (−0,0178) | **có lợi** (+0,0334) | có hại (−0,876, p_holm 0,009; bị outlier chi phối) |
| C4 vs GARCH-t | GARCH-t tốt hơn | không khác | GARCH-t tốt hơn (−0,912, p_holm 0,011) |
| C5 vs EWMA | BEST tốt hơn | BEST tốt hơn | không khác (+2,779, p_holm 0,19) |
| C6 t vs Normal | Normal tốt hơn | (không chạy SMC) | |
| V1 | đạt (mean \|d\| = 0,00069) | | |

Kết quả C1 và C3 đổi chiều theo nguồn, nên tôi kiểm tra thêm. Tỉ lệ mean(y²)/mean(proxy) của dữ liệu ghép năm 2019 chỉ là **0,07**, trong khi VCI là 1,43. Nguyên nhân là hai lỗi giá cao/thấp lọt qua quy tắc "trung vị các nguồn". Khi chỉ có 2 nguồn, trung vị bằng trung bình, nên một số sai vẫn lọt vào một nửa:
- **09/07/2019:** CafeF ghi giá thấp nhất 86,32 thay vì 866,32. Giá thấp sau khi ghép thành 476, proxy = 0,183, bằng khoảng 1.800 ngày có proxy trung bình cộng lại.
- **01/02/2021:** giá đóng cửa được phân xử đúng (theo VCI), nhưng giá cao/thấp vẫn lấy trung bình với số sai 1.549 của CafeF.

Cú sốc giả này vào cả biến HAR lẫn hệ số hiệu chỉnh c. Cơ chế viết lúc đầu ("forgetting giúp quên điểm sai") **không đúng**: c không phụ thuộc λ nên forgetting không quên được lỗi trong c. Xem bảng tách nguyên nhân ở mục "Phản biện vòng 1". **Kết quả lần đầu không được dùng làm kết luận.**

Con số 0,85 trong bản đăng ký và trong đính chính cũng do lỗi này gây ra. Sau khi sửa, tỉ lệ trên 2012–2023 dao động 1,16–1,55 mỗi năm, cùng chiều với Úc.

## Sai lệch 1 so với đăng ký (2026-11-22): lọc giá cao/thấp

**Thay đổi.** Giá cao/thấp của một nguồn chỉ được dùng nếu thỏa cả ba điều kiện (`vietnam.data.range_admissible`):
- (a) thấp ≤ đóng cửa của chính nguồn đó ≤ cao, và thấp > 0;
- (b) giá đóng cửa của nguồn đó khớp với giá đóng cửa đã ghép (≤ 0,05%);
- (c) cao/thấp nằm trong ±7% so với giá đóng cửa đã ghép hôm trước.

Sau đó lấy trung vị của các nguồn hợp lệ. Nếu không nguồn nào hợp lệ, khoảng giá chỉ gồm hai giá đóng cửa (`true_range_gk` bỏ qua NaN). Bộ lọc này cũng áp dụng cho các lần chạy một nguồn, với giá đóng cửa của chính nguồn đó.

**Lý do chọn quy tắc này mà không chọn quy tắc khác.** Ngưỡng ±7% là biên độ giá của HOSE, áp dụng cho từng cổ phiếu, nên một chỉ số trung bình có trọng số không thể ra ngoài khoảng đó. Ngưỡng này không được chọn theo kết quả, nhưng **việc đi tìm lỗi được kích hoạt bởi kết quả lạ ở lần chạy đầu**. Biên độ ±7% áp dụng từ 15/01/2013, trước đó là ±5%, nên năm 2012 ngưỡng này rộng hơn luật. Điều kiện (a) và (b) là kiểm tra nhất quán thuần túy. Quy tắc được viết **trước khi** xem bất kỳ điểm số nào sau khi sửa.

**Tác động trên dữ liệu ≤ 2023.**
- Số nguồn có khoảng giá hợp lệ mỗi ngày: 3 nguồn ở 832 ngày, 2 nguồn ở 2.067 ngày, 1 nguồn ở 76 ngày, 0 nguồn ở 0 ngày.
- Proxy lớn nhất giảm từ 0,183 xuống 0,00345 (ngày 29/01/2021, có thật, 2 nguồn có mặt là CafeF và VCI khớp nhau; DNSE không có ngày này).
- Giá đóng cửa, lịch giao dịch, mô hình, phép so sánh và holdout **không đổi**.

**Lưu ý trung thực.** Đây là thay đổi quyết định sau khi đã xem kết quả dev, nên kết quả dev sau khi sửa không còn hoàn toàn là "đăng ký trước". Holdout (≥ 2024) vẫn khóa và sẽ dùng quy tắc đã sửa này, cố định từ đây.

## Kết quả dev (sau sai lệch 1)

Quyết định 2015-01-05 → 2023-12-27, T = 2.245, NW lag 7. Bảng: `results/vn_a_*_dev*.csv`.

**Phép so sánh đăng ký trước** (d = log score A − B; Holm trên 6 phép):

| | So sánh | mean d | KTC 95% | p | p_holm | Kết luận 5% | AU-A holdout |
|---|---|---|---|---|---|---|---|
| C1 | λ=0,995 vs λ=1 (+US+cal) | +0,0010 | [−0,0021; +0,0042] | 0,52 | 1,00 | không bác bỏ | không bác bỏ |
| C2 | tín hiệu Mỹ | +0,0025 | [−0,0003; +0,0053] | 0,085 | 0,25 | không bác bỏ | không bác bỏ (ở Úc là Mỹ + A-VIX) |
| C3 | hiệu chỉnh | +0,0344 | [+0,0238; +0,0450] | <0,0001 | <0,0001 | BEST tốt hơn | BEST tốt hơn |
| C4 | BEST vs GARCH-t | +0,0083 | [−0,0004; +0,0170] | 0,062 | 0,25 | không bác bỏ | không bác bỏ |
| C5 | BEST vs EWMA+cal | +0,0570 | [+0,0287; +0,0852] | 0,0001 | 0,0004 | BEST tốt hơn | cùng chiều, p_holm 0,48 |
| C6 | SMC-t vs SMC-N | −0,0002 | [−0,0011; +0,0006] | 0,59 | 1,00 | không bác bỏ | không bác bỏ |

**V1:** đạt, mean |d| = 0,00050 < 0,001 (λ=1, phép đã đăng ký). Với λ=0,995, không đăng ký, mean |d| = 0,00128, **vượt** 0,001. ESS nhỏ nhất 38–40 trên 4.000 hạt.

**Forgetting trước và sau hiệu chỉnh (mô tả, p thô).** Chênh lệch so với λ=1:

| Họ | λ=0,999 | λ=0,998 | λ=0,995 |
|---|---|---|---|
| cơ bản | +0,0031 (0,0004) | +0,0051 (0,0008) | +0,0069 (0,007) |
| +US | +0,0020 (0,006) | +0,0033 (0,009) | +0,0044 (0,051) |
| cơ bản +cal | +0,0010 (0,09) | +0,0018 (0,10) | +0,0024 (0,19) |
| +US+cal | +0,0005 (0,34) | +0,0009 (0,35) | +0,0010 (0,52) |

- Ở λ=0,995, lợi ích **giảm** 65% (cơ bản) và 76% (+US) sau hiệu chỉnh; mức giảm có ý nghĩa (+0,0044, p < 0,0001 và +0,0033, p = 0,0001). Không phải "biến mất".
- **Không phải cùng mẫu hình với AU-A.** Ở Úc dev, họ cơ bản chỉ cùng dấu (người phản biện báo p = 0,42), còn với tín hiệu Mỹ thì forgetting không giúp ngay cả khi chưa hiệu chỉnh (AU-A README 7i). AU holdout thì lẫn lộn: họ +US+IV chưa hiệu chỉnh có lợi ở λ=0,999 (+0,0045, p 0,004) rồi mất sau hiệu chỉnh, giống một phần; họ +US thì âm.

**Độ vững.**
- **VCI:** cùng kết luận ở C1–C5 (C1 −0,0006; C3 +0,032; C5 +0,057). VCI là thành phần của dữ liệu ghép nên không độc lập.
- **CafeF: không dùng làm bằng chứng.** Giá đóng cửa sai 01/02/2021 làm hỏng 2 quyết định được chấm (28 và 29/01/2021), và còn nằm trong c đến hết mẫu. Bỏ 2 quyết định đó: C1 −0,0017 (p 0,28), C3 +0,028 (p 0,0001), C4 +0,0156 (p 0,034), C5 +0,076 (p < 0,0001). Vì vậy câu "C5 không giữ được trên CafeF" là hệ quả của một giá sai.
- Bỏ 5 ngày có |d| lớn nhất, hoặc chỉ dùng những ngày đồng thuận: kết luận ở mức 5% không đổi; C5 bỏ-5-ngày giảm 39% (+0,035), C2 còn p 0,28, C4 còn p 0,16. Ở VN, cả 5 ngày bị bỏ của C3 và C5 đều có lợi cho BEST (C1, C2, C4: 4/5). C5 tập trung: 10/2.245 ngày đóng góp 60%; bỏ 20 ngày tốt nhất còn +0,014 (p 0,038). Nhãn đồng thuận chỉ xét giá đóng cửa.
- Theo năm: C3 dương ở cả 9 năm; C5 dương ở 8 trên 9 năm. Lợi ích của tín hiệu Mỹ dồn vào 2020 và 2022.

**MCS 90%** gồm 15 mô hình: mọi bản đã hiệu chỉnh trừ EWMA, cộng thêm GARCH-t. Mọi bản chưa hiệu chỉnh và EWMA bị loại.

**Giao dịch** (R3, 55 bps, chỉ mô tả):

| Mô hình | Sharpe | Sharpe − mua-giữ, CI 90% | Max DD | Vol |
|---|---|---|---|---|
| BEST | 0,438 | −0,019 [−0,128; 0,083] | −41,8% | 16,5% |
| GARCH-t | 0,442 | −0,015 [−0,130; 0,095] | −39,6% | 16,4% |
| EWMA | 0,417 | −0,040 [−0,134; 0,047] | −43,0% | 17,2% |
| SMC-t λ=1 | 0,439 | −0,017 [−0,124; 0,083] | −41,9% | 16,5% |
| Mua-giữ VN30 | 0,457 | | −48,1% | 19,4% |

Không mô hình nào có Sharpe cao hơn mua-giữ. Nhắm mục tiêu biến động giảm biến động và mức sụt giảm tối đa, nhưng lợi suất giảm 1,2 điểm %/năm (biến động giảm 3,0 điểm %, số của BEST). Câu trên chỉ đúng cho R3, 55 bps **và ngày bắt đầu chính**: với 2/5 ngày bắt đầu khác, BEST cao hơn mua-giữ (0,467 so với 0,457; 0,458 so với 0,449); trên mọi quy tắc và mức phí, 45/336 ô cao hơn mua-giữ (12 ô ở 55 bps), không dùng để chọn lại quy tắc.

**Tóm lại.** Trên VN30 dev, C3 và C5 có ý nghĩa. C2 và C4 cùng chiều nhưng không có ý nghĩa. C1 và C6 không bác bỏ H0; C1 không loại trừ được hiệu ứng +0,003, còn C6 loại trừ mọi hiệu ứng trên khoảng +0,001. Không quy thành tỉ lệ "lặp lại x/5".
- **C3** chủ yếu là sửa thang đo của một proxy lệch thấp. Lúc đăng ký, người làm tin ngược lại (0,85); tỉ lệ khởi động 1,53 chỉ được đọc sau khi đã in bảng điểm VCI. Vì vậy C3 mất vai trò phân biệt mà nó được đăng ký để có.
- **C5** so cả phân phối dự báo: EWMA+cal là Normal thuần. Cho EWMA một đuôi Student-t ước lượng nhân quả thì C5 còn +0,0115 (p 0,017 thô); so cả hai như Normal còn +0,018 (p 0,035).
- Holdout ≥ 2024 vẫn khóa.

## Đính chính báo cáo dev (2026-11-25)

Kiểm tra lại trên dữ liệu ≤ 2023 và sửa trực tiếp ở trên:
- Bảng lần chạy đầu bỏ trống C1, C4, C5 của CafeF dù đã có số; nay đã điền.
- Câu "không phép nào đổi chiều kết luận" quá mạnh: C5 trên CafeF không có ý nghĩa. (Phản biện vòng 1: đây là hệ quả của một giá sai, xem mục Độ vững.)
- 29/01/2021 chỉ có 2 nguồn, không phải 3.
- Đã kiểm chứng: mean(y²)/mean(proxy) trên 2012–2023 là 0,85 trước sửa, 1,446 sau sửa, và 1,447 nếu chỉ sửa 2 ngày nói trên. Vậy 0,85 do đúng 2 ngày này.
- 09/07/2019 mang nhãn "consensus" (nhãn chỉ xét giá đóng cửa), nên phép thử "chỉ ngày đồng thuận" không thể phát hiện lỗi giá cao/thấp.

## Phản biện vòng 1 (2026-11-25)

Ba người phản biện độc lập (dữ liệu và code; thống kê; phương pháp), chỉ đọc, dữ liệu ≤ 2023. Không thấy nhìn trước tương lai; C1–C6 được tính lại và khớp. Các số trong mục này tôi đã tự chạy lại, trừ chỗ ghi "người phản biện báo".

**Nguyên nhân của kết quả sai ở lần chạy đầu** (giá cao/thấp trung vị thô, sửa từng ngày):

| Sửa ngày | C1 (p) | C3 |
|---|---|---|
| không | +0,0102 (0,0002) | −0,0178 |
| chỉ 09/07/2019 | +0,0015 (0,38) | +0,0326 |
| chỉ 01/02/2021 | +0,0095 (0,0005) | −0,0134 |
| cả hai | +0,0010 (0,55) | +0,0346 |

Một ngày, 09/07/2019, gây ra C1 sai và đảo dấu C3. Người phản biện báo: gần như toàn bộ tác động đi qua c (c rơi từ 1,42 xuống 0,64 vào 07/2019); C4 và C6 chưa được tách.

**Lỗi dữ liệu còn sót, CHƯA sửa** (sửa sẽ là sai lệch 2):
- VCI có giá cao/thấp đọng từ ngày trước, lọt qua bộ lọc (25–27/12/2018 cùng 879,72/850,52; 01–02/11/2018 cùng giá thấp 874,06).
- CafeF lệch một ngày, gây phân xử sai ngày 02/04/2015 (chọn 577,66, là giá ngày 03/04; VCI ghi 576,13).
- Người phản biện báo: DNSE bị cắt cụt ở nhiều ngày và VN-Index của DNSE cùng bị, nên phân xử không độc lập; cách dự phòng khi thiếu khoảng giá cho proxy quá thấp (bản ghép dev không dùng đến); bản chỉ VCI chứa 2 ngày HOSE ngừng giao dịch 23–24/01/2018.
- Người phản biện báo: sửa tất cả các lỗi tìm được thì kết luận C1–C5 không đổi.

**Chưa giải quyết trước khi mở holdout** (tại thời điểm vòng 1; xem mục "Kế hoạch holdout" ngay dưới)**:** commit và tag code sau sửa (mọi bản ghi trong `trials.jsonl` đang trỏ 31f5383); chặn mở lần hai và ghi nhật ký trước khi in; ngày kết thúc và hash dữ liệu; quy tắc nếu LSEG đến; báo lỗi khi file độ vững thiếu hoặc cũ. Người làm đã biết kết quả holdout Úc 2024–2026 cùng giai đoạn, nên holdout VN không hoàn toàn mù.

**Nhật ký:** các bản ghi trước sửa trong `trials.jsonl` (dòng 1–4) đã bị thay thế bởi dòng 5–8.

## Kế hoạch holdout (viết 2026-11-25, sửa cùng ngày sau phản biện vòng 2; trước khi mở)

Thanh đã duyệt **3 nguyên tắc**: commit; không sửa thêm quy tắc dữ liệu và thêm phân tích độ nhạy; chờ LSEG đến 20/12 rồi mở bằng dữ liệu hiện có. Sau đó Thanh chọn phương án A cho LSEG (bên dưới). Các chi tiết dưới đây do trợ lý AI viết. Bản đầu (commit `881ebe5`) ghi "Thanh đã duyệt" cho toàn văn; điều đó không đúng.

Mọi thứ được viết **sau** kết quả dev và **trước khi** chạy gì trên dữ liệu VN từ 2024.

**Code.** Dự báo, điểm và backtest dev đến từ code ở `b8b16a3` (tag `dev-vn-a-deviation1`). Bảng thống kê dev được tạo lại bằng code sau đó, C1–C6 không đổi. Bản đóng băng để mở mang tag `pre-holdout-vn-a`, gắn sau phản biện vòng 3.

**Giai đoạn.** Quyết định từ 2024-01-01; dữ liệu dừng ở **2026-11-20**. Không tải lại. Hash của 5 file dữ liệu và 3 file dự báo dev, phiên bản thư viện và σ* nằm trong `holdout_plan.json`. Bản sao chỉ đọc ở `data/frozen_vn_a/` (không commit).

**Nguồn chính:** dữ liệu ghép với sai lệch 1. Không sửa thêm quy tắc, dù còn lỗi đã biết.

**LSEG (Thanh chọn phương án A, 2026-11-25): không thay nguồn chính trong mọi trường hợp.** Holdout mở bằng dữ liệu ghép, không trước 2026-12-20. LSEG, đến lúc nào cũng vậy, chỉ dùng cho phân tích bổ sung mô tả, chạy **sau** khi bảng chính đã có, và không thay bảng chính. Trước khi mở, không so LSEG với dữ liệu ghép trên ngày từ 2024. Quy tắc cũ ở `881ebe5` (LSEG thay nguồn chính nếu đạt ngưỡng) đã rút vì hỏng: áp vào CafeF trên dữ liệu ≤ 2023 nó cho "đạt" (99,4%; 99,8%; 99,97%), dù CafeF có 5 ngày lệch giá đóng cửa trên 1% và 2 ngày lệch giá cao/thấp trên 3%.

**Khóa** (`holdout_guard.py`, sửa sau vòng 2):
- bản ghi mở nằm trong thư mục git chung, không mất khi checkout, stash, clean hay dùng worktree; mất bản ghi mà còn dấu vết mở thì từ chối;
- kiểm tra ngày, code trùng tag, hash, phiên bản thư viện, tag không bị dời, một tiến trình tại một thời điểm;
- **preflight trước khi mở**, chỉ dùng dữ liệu ≤ 2023: 24 mô hình không phải SMC phải tái lập dự báo dev, σ* đúng, các nguồn có ngày 2026-11-20;
- giữ bản sao mọi file kết quả của mỗi bước.

Khóa chống nhầm lẫn, không chống người cố ý. Một bản clone mới không có bản ghi. Tag chỉ nằm trên máy, chưa có mốc thời gian bên ngoài.

**Thứ tự lệnh** (chạy từ nhánh đang dùng; không đổi hay thêm file .py trong `core/`, `vietnam/method1_bayes_forgetting/`, và trực tiếp trong `australia/`, `vietnam/` cho đến khi xong; thư mục con khác như `vietnam/method2_...` thì được):
1. `run.py --unseal-holdout` (lần mở)
2. `run.py --unseal-holdout --source vci --no-smc`
3. `run.py --unseal-holdout --source cafef --no-smc` (đã đăng ký nên vẫn chạy; **không dùng làm bằng chứng**)
4. `significance.py --split holdout --unseal-holdout`

**Nếu có sự cố:**
- Tiến trình chết: chạy lại đúng lệnh với `--resume-reason`.
- Lỗi code sau khi mở: chỉ được sửa lỗi gây dừng, không đổi mô hình, dữ liệu, phép so sánh, ngưỡng. Thứ tự: sửa code và `holdout_plan.json` (`frozen_tag` = tên tag mới; `amends` = hash đầy đủ từ `git rev-parse "<tag cũ>^{commit}"`; `amend_reason`) → commit → gắn tag mới → chạy lại, kèm `--resume-reason` nếu bước đó đã bắt đầu. Khóa từ chối nếu plan đổi ngày, hash dữ liệu, σ* hay phiên bản thư viện. Báo cáo là sai lệch.
- Không có ai chạy lại `run.py` dev trước khi mở: nó ghi đè file dự báo đã chốt hash. Nếu lỡ, lấy lại từ `data/frozen_vn_a/`.
- Dự báo dev trong lần chạy holdout (gồm SMC) lệch so với file đã lưu: bước 4 ghi và cảnh báo, không dừng; phép so sánh dùng mô hình đó được đánh dấu "không tái lập".

**Quy tắc kết luận:**
- Kết luận chính: chỉ C1–C6 trên dữ liệu ghép, Holm trên 6, so với **kỳ vọng ở bản đăng ký gốc**: C1 không khác, C2 BEST tốt hơn, C3 BEST tốt hơn, C4 không chắc, C5 BEST tốt hơn, C6 không khác. Kỳ vọng thực tế của người làm sau dev, ghi riêng: C3 dương; C5 dương nhưng nhiều khả năng không bác bỏ; còn lại không bác bỏ.
- V1 (λ=1) không đạt: C6 không được diễn giải.
- VCI hoặc mẫu độ nhạy khác dấu hoặc khác kết luận 5% với dữ liệu ghép: giữ bảng chính nhưng ghi phép đó là "không vững theo dữ liệu". Mẫu độ nhạy còn dưới 300 quyết định: chỉ báo số lượng.
- Không bác bỏ không được viết thành "bằng nhau".

**Công suất** (hiệu ứng, sai số và tương quan dev, 720 quyết định; lạc quan):

| | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---|---|---|---|---|---|
| p thô 5% | 0,07 | 0,16 | 0,95 | 0,19 | 0,61 | 0,06 |
| sau Holm | 0,02 | 0,06 | 0,84 | 0,07 | 0,37 | 0,02 |

Xác suất cả C3 và C5 cùng bác bỏ khoảng 0,32. Chỉ C3 có công suất đủ.

**Thêm vào, chỉ mô tả** (hậu nghiệm trên dev; chốt cho holdout): KTC 95%; độ nhạy dữ liệu; C5 với EWMA đuôi Student-t ước lượng nhân quả và với cả hai là Normal; R3 với 5 ngày bắt đầu. Kiểm định tương đương ở bản đầu đã bỏ: với C1 nó không thể đạt ở cỡ mẫu holdout, và biên ±0,003 không liên quan đến C6.
- Độ nhạy: bỏ quyết định t nếu có ngày nào trong t−5..t+2 "đáng ngờ": đóng cửa không đồng thuận, dưới 2 khoảng giá hợp lệ, hoặc hai nguồn lệch trên 1% ở giá cao/thấp. Cửa sổ bản đầu là t−4, sai một ngày. Không làm sạch được m và c, không bắt lỗi chung của hai nguồn, và bỏ sót lỗi nhỏ như 25/12/2018 (lệch khoảng 0,7%).
- Trên dev: bỏ 389/2.245 quyết định (62 ngày đáng ngờ), kết luận C1–C6 ở 5% sau Holm không đổi (C1 +0,0024; C2 +0,0018; C3 +0,0320; C4 +0,0096, p thô 0,056; C5 +0,0580, p_holm 0,002; C6 −0,0003).

**Các thay đổi sau đăng ký** (dòng 76 yêu cầu ghi mọi thay đổi):
1. bộ lọc giá cao/thấp (sai lệch 1);
2. CafeF bị loại khỏi vai trò bằng chứng, sau khi thấy kết quả;
3. chốt ngày kết thúc dữ liệu và ngày mở sớm nhất;
4. các phân tích thêm ở trên;
5. quy tắc kết luận và quy trình sự cố ở trên.

**Sau khi mở:** không sửa rồi chấm lại. Lỗi tìm thấy sau được chạy thành phân tích riêng, không thay bảng chính.

**Không hoàn toàn mù:** người làm đã biết kết quả holdout Úc 2024–2026, trùng giai đoạn và dùng cùng chuỗi Mỹ (ở đó R3 đứng sau mua-giữ).

**Nhật ký:** `trials.jsonl` dòng 9 và 10 là các lần chạy lại thống kê dev; C1–C6, MCS và giao dịch trùng dòng 8. Các bảng kiểm chứng ở vòng 1 và 2 được chạy bằng script tạm ngoài repo, không tái lập được từ repo.

## Phản biện vòng 2 (2026-11-25)

Hai người phản biện độc lập (code và khóa; tài liệu). Lỗi nghiêm trọng: bản ghi mở có thể mất qua checkout, stash hoặc worktree; quy tắc LSEG nhận cả CafeF. Lỗi lớn: kiểm tra tái lập chạy quá muộn, GARCH chỉ tái lập đến khoảng 1e-4 khi đổi cấu hình BLAS, 43/63 đột biến code không bị test bắt, công suất không qua Holm, kỳ vọng viết lại, thiếu quy tắc dừng, và các phát biểu đã sửa ở trên. Phần thống kê mới tính lại đều khớp.

## Phản biện vòng 3 (2026-11-25)

Một người phản biện độc lập, chỉ xem phần sửa sau vòng 2: không có lỗi chặn. Đã sửa: hash của plan phụ thuộc kiểu xuống dòng; quy trình sửa sau sự cố viết sai thứ tự; phạm vi đóng băng ghi thiếu; plan sửa đổi có thể đổi cả dữ liệu; file backtest và chẩn đoán SMC chưa được sao lưu; p_holm của C3 trên CafeF ở lần chạy đầu bị đổi sai từ 0,009 thành 0,010 theo báo cáo vòng 2 mà không kiểm tra (0,0093).

Thử đột biến của người viết (44 đột biến): test bắt 38; 6 chỗ lọt và các chỗ lọt đáng kể ở vòng 3 đã có test bổ sung. Chạy lại 18 đột biến (gồm 6 chỗ đó): bắt cả 18.
