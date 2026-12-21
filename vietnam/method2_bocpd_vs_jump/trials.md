# Nhật ký thử nghiệm VN-C (BOCPD so với jump model)

Kế hoạch khóa: `PLAN.md` (SHA-256 trong `PLAN.sha256`); khi §3–§6 và §8 khác nhau thì §8 thắng. File này ghi những gì đã làm, theo thứ tự thời gian, kèm mọi sai lệch và mọi chỗ kế hoạch chưa nói rõ mà code phải chọn một cách hiểu. Mỗi lần chạy trên dữ liệu thật còn có dòng trong `trials.jsonl`: từ vòng 1 mỗi lần chạy có một dòng `:start` (ghi trước khi làm gì, kèm mã băm PLAN đã kiểm tra và mã băm từng file `.py`) và một dòng `:end` (ghi trước khi in kết quả).

## Thứ tự thực hiện, và thứ tự bằng chứng

1. Viết code và test (giả lập, không dùng dữ liệu thật). Một lần chạy thử trên một chuỗi giả lập duy nhất để xem code có chạy và chạy mất bao lâu; kết quả đó không dùng để chỉnh gì.
2. Mô phỏng (6 cấu hình x 200 chuỗi, seed cố định), theo ý định là trước khi chạy dữ liệu thật. **Thứ tự này không kiểm chứng được từ nhật ký:** `trials.jsonl` ghi lần chạy dữ liệu thật số 1 lúc 17:03:48 UTC và bản ghi mô phỏng `vnc_simulation_200chains` lúc 17:04:22 UTC (ghi sau khi xong, và sau lần chạy thật); thời gian sửa file trong `results/first_run/` (00:17) chỉ là lúc copy. Tôi nhớ là mô phỏng chạy xong trước, nhưng không có bằng chứng ghi lại.
3. **Lần chạy dữ liệu thật thứ 1** (2026-11-25 17:03 UTC): `run.py`, `significance.py`, `economic.py`, mỗi script một lần. Kết quả giữ nguyên trong `results/first_run/`.
4. **Review bên ngoài (vòng 1).** Các reviewer đọc code và kết quả, và (xem mục dưới) tự nhìn thêm dữ liệu dev thật bằng script của họ.
5. **Sửa lỗi theo review, rồi chạy lại dữ liệu thật lần 2** (2026-11-26, lý do ghi trong `trials.jsonl`: "review round 1 fixes"). Kết quả lần 2 nằm trong `results/round1/`.
6. **Review bên ngoài (vòng 2), sửa lỗi, rồi chạy lại dữ liệu thật lần 3** (2026-11-26 00:40 UTC, lý do "review round 2 fixes"). Kết quả lần 3 nằm trong `results/` (hiện hành); lần 2 nằm trong `results/round1/`, lần 1 trong `results/first_run/`. Lần 3 giống lần 2 từng bit, trừ cột mới `outcome_end` của `signals_daily.csv`.
7. **Review bên ngoài (vòng 3), sửa test và tài liệu, không chạy lại dữ liệu thật** (2026-11-26). Chỉ thêm/sửa test và README/trials.md; không đổi code mô hình hay đầu ra, nên không có lần chạy thật thứ 4 (xem mục "Vòng review 3").

Điều quan trọng về thứ tự bằng chứng: **lần chạy 1 đã cho ra các con số trước khi review**, nên mọi quyết định sửa ở vòng 1 được đưa ra sau khi người sửa đã biết các con số thật. Để giữ sạch: người sửa lỗi không đổi **bất kỳ cài đặt mô hình nào** (H, ν, lưới, họ λ, đặc trưng, ngưỡng 0,7/0,3, số khởi tạo, lịch refit, phí) vì kết quả; chỉ sửa lỗi code, sửa cách tính cho đúng với PLAN, và thêm bảng mô tả (đánh dấu "post hoc"). Mọi chênh lệch giữa lần 1 và lần 2 được giải thích bên dưới. Những gì người đọc sau này nên tin ít hơn: các bảng post hoc, vì chúng được chọn sau khi đã thấy kết quả.

## Cách hiểu kế hoạch ở những chỗ chưa rõ (đã chọn, không đổi theo kết quả)

Các điểm dưới đây là chỗ PLAN.md chưa nói rõ hoặc mơ hồ. Chọn lúc viết code, trước khi thấy kết quả thật; không đổi sau đó (trừ các chỗ ghi "sửa ở vòng 1", là sửa lỗi cài đặt, không phải chọn lại).

1. **Chỉ số thời gian.** Mô hình làm việc với chuỗi y_0..y_{M-1} (M = 2974 lợi suất, y_0 là 2012-02-07); "ngày quyết định t" là chỉ số của lợi suất y_t (đóng cửa ngày t), dự báo y_{t+2}. Quyết định tính từ 2015-01-01 (chỉ số 727), kinh tế từ 2017-01-01 (chỉ số 1226). Ngày giao dịch cuối được chấm: 2023-12-27 (kết thúc kỳ nắm giữ 2023-12-29). 2.245 ngày được chấm.
2. **Lưới BOCPD-N.** Lưới log σ của BOCPD-N là lưới của BOCPD-t cộng ½·log(5/3) (PLAN §8.7 "lưới dịch tương ứng"): hai lưới cùng đại lượng phương sai. Đọc "0,15% đến 8%" là khoảng của s (tham số scale t).
3. **Prior lưới.** Prior log s ~ Normal(m0 hiệu chỉnh, 0,6²) được rời rạc hóa bằng cách lấy mật độ tại các điểm lưới rồi chuẩn hóa tổng bằng 1 (không nhân độ rộng ô; lưới đều nên như nhau). m0 dùng 250 ngày đầu (có cả trong likelihood); vì vậy "không look-ahead" chỉ đúng cho ngày ≥ 249, và test no-look-ahead của BOCPD bắt đầu từ T0 = 249. Chấm điểm từ 2015 nên không rò rỉ.
4. **Trung vị hậu nghiệm cho s_ref.** Dùng trung vị của phân phối lọc π_t (s_t | y_{0..t}), tính từ CDF tuyến tính trong ô; s_ref(t) là trung vị chạy của các trung vị đó từ 2013-01-01. P(s_{t+2} > s_ref) tính từ trọng số hai bước. Trước 2013-01-01 trạng thái hysteresis giữ "long".
5. **Hysteresis và luật 0,5.** Trạng thái bắt đầu long ở ngày đầu tiên của chuỗi, chạy liên tục qua 2013–2016; từ 2017 thì chiến lược "bắt đầu từ cash" nghĩa là vị thế trước 2017 coi như 0 để tính phí nhập lệnh (core.backtest.run). BOCPD tín hiệu chỉ tính cho BOCPD-t trên dữ liệu thật; BOCPD-N chỉ xuất hiện trong mô phỏng.
6. **GARCH.** (a) Refit neo ở ngày thứ 500 (chỉ số 499), mỗi 21 ngày; tham số cố định giữa hai lần refit, phương sai tiếp tục bằng đệ quy với dữ liệu mới. (b) Phương sai điều kiện cuối cửa sổ lấy từ `conditional_volatility` của arch. (c) **GARCH-t5 — sửa ở vòng 1.** Lần 1: dùng đường phương sai của GARCH-t (ν tự do) rồi chấm bằng t chuẩn hóa ν = 5, không fit lại. Từ lần 2: **fit lại thật** omega, alpha, beta với ν cố định 5 (lớp con `StudentsT` của arch, ν bị ép vào [5−1e−6, 5+1e−6]), đường phương sai lấy từ fit đó. Đây đúng với PLAN §8.8 ("ν = 5 cố định") hơn. Mô tả, ngoài Holm. Test so sánh với `arch` horizon 2 và kiểm tra tối ưu cục bộ. (d) Nếu một lần refit hỏng thì giữ tham số cũ; từ vòng 1 còn đếm số fit có cờ hội tụ ≠ 0 (kết quả lần 2: 0 trên 118 fit cho cả GARCH-t và GARCH-t5, và 0 lần hỏng).
7. **HMM.** Phân phối trạng thái đầu là phân phối dừng của ma trận chuyển (cố định luật, không ước lượng thêm, nên EM là gần đúng EM, và log-likelihood không đảm bảo tăng đơn điệu). **Sửa ở vòng 1:** EM giữ **lần lặp tốt nhất** (log-likelihood cao nhất trong các tham số đã tính), thay vì lần lặp cuối. Tolerance 1e−6 áp lên log-likelihood tổng. Sau mỗi lần refit, xác suất lọc của các ngày trong khoảng 21 ngày đó tính với tham số mới từ đầu chuỗi (chỉ dùng dữ liệu ≤ ngày đó); ngày cũ giữ giá trị lọc tại thời điểm của chúng. Trung bình trượt 10 ngày có `min_periods=1`.
8. **JM.** (a) Hàm mục tiêu ½‖x−μ‖² + λ·số lần nhảy. (b) Nhãn ban đầu của DP trực tuyến: không phạt ở ngày đầu cửa sổ. (c) λ-CV: mỗi λ có đường vị thế riêng, tính bằng suy luận online với lần refit đang có hiệu lực tại mỗi ngày (cùng lịch refit cho mọi λ), nên đường đó không dùng thông tin tương lai; CV ở ngày đầu tháng t đánh giá các quyết định s ∈ [t−501, t−2] (500 quyết định, ≥ 2 điểm), bắt đầu từ cash tại điểm đầu có vị thế. (d) λ=50 của JM-fix/JM-vol không thuộc lưới CV {5,15,35,70,150}. **Sửa ở vòng 1:** nếu mọi λ của lưới có Sharpe −∞ thì PLAN §8.4 nói dùng λ = 50; code cũ gọi `paths[50]` không tồn tại (KeyError). Giờ `jm_cv` nhận đường λ = 50 làm `fallback` (không phải ứng viên CV). Trên dữ liệu thật tình huống này **không xảy ra** (lần 1 và lần 2 giống hệt: 84 tháng chọn 5/15/35/70/150 lần lượt 16/17/24/18/9), nên sửa này không đổi kết quả. (e) Một lần fit chỉ dùng một trạng thái → long cả giai đoạn đó (kết quả thật: 0 trong 19 cho λ = 50). (f) Lợi suất trung bình "trong mẫu fit" dùng y_t cùng ngày với nhãn t của cửa sổ fit. (g) Trong CV và giao dịch, phí 55 bps khứ hồi; λ chọn dùng cho mọi mức phí. (h) JM-CV trước 2017 được điền 0 (cash) trong file tín hiệu để dịch trễ không sinh NaN; kinh tế chỉ dùng từ 2017. (i) 10 khởi tạo k-means++ lấy nghiệm tốt nhất trong 10, **không phải tối ưu toàn cục**.
9. **Nhãn JM trong mô phỏng A (kỳ vọng 0)** hiểu là: bear = trạng thái có tâm lớn hơn ở đặc trưng 0 (EWM downside deviation); JM-vol: bear = log-vol cao hơn (cả A và B); mô phỏng không có thay đổi chế độ ("nochange") dùng luật nhãn A. Phương sai chuỗi không đổi σ = 1,0%.
10. **Vol-target.** σ* = độ lệch chuẩn mẫu (ddof 1) của y đến 2014-12-31 (727 lợi suất). Vị thế vol-target tính trên đoạn từ 2017-01-01 (bắt đầu từ cash tại đó).
11. **Độ trễ k (sửa ở vòng 1).** Lần 1: tín hiệu của mỗi chiến lược được dịch trên toàn lịch sử rồi mới cắt từ 2017, nên các chiến lược đang long ở cuối 2016 (BOCPD, HMM) không bắt đầu từ cash, còn B&H thì có; hằng số exposure không được dịch. Từ lần 2: **mọi chiến lược cắt từ 2017-01-01 trước, rồi dịch k ngày** (k ngày đầu là cash, như nhau cho tất cả, kể cả B&H, vol-target và hai chiến lược tỉ trọng hằng). Đếm số lần chuyển thống nhất: **tính cả lần vào lệnh từ cash** (trước đây `run.py` không tính, `economic.py` có tính; số "chuyển/năm" trong `diagnostics.json` của BOCPD/HMM vì vậy tăng khoảng 0,14, đúng một lệnh vào trong 7 năm).
12. **Phí hòa vốn.** Định nghĩa: mức phí một chiều (bps) làm lợi suất năm hóa sau phí của chiến lược bằng của B&H (cùng mức phí), nghiệm bằng brentq trong [0, 1000]; "không xác định" (NaN) nếu lợi suất gộp ≤ B&H, turnover ≤ B&H, hoặc không cắt trước 1000 bps.
13. **M1.** "BEST" = mô hình VN-A có điểm log trung bình cao nhất trên cả bảng dev (chọn sau khi biết kết quả, nên lạc quan). Khớp theo ngày quyết định; y_next lệch tối đa 0,0 (kiểm tra 1e−10 qua).
14. **DM.** `core.stats_tests.dm_test(h=2)` đã có HLN; p hai phía từ t(T−1). Bootstrap dừng cho trung bình d là độ nhạy (B = 10.000, khối 21, p "tâm hóa"). **Sửa ở vòng 1:** p bootstrap = (1 + k)/(B + 1) (không bao giờ bằng 0); các giá trị đổi rất ít (ví dụ D4: 0,0022 → 0,0023).
15. **Mô phỏng.** REF_START = 230 (vị trí của 2013-01-01 trong chuỗi thật), m0 từ 250 ngày đầu của mỗi chuỗi mô phỏng. Hằng số này lấy từ dữ liệu thật (chỉ số ngày), không phải kết quả.
16. **Không làm:** MCS; PIT/coverage; Holm cho kinh tế (không thuộc kế hoạch).

## Sai lệch so với PLAN.md

- **L1 (GARCH-t5)**: lần 1 là xấp xỉ (mục 6c). **Đã sửa ở vòng 1** thành fit lại thật với ν = 5; không còn sai lệch này trong kết quả lần 2.
- **L2 (không có JM-CV trong mô phỏng)**: kế hoạch §6 liệt kê JM-fix, JM-vol, HMM, BOCPD; JM-CV không được mô phỏng (đúng kế hoạch, ghi lại để rõ).
- **L3 (tolerance HMM)**: giữ tol 1e−6 tuyệt đối trên log-likelihood tổng như kế hoạch; chạy chậm với chuỗi không có điểm đổi (EM tới 500 vòng) nên mô phỏng mất khoảng 45–60 phút.
- Không có sai lệch nào trong thiết lập dữ liệu thật so với thiết lập mô phỏng (§8.15).
- **Thêm sau khi thấy kết quả (post hoc, không có trong PLAN):** cột `ph_*` của `simulation_summary.csv`; bảng `economic_posthoc_*.csv` (so với tỉ trọng hằng, từng năm, λ được chọn và Sharpe cố định theo λ "ex post", tóm tắt cụm JM mỗi lần refit); `results/jm_refit_diagnosis.csv`. Tất cả mô tả, không dùng để chỉnh gì, và không đưa vào Holm.

## Vòng review 1: các nhận định đã kiểm tra

Mỗi nhận định được kiểm tra trên code và dữ liệu trước khi sửa. Kết quả: **tất cả các nhận định về lỗi code đều đúng**; không có nhận định nào bị bác. Với mỗi cái ghi cả tác động lên kết quả thật.

| # | nhận định | kiểm tra | sửa | tác động lên dữ liệu thật |
|---|---|---|---|---|
| 1 | `jm_cv` lỗi KeyError khi mọi Sharpe = −∞ | đúng: `paths` chỉ có λ ∈ lưới, `cv_select` trả 50 | đường λ = 50 làm `fallback`; test qua `jm_cv` | không (tình huống không xảy ra) |
| 2 | loader/khách đọc file nhận đường dẫn và mã băm, không bắt NaT, sắp xếp, trùng ngày, ngày > 2023-12-31 ở `outcome_end`, `low ≤ high`; VN-A không ghim mã băm | đúng | loader công khai không nhận tham số; `_load` riêng cho test; ghim SHA-256 của file VN-A (bằng giá trị `data_sha256` trong `holdout_plan.json`, test so sánh); đọc file kết quả qua `read_results` có cùng kiểm tra | không |
| 3 | logging chạy sau khi xong, không ghi mã băm PLAN và code | đúng | `provenance.py`: bản ghi `:start` trước mọi việc (kiểm tra PLAN.sha256, mã băm từng `.py`), bản ghi `:end` trước khi in; `simulate.py` cũng tự ghi | không |
| 4 | `run.py` không tách được phần tính thuần để test | đúng | `build_forecasts`, `build_signals`, `build_scores` thuần, có test "ghép ngày" | không |
| 5 | mô phỏng chỉ có metric của kế hoạch, dễ bị đọc quá mức | đúng | giữ metric kế hoạch, thêm cột `ph_*` (mô tả, post hoc): tỉ lệ đã ở trạng thái đích, độ trễ và bỏ lỡ có điều kiện đang ở trạng thái sai, kiểm duyệt đoạn cuối, báo động giả theo **năm chế độ thấp**, tỉ lệ cash khi chế độ thấp | mô phỏng chạy lại cùng seed |
| 6 | GARCH-t5 không fit lại thật | đúng (mục 6c) | fit lại với ν cố định | GARCH-t5: log score 3,1320 → 3,1318; QLIKE 0,4873 → 0,5092. Các mô hình khác không đổi |
| 7a | độ trễ: chiến lược không bắt đầu từ cash đồng nhất; ConstExposure không dịch | đúng (mục 11) | sửa | Sharpe lag ≥ 1 của BOCPD-hysteresis, BOCPD-half, HMM2, ConstExposure đổi nhẹ (xem bảng dưới); lag 0 không đổi |
| 7b | đếm số lần chuyển không thống nhất | đúng (mục 11) | một hàm `signals.switches_per_year` | `diagnostics.json`: +0,14 chuyển/năm cho tín hiệu bắt đầu long |
| 7c | p bootstrap có thể bằng 0 | đúng | (1+k)/(B+1) | p_boot đổi ≤ 1e−4 |
| 7d | EM của HMM trả lần lặp cuối, có thể kém hơn | đúng: EM không đơn điệu vì phân phối đầu cố định; EM xuất phát từ cực đại thật của likelihood sẽ đi tới điểm cố định có log-likelihood thấp hơn (ví dụ giả lập: −1375,58 so với −1375,48) | giữ lần lặp tốt nhất | HMM2-N: log score 3,1148 → 3,1146; tín hiệu HMM2 đổi đúng 1 ngày (2020-12-30) |
| 7e | cờ hội tụ GARCH không được kiểm | đúng | đếm `n_nonconv` | 0/118 (cả t và t5) |
| 8 | thiếu bảng mô tả (so với hằng số, từng năm, λ, cụm JM) | đúng | thêm, đánh dấu post hoc | không áp dụng |

## Vòng review 2: các nhận định và cách xử lý

Đã kiểm tra từng nhận định trước khi sửa; không có nhận định nào bị bác. Điểm nào số liệu khác chút so với lời reviewer cũng ghi ở đây.

| # | nhận định | kiểm tra | xử lý |
|---|---|---|---|
| 1 | README nói JM "bear" là bộ lọc xu hướng và "giải thích" cash 67–68% | tính lại từ `jm_refit_diagnosis.csv`, 15 lần refit từ 2016-08-09: JM-fix tỉ số 1,09 (<1: 5/15), λ=5 1,27 (1/15), λ=15 1,20 (3/15), JM-CV dùng λ=5/15 trong 33/84 tháng; JM-vol cash 68% | sửa README và mục "Điều đáng ngờ" |
| 2 | thứ tự thời gian | đúng: mô phỏng ghi 17:04:22 sau run 1 17:03:48; mtime `first_run` là lúc copy | tách danh sách test, ghi rõ không kiểm chứng được |
| 3 | mô phỏng chạy lại khác "50 chuỗi" | **245**, không phải 244 nếu tính cả độ trễ (244 ở mức chuỗi + 1 chuỗi chỉ lệch độ trễ 17→16) | ghi cả hai số; thêm hàng mô phỏng vào bảng đối chiếu |
| 4 | "kiểm duyệt cuối chuỗi không phải vấn đề" | đúng với BOCPD; với JM-fix bỏ đoạn cuối làm tỉ lệ bỏ lỡ lần giảm tăng (switch_t5_A: 21,2% → 24,8%) | sửa README |
| 5 | thiếu test đầu-cuối cho `main()` và nhiều hằng số | đúng | `run.assemble` (thuần), `test_vn_c_assemble.py`; mutant của reviewer chạy lại |
| 6 | "cao hơn thường lệ gần đây" | đúng, sai chính xác | "cao hơn trung vị chạy từ 2013" |
| 7–15 | các lỗi bảng đối chiếu, `--reason` của simulate, "chỉ N và t5", kiểm tra sắp xếp trong `read_results`, `outcome_end` trong `signals_daily.csv`, SHA-256 đầu vào, câu về lag, thuật ngữ, CI tỉ trọng hằng | đều đúng (HMM2−B&H là −0,02, không phải +0,02) | đã sửa; từ điển ngắn trong README; `assert` trong `run.py` thành `raise ValueError` |

Mã đổi ở vòng 2 **có thể đổi đầu ra** (thêm cột), nên chạy lại dữ liệu thật một lần cho mỗi script (lý do "review round 2 fixes"); đối chiếu với `results/round1/`: mọi file giống hệt (đến từng bit trên mọi cột số) trừ cột mới `outcome_end` trong `signals_daily.csv`.

## Vòng review 3: nhận định và cách xử lý

Reviewer vòng 3 **không tìm thấy lỗi chặn (blocking)** trong code hay kết quả. Họ chạy 24 mutant của riêng họ (file kết quả của reviewer liệt kê **11/24 sống sót**: 01, 02, 05, 08, 09, 11, 12, 13, 18, 23, 24; lời báo ban đầu cho tôi là 8/24, tôi ghi cả hai con số vì không thể đối chiếu). Sống sót nghĩa là bộ test chưa bảo vệ chỗ đó, không phải code sai. Đã kiểm tra từng cái, **tất cả đều là lỗ hổng test thật, không có mutant tương đương**, và sửa bằng test (không đổi code, không chạy lại dữ liệu thật):

| mutant sống sót | test mới |
|---|---|
| 23, 24: `economic.main` / `significance.load_forecasts` bỏ `outcome_end` khỏi `date_cols` | `test_vn_c_guards.py`: thư mục RESULTS tạm có `outcome_end` = 2024-01-02, phải báo lỗi "after 2023-12-31" (`economic.main`, `significance.load_forecasts`, `load_scores`, `significance.main`; kèm test đối chứng file hợp lệ đi tới bước tính toán) |
| 13: `first_dec` + 1; ngày biên | `test_vn_c_assemble.py`: `dates[first_dec-1] < 2015-01-01 <= dates[first_dec]`, tương tự `ref_start` (2013-01-01) và `econ` (2017-01-01); ngày dự báo đầu tiên đúng bằng 2015-01-01 và tín hiệu đầu tiên 2016-12-05; lịch có ngày lễ đúng vào ngày biên |
| (hai kiểm tra cũ yếu) | dòng đếm dự báo (vòng tròn: dùng `first_dec` để kiểm `first_dec`) thay bằng đếm độc lập theo lịch; dòng "tín hiệu thuộc {0,1}" luôn đúng thay bằng kiểm tra thật (mọi cột trừ VolTarget chỉ nhận 0/1, VolTarget trong [0, 1]) |
| 01, 02: cận của `build_forecasts` (`<` thành `<=`; cận 2015 nới ra) | `outcome_end` đúng bằng 2024-01-01 bị từ chối, 2023-12-31 được nhận; quyết định đúng 2015-01-01 được nhận, 2014-12-31 và một quyết định trong 2014 bị từ chối |
| 05: kiểm tra NaN bắt đầu từ `econ`+1 | NaN đúng tại chỉ số `econ`, `end`-1 và giữa chừng bị phát hiện; NaN tại `econ`-1 (cash) và ngoài lát cắt thì được phép |
| 12: chẩn đoán lưới 600 dùng nhầm lưới 300 | chạy `run.main` trên dữ liệu giả lập với một "gián điệp" làm tín hiệu lưới 600 khác lưới 300 đúng ở mỗi ngày thứ 4; mức khớp trong `diagnostics.json` phải đúng bằng giá trị biết trước |
| 18: `read_results` cho phép ngày bằng nhau trong cùng một khóa | ngày bằng nhau dưới các khóa khác nhau được nhận; trong cùng một khóa (khác cột `r`) bị từ chối |
| 08, 09, 11: danh sách đầu tháng cho JM-CV dài hơn một ngày; `t_end` của JM = M-1; `ref_start`+1 của BOCPD | `test_vn_c_assemble.py`: lịch mà ngày chỉ số M-2 là ngày đầu tháng; kiểm tra danh sách đầu tháng và `t_end` truyền cho `_jm` so với tính độc lập; tín hiệu BOCPD (chính, hai hazard phụ) bằng `bocpd_signal(kết quả, ref_start)` với `ref_start` là ngày 2013-01-01 |

Sau các test mới: **24/24 mutant của reviewer vòng 3 bị bắt** (chạy lại trên bản copy tạm); tập 54 mutant vòng 2: 53/54 (vẫn chỉ "02 bỏ ép long trước ngày tham chiếu", tương đương như trên); tập 132 mutant vòng 1: 131/132 (vẫn chỉ phí hòa vốn, tương đương). Đây vẫn chỉ là ba tập mutant cụ thể. Có 20 test mới (18 trong `test_vn_c_guards.py`, 2 trong `test_vn_c_assemble.py`) và các assert thêm vào test cũ; bộ test VN-C 276 test, toàn repo 373 test, xanh.

Tài liệu vòng 3 (README): các số trong phần mô phỏng tính lại từ `results/simulation_summary.csv` và `forecasts_daily.csv` rồi sửa: JM-fix "đã ở cash" 39–47% (trước ghi 35–47%), độ trễ lần tăng 23–29 ngày (22–29), bỏ lỡ lần tăng 31–40% (30–40%); JM-vol độ trễ lần giảm 55–58 (54–58), bỏ lỡ 17–20% (15–20%); p (lag 21) của D2 là 0,079 (0,080); phần của 2018 + 2020 trong D2 là 73% theo tổng chênh lệch từng ngày (trước ghi "khoảng 2/3"); đoạn kiểm duyệt cuối chuỗi bỏ câu "các mô hình khác chưa được kiểm tra riêng" và thêm JM-vol 12,8% → 14,0% (switch_N_A), HMM2 3,5% → 4,1%, kèm nhận xét rằng Bảng 1 đánh giá thấp tỉ lệ bỏ lỡ của JM; thêm từ điển cho người mới học Bayes (prior, likelihood, posterior, bộ lọc, run length, hazard, log score, QLIKE, hysteresis, Sharpe, MDD, Student-t so với Normal). Dải số nói trên là dải qua ba cấu hình switch_N_A, switch_t5_A, switch_t5_B đã hiện trong Bảng 2; cấu hình switch_N_B không có trong bảng README (tính cả nó thì dải rộng hơn một chút, ví dụ JM-fix đã ở cash 35–47%).

## Đối chiếu lần chạy 2 với lần 1 (`results/first_run/`)

Đã so từng file. **Giống nhau đến 1e−12:** mọi dự báo và điểm của STATIC-t, BOCPD-N, BOCPD-t (cả hai H phụ), EWMA-N/t, GARCH-t; `y_next`, `proxy_next`, `outcome_end`; tín hiệu của BOCPD, JM-CV, JM-fix, JM-vol, vol-target; `jm_cv_lambda.csv`; `m1_vn_a.csv`; toàn bộ D1–D4 (trừ p_boot, xem dưới); bootstrap Sharpe và phí hòa vốn của mọi chiến lược trừ HMM2. **Khác, và giải thích:**

| file | khác gì | vì sao |
|---|---|---|
| `forecasts_daily.csv`, `density_summary.csv` | GARCH-t5: log score 3,1320 → 3,1318, QLIKE 0,4873 → 0,5092, mean_vol 0,1802 → 0,1865 | fit lại thật với ν = 5 (mục 6c) |
| | HMM2-N: log score 3,1148 → 3,1146 (chênh trung bình |d| = 0,0014 mỗi ngày, lớn nhất 0,049), QLIKE 0,5171 → 0,5175 | EM giữ lần lặp tốt nhất (mục 7) |
| `signals_daily.csv` | HMM2 khác ở đúng 1 ngày (2020-12-30); 5 cột mới `JM-lam*` | như trên; cột mới là đường λ cố định, để làm bảng ex post |
| `dm_main.csv` | chỉ `p_boot` (≤ 1e−4) | quy tắc (1+k)/(B+1) |
| `dm_all_models.csv`, `dm_qlike.csv`, `dm_yearly.csv` | chỉ các dòng/cột của GARCH-t5 và HMM2-N | như trên |
| `economic_table.csv` | HMM2 Sharpe: 0,20 → 0,18 (15 bps), 0,14 → 0,12 (27,5 bps), 0,011 → −0,009 (55 bps); tỉ lệ cash 0,2761 → 0,2766; thêm 3 hàng `ConstExposure-JMCV` (một cho mỗi mức phí; Sharpe 0,511 / 0,510 / 0,508) | HMM2: 1 ngày tín hiệu; hàng mới: tỉ trọng hằng bằng exposure trung bình của JM-CV |
| `economic_lag.csv` | thêm 4 hàng `ConstExposure-JMCV` (lag 0/1/4/9: 0,510 / 0,508 / 0,503 / 0,505); HMM2 đổi ở mọi lag (lag 0: 0,142 → 0,122); lag ≥ 1: BOCPD-hyst 0,92/0,97/0,64 → 0,92/0,96/0,63 (lag 1/4/9: 0,9224→0,9173; 0,9729→0,9575; 0,6423→0,6326), BOCPD-half, HMM2, ConstExposure đổi nhẹ; B&H, VolTarget, JM-* không đổi | mục 11 (mọi chiến lược bắt đầu từ cash đồng nhất). JM-CV (điền 0 trước 2017) và vol-target (bắt đầu từ cash) là cash theo cấu tạo; JM-fix và JM-vol tình cờ đang ở cash cuối 2016 nên cũng không đổi |
| `economic_boot.csv` | chỉ hàng `HMM2 - B&H`: diff −0,368 → −0,388 (tức −0,02), khoảng [−0,96; 0,23] → [−0,97; 0,20]; thêm hàng `ConstExposure-JMCV - B&H` (diff = 0 đến sai số máy) | 1 ngày tín hiệu HMM2 |
| `simulation_summary.csv`, `simulation_chains_daily.csv`, `simulation_events_daily.csv` | **Mô phỏng chạy lại cùng seed.** Giống hệt ở mọi cột cũ của BOCPD-N, BOCPD-t, JM-fix, JM-vol. HMM2 (6 dòng tóm tắt): 244/1.200 chuỗi khác ở ít nhất một thước đo mức chuỗi (số chuyển/năm, báo động giả/năm, tỉ lệ cash); 245 nếu tính thêm 1 chuỗi (switch_t5_B, chuỗi 149) chỉ lệch một độ trễ (17 → 16 ngày); 121 chuỗi có sự kiện đổi độ trễ. Các cột `ph_*` và 4 cột mức chuỗi mới (`n_false_alarms`, `low_years`, `low_days`, `cash_low_days`) là cột thêm | EM giữ lần lặp tốt nhất (mục 7) |
| `diagnostics.json` | thêm khóa; `switches_yr` BOCPD/HMM +0,14 | mục 11; không có khác biệt bất ngờ |

**Không có khác biệt bất ngờ.** Mọi chênh lệch đều khớp một thay đổi code đã dự kiến ở trên. Kết luận của lần 1 không đổi: D1 thắng, D2 không qua Holm (0,143), D3 ≈ 0, D4 thua (Holm 0,015); BOCPD-hysteresis Sharpe 0,99, JM-CV 0,83, chênh +0,16, CI [−0,89; 1,20].

## Kiểm thử (vòng 1)

- Bộ test VN-C viết lại theo hướng "golden test" so với cài đặt độc lập (vòng lặp python thuần, pandas, `arch`, scipy): `tests/test_vn_c_{bocpd,data,economics,golden_models,models,nolookahead,pipeline}.py`. Dữ liệu giả lập; chỉ băm (không đọc nội dung) hai file thật đã ghim.
- **No-look-ahead** tham số hóa theo ngày refit và các ngày kề (T0 = 268/269/270, 394–396, 520–522, 646/647 cho JM; 198–200, 219–220, 241, 262 cho GARCH/HMM; đầu tháng cho λ-CV), và so cả đại lượng liên tục bên trong (tham số GARCH/HMM, mu/sd, centroid, bear, đặc trưng chuẩn hóa). Cần thiết vì lỗi "refit nhìn trước 1 ngày" chỉ lộ khi T0 trùng đúng ngày refit.
- **Danh sách test, theo thời điểm.** *Trước lần chạy thật số 1:* 52 test (dữ liệu giả lập; xem dòng 0 trong bảng lần chạy). *Thêm ở review vòng 1:* bộ test viết lại (golden test, no-look-ahead theo ngày refit, đột biến), thành 230 test VN-C. *Thêm ở review vòng 2:* `test_vn_c_assemble.py` (ghép đầu-cuối bằng `run.assemble`, hằng số ghim, đưa dây nối cột, GARCH hỏng, sàn HMM, phần trăm bootstrap, mô phỏng) và vài test nhỏ cho `read_results`, `outcome_end`, `input_hashes`, `--reason`.
- **Mutation testing (vòng 1)** với 132 biến đổi cố ý trên bản copy tạm: 77 từ file của reviewer trước (các chuỗi code đã được chuyển cho khớp code mới) và 55 viết thêm cho phần mới. Với bộ test cũ reviewer báo 58/77 sống sót; với bộ test mới **131/132 bị bắt** (99,2%). Biến đổi sống sót duy nhất: bỏ điều kiện `turnover ≤ B&H` trong `breakeven_cost_bps`. Nó **tương đương**: khi lợi suất gộp > B&H và turnover ≤ B&H thì chênh lệch sau phí tăng theo phí nên không có điểm cắt, và nhánh `f(1000) > 0` trả NaN y như nhánh bị bỏ. Lần chạy đầu (122 mutant, trước khi thêm 10 mutant cuối) có 9 sống sót; sau khi bổ sung test (mỗi test kiểm tra một tính chất của code, không viết riêng cho từng mutant) còn 2 trên 132, rồi sửa test tóm tắt mô phỏng (trung vị và trung bình trùng nhau trong ví dụ cũ) còn 1 tương đương.
- `tests/test_holdout_lock.py` **được sửa riêng, ngoài phần việc của VN-C**: kiểm tra import (`test_code_paths_cover_everything_the_analysis_imports`) giờ chạy trong một tiến trình con. Lý do: test VN-C import `vietnam.method2_bocpd_vs_jump.*` vào cùng tiến trình pytest nên làm `sys.modules` có thêm module của phương pháp khác, khiến test đó (đòi mọi module import chỉ nằm trong `core/` hoặc method1) báo lỗi sai. Đây là sửa test, không đổi logic của khóa VN-A.

- **Mutation testing (vòng 2)**, chạy trên bản copy tạm sau khi sửa code và thêm test. Tập 1 (132 mutant, `mut_r1.py`): 131 bị bắt, 1 sống sót (`breakeven_cost_bps`, tương đương như trên). Tập 2 (54 mutant của reviewer vòng 2, `mutX.py`): 53 bị bắt; với bộ test trước vòng 2 chỉ 33/54. Sống sót: "02 hyst pre-ref not forced long" (`w_h[:ref_start] = 1.0` bị bỏ): tương đương, vì NaN được thay bằng 0,5 nên hysteresis không rời trạng thái long ban đầu. Đây là hai tập mutant cụ thể, không chứng minh bộ test đầy đủ. Tập 2 chạy với bộ test trước khi thêm vài test nhỏ cuối (`read_results`, `outcome_end`, `input_hashes`, `--reason`), không có mutant nào trong tập 2 nhắm vào các chỗ đó. Bộ test đầy đủ: 254 test VN-C, 351 test toàn repo.

## Việc reviewer đã tự làm thêm với dữ liệu dev thật (cần ghi để tính bậc tự do)

Theo ghi nhận của người điều phối các vòng phản biện, các reviewer đã nhìn thêm dữ liệu dev thật ngoài pipeline của VN-C: **Sharpe theo từng λ cố định, một phép placebo, các biến thể cổ tức, và một lần chạy lại thêm**. Chi tiết số liệu không được lưu trong repo này và **không có dòng `trials.jsonl` nào cho các lần xem đó** (chúng chạy bằng script riêng của reviewer). Hệ quả cho người đọc: dữ liệu dev 2017–2023 không còn "mù" đối với những người đề xuất sửa lỗi; mọi quyết định thiết kế sau điểm này (kể cả chọn xem bảng nào) có thể bị ảnh hưởng. Tôi đã cố ý chỉ thêm bảng mô tả và không đổi cài đặt nào, nhưng không thể chứng minh điều đó khỏi bị ảnh hưởng bởi những gì đã được nói tới.

Bổ sung ở vòng 2: reviewer còn tự xem thêm, ngoài pipeline, **giá trị trung bình của độ biến động EWMA và lợi suất 60 ngày theo trạng thái long/cash của các tín hiệu**, và bảng tóm tắt cụm JM mỗi lần refit (bảng này đã nằm trong `results/`). **Không tính Sharpe.** Các con số của lần xem đó không được chuyển cho tôi và không nằm trong repo, nên tôi không ghi lại số; tôi cũng không tự tính lại (để không thêm một lần nhìn dữ liệu). Không có dòng `trials.jsonl` cho lần xem này.

## Khóa kế hoạch chưa được commit

`PLAN.md` và `PLAN.sha256` (cũng như toàn bộ code và test VN-C) **chưa được commit vào git** (`git status` hiện là "untracked"). Nghĩa là khóa chỉ dựa vào mã băm trong `PLAN.sha256` (và script kiểm tra nó mỗi lần chạy), chứ không có lịch sử git chứng minh kế hoạch có trước kết quả; các dòng `trials.jsonl` cũng ghi `git_commit = 3b8b7cc` (commit của VN-A) cùng danh sách file "dirty". Cần commit PLAN.md + PLAN.sha256 + code trước khi mở holdout VN-A (2026-12-20) để có mốc thời gian có thể kiểm chứng.

## Danh sách mọi lần chạy

| # | thời gian (UTC) | gì | ghi chú |
|---|---|---|---|
| 0 | 2026-11-25 | test `pytest tests/test_vn_c_*.py` (52 test, dữ liệu giả lập) | xanh, nhiều lần trong lúc viết |
| 1 | 2026-11-25 | một chuỗi mô phỏng seed 1 để thử mã và đo thời gian | in vài chỉ số (độ trễ, tỉ lệ cash), không dùng để chỉnh gì |
| 2 | 2026-11-25 | mô phỏng 6 x 200 chuỗi, `simulate.py 200` | **chạy hai lần song song do nhầm lệnh** (hai tiến trình giống hệt, cùng seed). Một bị tắt giữa chừng, bản kia ghi kết quả. Ghi `vnc_simulation_200chains` vào trials.jsonl sau khi chạy xong |
| 3 | 2026-11-25 | chạy khô `run.py`, `significance.py`, `economic.py` trên chuỗi giả lập (VN-A giả), kết quả ghi ra thư mục tạm | kiểm tra đường ống; phát hiện một lỗi nhỏ: `load_scores` dùng đường dẫn mặc định cố định (sửa trước lần chạy thật). Không chạm dữ liệu thật |
| 4 | 2026-11-25 17:03 | **`run.py` trên dữ liệu thật, lần 1** | `vnc_dev_run1` |
| 5 | 2026-11-25 17:03 | **`significance.py`, lần 1** | `significance_dev` |
| 6 | 2026-11-25 17:04 | **`economic.py`, lần 1** | `economic_dev` |
| 7 | 2026-11-25 khoảng 17:10 → 17:45 | `pytest` VN-C sau khi viết lại bộ test; mutation testing 132 mutant (ba lượt: 9, 2, 1 mutant sống sót) | bản copy tạm, không chạm repo. Giờ UTC suy từ thời gian sửa file kết quả của lượt mutation (00:11 → 00:45 giờ máy ngày 2026-11-26), không có dòng `trials.jsonl`; trước đây bảng ghi nhầm "2026-11-26" theo giờ máy |
| 8 | 2026-11-25 17:35 → 18:19 | `simulate.py 200`, chạy lại cùng seed, lý do "review round 1 fixes (simulation rerun...)" | `vnc_simulation:start/:end`; dữ liệu giả lập |
| 9 | 2026-11-25 18:00 | **`run.py` lần 2**, lý do "review round 1 fixes" | `vnc_dev_run:start/:end` |
| 10 | 2026-11-25 18:01 | **`economic.py` lần 2** | `vnc_economic:start/:end` |
| 11 | 2026-11-25 18:01 | **`significance.py` lần 2** | `vnc_significance:start/:end` |
| 12 | 2026-11-26 00:40 (UTC) | **`run.py` lần 3**, lý do "review round 2 fixes" | `vnc_dev_run:start/:end`; đầu ra giống lần 2 đến từng bit, chỉ thêm cột `outcome_end` vào `signals_daily.csv` (copy lần 2 trong `results/round1/`) |
| 13 | 2026-11-26 00:40 | **`economic.py` lần 3** | start record có SHA-256 của 3 file đầu vào |
| 14 | 2026-11-26 00:41 | **`significance.py` lần 3** | start record có SHA-256 của `forecasts_daily.csv` |
| 15 | 2026-11-25 23:47 → 2026-11-26 00:59 | mutation testing vòng 2 (hai bộ, xem dưới) | bản copy tạm; giờ UTC suy từ thời gian sửa file kết quả |
| 16 | 2026-11-26 | vòng 3: thêm `tests/test_vn_c_guards.py` và sửa `test_vn_c_assemble.py`; chạy lại ba bộ mutant (24 của reviewer vòng 3, 54 của vòng 2, 132 của vòng 1) | bản copy tạm; **không chạy lại dữ liệu thật**, không đổi code, không có dòng `trials.jsonl` |

Ghi chú: các mốc giờ ở cột là UTC trong `trials.jsonl`; theo giờ máy là 2026-11-26 sáng sớm. Mô phỏng (dòng 8) chạy song song với lần chạy dữ liệu thật lần 2 (dòng 9–11); chúng độc lập (mô phỏng không đọc dữ liệu thật). Kết quả test: lần 2 `pytest -q tests` 327 test xanh (230 test VN-C); sau vòng 3 là 373 test xanh (276 test VN-C).

Lần chạy lại dữ liệu thật: **một lần** cho mỗi script ở mỗi vòng review (lần 2 sau vòng 1, lần 3 sau vòng 2); không có thiết lập nào bị đổi sau khi thấy kết quả. Mô phỏng không chạy lại ở vòng 2 vì không có thay đổi nào ảnh hưởng đến nó (chỉ `--reason` bắt buộc; `py_sha256` của `simulate.py` trong bản ghi mô phỏng cũ vì vậy không còn khớp mã hiện tại).

## Điều đáng ngờ / chưa xong

- Tỉ lệ cash của BOCPD ≈ 50% trung bình dài hạn là hệ quả của s_ref = trung vị chạy, nhưng **theo năm rất khác nhau** (4% năm 2017 đến 86% năm 2018). Sharpe 0,99 của BOCPD-hysteresis dựa trên mẫu 7 năm, CI của chênh lệch với JM-CV và với B&H bao gồm 0, và xếp hạng BOCPD so với JM phụ thuộc λ (xem README: Sharpe ex post theo λ từ 1,05 đến 0,24).
- JM cash 67–68% thời gian (JM-vol cũng 68%): **đã điều tra sau kết quả** (post hoc) bằng bảng cụm mỗi lần refit, chỉ 15 lần refit từ 2016-08-09. JM-fix: cụm bear là cụm đa số (14/15 lần; trung vị 70% số ngày), tỉ số độ lệch chuẩn bear/other trung vị 1,09 (nhỏ hơn 1 ở 5/15); λ = 5: 1,27 (1/15); λ = 15: 1,20 (3/15); JM-CV dùng λ = 5 hoặc 15 trong 33/84 tháng. Kết luận hẹp: JM-fix/JM-CV tách chủ yếu theo lợi suất/xu hướng, chỉ yếu theo biến động. JM-vol: tỉ số 1,95. Không dùng bảng này để giải thích vì sao tỉ lệ cash là 67–68%.
- Kết quả 600 điểm lưới khớp 100% tín hiệu với 300 điểm.
- Chưa làm MCS và PIT.
- Holdout 2024+ chưa mở; cần khóa trước 2026-12-20 như PLAN §7.

## Bổ sung (append-only, 2026-11-26): holdout 2024+ chưa mở, kỷ luật đọc dữ liệu

Lần preflight thật đầu tiên của khóa holdout VN-C, ngày 2026-11-26, dùng `data.load_vn30(last_day=2023-12-29)`. Hàm này đọc **toàn bộ** các file raw (kể cả các dòng 2024+) vào bộ nhớ bằng `pandas.read_csv`, rồi mới cắt theo ngày và loại bỏ phần sau; không in, lưu hay tính toán gì trên dữ liệu 2024+ (không có phép tính nào chạy trước khi cắt), giống cách VN-A đã chạy dev. Để bỏ cả việc phân tích số đó, hàm được thay bằng `load_vn30_text_cut`, đọc file raw như văn bản, giữ các dòng có ngày <= ngày cắt trước khi đọc bất kỳ số nào, rồi gọi `data.consolidate` như `load_vn30` (HOLDOUT_PLAN §6.14). Preflight được chạy lại bằng hàm mới, kết quả trùng hệt `vn30_to_2023.csv`. Holdout vẫn chưa mở; không có bản ghi `begin` nào của VN-C; thư mục `vn_c_holdout` chưa tồn tại.


## Sự cố nhật ký 2026-11-26 (dòng holdout giả, đã gỡ 2026-11-27)

Lúc 2026-11-26T08:48:10+00:00, một test viết dở (`test_run_step_checks_the_seeds_before_begin`, viết trong lúc sửa khóa rồi bị dừng giữa chừng) giả lập `guard.check` và `guard.begin`, rồi gọi `run_step("vnc_forecast")`. Vì phần kiểm tra seed chưa được viết, code chạy vào `forecast_step` và ghi một dòng `vnc_holdout_forecast:start` vào `trials.jsonl` thật. Dòng kế tiếp đọc `plan["holdout_end"]` từ kế hoạch giả (không có khóa này) nên sập ngay, **trước `load_prices`**: không giá 2024+ nào được nạp, không file kết quả holdout nào được tạo (`holdout/results/` không tồn tại), không có bản ghi mở khóa (`.git/vn_c_holdout/` không tồn tại, `.git/vn_a_holdout/` rỗng).

Dòng này được gỡ khỏi `trials.jsonl` ngày 2026-11-27 (ngoại lệ duy nhất với quy tắc chỉ-ghi-thêm), vì khóa coi một dòng holdout trong `trials.jsonl` là dấu vết đã mở và sẽ từ chối mãi. Nguyên văn dòng đã gỡ:

```
{"time_utc": "2026-11-26T08:48:10+00:00", "trial": "vnc_holdout_forecast:start", "git_commit": "4ad5500", "git_dirty_code": ["tests/test_vn_c_holdout_e2e.py", "tests/test_vn_c_holdout_guard.py", "tests/test_vn_c_holdout_pieces.py", "vietnam/method2_bocpd_vs_jump/holdout/guard.py", "vietnam/method2_bocpd_vs_jump/holdout/run_holdout.py"], "split": "holdout", "config": {"reason": "VN-C holdout, step vnc_forecast", "plan_sha256": "069f7e8d4e19f70302d2767c16737ffe598626f78621aeedb36d9a887b11a15a", "py_sha256": {"baselines.py": "e9f0263cc2564b4b6e2f70ca7a35f6193086622e5a1468e7e2b87ad6b7e46804", "bocpd.py": "bc9652e5bba5094862abe0a0e091fd677aebf189410a9fba934db0c3055836cf", "data_vnc.py": "e5524e0be70f0d51bb5bfc1dc993e24f5fd5703742614c93c51b109141c55e25", "economic.py": "37b07adeab11444a46b49c137666105047f8c17381687fae1ecf4ab8a9fdced5", "hmm.py": "bf41fdf8f68bd4f2bdf58c4d921ace3db559d77dfd77fc682650d2cabcca6173", "jump.py": "19aea6232c6238b7d2e5876925bf1bd582111498b900f369d7761279552012c3", "provenance.py": "14efd7a8fe5e5c668d9f8a0e3af6ec91b890e3e908e186c5873838d7df4ac954", "run.py": "9235ed16ab7a209852513b0076615c1859a1b900c085055562e212016305101d", "signals.py": "d0afd16739cc89240a5816cde5151e55aca9190778ee967c5d610489bc46f190", "significance.py": "b64848a392579e363a45d974aca35598c0474098f546ee2d11604cb5d6ef97fe", "simulate.py": "47a0bbe403d6fb6338f7b8d5a9c09cde7b95d9fe01014a9ba6853ef7bc5c21b9", "holdout/guard.py": "137b93a8ff67c17df75f78d7f212c70938e92934b20d5d859e2d0a53f750ec6d", "holdout/run_holdout.py": "c15b30587b55e7cb81dfcd948480fcc9d0ad590f29936b3f619753dd7b4f9afa"}, "reassignments": {"run.LAST_OUTCOME": "holdout_end + 1 day (2026-11-21)", "economic.ECON_START": "2024-01-01 (only while the economics are computed)"}}, "results": {}, "note": "start of run (no results yet)"}
```

Sửa: mọi test holdout phải chuyển `guard.TRIALS` và `guard.RESULTS` sang thư mục tạm (fixture tự động), và có test chứng minh `trials.jsonl` thật không đổi sau khi chạy bộ test.

## Bổ sung (append-only, 2026-11-27): hoàn tất sửa đổi holdout sau sự cố nhật ký, dòng ETF

Không chạy dữ liệu thật nào; không có dòng `trials.jsonl`; holdout 2024+ chưa mở (không có `.git/vn_c_holdout/`, `holdout/results/`; `.git/vn_a_holdout/` rỗng).

- Cách ly test (sửa sự cố 2026-11-26): mỗi file `tests/test_vn_c_holdout_*.py` có fixture tự động chuyển `guard.TRIALS`, `guard.RESULTS`, `guard.MIRROR`, `guard.FREEZE_MIRROR` sang thư mục tạm cho từng test, và một fixture mức module kiểm tra mã băm `trials.jsonl` thật, sự vắng mặt của `holdout/results/`, `holdout_openings.jsonl`, `freeze.json`, `.git/vn_c_holdout/` và nội dung `.git/vn_a_holdout/` không đổi sau khi chạy file.
- `run_step` gọi `check_seeds(plan)` ngay sau `guard.check` và trước preflight và `guard.begin` (HOLDOUT_PLAN §6.13); test `test_run_step_checks_the_seeds_before_begin` chặn cả `forecast_step` và kiểm tra cả hai seed (`significance`, `economic`).
- README: sắp lại đề mục (kiểm tra trước, thứ tự các bước, điều kiện từ chối, bước sập, ETF, giới hạn), liệt kê rõ ba file test; có test.
- Dòng ETF E1VFVN30 (HOLDOUT_PLAN §6.16): `holdout/etf_line.py`, tích hợp vào `vnc_statistics`; SHA-256 trong `holdout_plan.json["etf"]` (đã khớp file, chỉ băm byte); cờ `--preflight-etf` dành cho Thanh, in số đếm; chưa ai chạy nó trên file thật. Test dùng file xlsx giả.
- Sửa `holdout_plan.json` (thêm khóa `etf`) và `HOLDOUT_PLAN.md` §6.16 (ghi chú cài đặt) trước khi đóng băng; chưa có tag, chưa có freeze.

## Bổ sung (append-only, 2026-11-27): sửa nhỏ sau review, cách ly test chặt hơn

Không chạy dữ liệu thật; không có dòng `trials.jsonl`; holdout 2024+ chưa mở.

- Cách ly test, chính xác những gì được băm: sau mỗi file `tests/test_vn_c_holdout_*.py`, so SHA-256 của **nội dung** (đệ quy cho thư mục, theo tên tương đối) của `trials.jsonl`, `holdout_openings.jsonl`, `freeze.json` (bản sao của khóa), `holdout/results/`, `vietnam/method2_bocpd_vs_jump/results/` (kết quả dev), `.git/vn_c_holdout/`, `.git/vn_a_holdout/`, `HOLDOUT_PLAN.md`, `holdout_plan.json`; file hoặc thư mục vắng mặt được ghi là vắng mặt. Trước đó chỉ băm `trials.jsonl`, hai bản sao, và chỉ so tên file của các thư mục. Thêm: `guard.state_dir(create=True)` từ chối khi pytest đang chạy mà `guard.ROOT` là repo thật (chỉ trong sandbox mới tạo được).
- Dòng ETF: `etf_info` ghi thêm `openpyxl_version` (không ghim; chỉ ghi lại) và `n_bad_date_rows`; `--preflight-etf` cũng in hai số này. Thêm test cho `tracking_diff_ann_net_27_5` (khác số gộp khi phí > 0), định nghĩa `cash_share` (tỉ lệ ngày `w == 0`, không phải `w < 1`), và việc `build` cắt file ở `holdout_end` của kế hoạch (dòng rác sau ngày đó bị bỏ).
- README: hạn bước 1 là 2026-12-20 00:00 UTC (07:00 giờ Việt Nam cùng ngày); Thanh chạy `--preflight-etf` trước khi commit và tạo tag.

## Ghi nhận 2026-11-27: thấy giá VN30 hiện tại trên FiinPro

Khi Thanh dùng FiinPro-X (UEH) để tải dữ liệu, thanh chạy cố định ở đầu trang hiện mức VN30, VNMID, VNSML, HNX30 của ngày giao dịch gần nhất (tháng 11/2026) kèm thay đổi trong ngày; ảnh chụp màn hình có thanh này đã được gửi cho trợ lý AI. Đây là một con số của giai đoạn holdout (như lần thấy giá VN-Index trên CafeF ghi ở VN-A). Không xem biểu đồ, bảng giá hay thống kê VN30 / VN-Index 2024–2026. Thiết kế VN-C đã chốt trước đó; không thay đổi gì vì việc này. Cần ghi tương tự vào nhật ký VN-A khi mở holdout VN-A.
