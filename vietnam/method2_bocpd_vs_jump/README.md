# Việt Nam, phương pháp 2 (VN-C): BOCPD bền vững so với jump model

**Trạng thái:** đã chạy trên dữ liệu dev (VN30, ≤ 2023-12-29) ba lần. Lần 1 (2026-11-25) cho kết quả đầu tiên (`results/first_run/`); sau review vòng 1 tôi sửa lỗi code (không đổi cài đặt mô hình nào vì kết quả) và chạy lại (lần 2, `results/round1/`). Sau review vòng 2 chỉ đổi cấu trúc code, kiểm tra đầu vào và thêm cột `outcome_end` vào `signals_daily.csv`; chạy lại một lần (lần 3) để file kết quả khớp code. **Các số dưới đây là lần 3, giống lần 2 về mọi con số** (xem đối chiếu trong [trials.md](trials.md)). Mọi chênh lệch giữa các lần được giải thích trong trials.md. Chưa chạm holdout 2024+. Kế hoạch khóa: [PLAN.md](PLAN.md) (bản 2; khi §3–§6 và §8 khác nhau thì §8 thắng). **PLAN.md chưa được commit vào git** (xem trials.md), nên khóa mới chỉ dựa vào mã băm.

## Làm gì

So sánh hai cách phát hiện thay đổi chế độ biến động trên chỉ số VN30 (lợi suất đóng cửa, ngày):

- **Bayes (BOCPD):** bộ lọc Bayes online (mỗi ngày cập nhật niềm tin về độ biến động từ dữ liệu mới; xem từ điển cuối file) trên lưới 300 điểm của log độ lệch chuẩn, hazard cố định H = 1/250, không tune. **Hazard H** là xác suất tiên nghiệm (niềm tin đặt trước, chưa nhìn dữ liệu) rằng mỗi ngày có một thay đổi chế độ; H = 1/250 nghĩa là trung bình khoảng một lần đổi trong 250 ngày giao dịch (xấp xỉ một năm). H nhỏ thì bộ lọc "khó tin" rằng chế độ vừa đổi và phản ứng chậm hơn; H lớn thì dễ báo đổi hơn. Hai biến thể: likelihood N và Student-t (ν = 5).
- **Jump model (JM):** tự viết (DP chính xác, k-means++ với 10 lần khởi tạo, lấy nghiệm tốt nhất trong 10 lần; **không đảm bảo là tối ưu toàn cục**), penalty λ chọn theo Sharpe sau phí bằng cross-validation mỗi tháng (JM-CV), hoặc cố định λ = 50 (JM-fix, JM-vol).
- Mốc so sánh: STATIC-t (không điểm đổi), EWMA 0,94 (N và t), GARCH(1,1)-t (ν ước lượng) và GARCH-t5 (ν = 5 cố định, fit lại thật), HMM 2 trạng thái Gauss trung bình 0 (chỉ là mốc tham chiếu, EM chỉ tìm cực đại địa phương và trạng thái đầu cố định theo phân phối dừng, nên không nói gì về "HMM nói chung"), vol-target, buy-and-hold.

Câu hỏi: (Q1) BOCPD-t có dự báo mật độ y_{t+2} tốt hơn EWMA, GARCH, STATIC không? (Q2) Likelihood t có cần không? (Q3) Tín hiệu long/cash của BOCPD và JM khác nhau thế nào (số lần chuyển, độ trễ, kết quả sau phí)?

**Hai điều về dữ liệu cần nhớ khi đọc phần kinh tế:** VN30 ở đây là **chỉ số giá, không có cổ tức** (nên lợi suất B&H thấp hơn lợi suất thật của người giữ cổ phiếu), và **tiền mặt không sinh lãi (0%)** (nên chiến lược nằm cash nhiều bị thiệt). Hai điều này đẩy ngược chiều nhau và tôi không bù bên nào.

## Cách chạy (từ thư mục gốc của repo)

```
python -m pytest -q tests/test_vn_c_*.py                  # test VN-C, dữ liệu giả lập
python vietnam/method2_bocpd_vs_jump/simulate.py 200 --reason "<lý do>"      # mô phỏng (~45-60 phút, 22 tiến trình)
python vietnam/method2_bocpd_vs_jump/run.py --reason "<lý do>"               # dự báo + tín hiệu (~30 giây)
python vietnam/method2_bocpd_vs_jump/significance.py --reason "<lý do>"      # DM, Holm D1-D4, M1
python vietnam/method2_bocpd_vs_jump/economic.py --reason "<lý do>"          # backtest long/cash có phí
```

Mỗi script ghi `trials.jsonl` một dòng `:start` trước khi làm (kiểm tra `PLAN.sha256`, ghi mã băm từng file `.py`) và một dòng `:end` trước khi in. `--reason` bắt buộc.

Dữ liệu duy nhất được đọc: `data/vn_c_dev/vn30_to_2023.csv` (ghim SHA-256) và, cho so sánh mô tả M1, `data/frozen_vn_a/vn_a_forecasts_dev_daily.csv` (cũng ghim SHA-256, bằng giá trị trong `holdout_plan.json` của VN-A). Loader công khai không nhận đường dẫn hay mã băm; từ chối ngày NaT, không tăng dần, trùng, bất kỳ ngày nào sau 2023-12-31 (kể cả `outcome_end`), giá không dương, low > high.

Code: `data_vnc.py` (loader), `provenance.py` (ghi nhật ký), `bocpd.py` (bộ lọc lưới + đệ quy run-length đầy đủ để kiểm thử), `jump.py`, `hmm.py`, `baselines.py`, `signals.py`, `simulate.py`, `run.py`, `significance.py`, `economic.py`. Kết quả trong `results/` (file `*_daily.csv` không được commit).

## Kiểm tra tính đúng (test, trước khi chạy dữ liệu thật)

Bộ lọc lưới khớp nghiệm liên hợp (inverse-gamma, lưới mịn) đến 2e-4; khớp liệt kê mọi phân đoạn và đệ quy run-length đầy đủ đến 1e-12; mật độ tích phân bằng 1; H = 0 trùng STATIC; công thức dự báo 2 bước khớp tích phân số trên y_{t+1} chưa quan sát; HMM lọc khớp liệt kê đường đi, `hmm_run` khớp bộ lọc viết độc lập với ma trận chuyển bất đối xứng, EM khớp Baum-Welch viết độc lập; GARCH khớp dự báo 2 bước của `arch`, GARCH-t5 là fit lại thật và tối ưu cục bộ; JM: DP khớp vét cạn (K = 2, 3), λ = 0 trùng k-means cùng khởi tạo, lịch refit, cửa sổ, chuẩn hóa, trạng thái bear và nhãn online khớp cài đặt độc lập; cửa sổ CV của λ kiểm tra bằng cú sốc cài sẵn ở hai mép; backtest, bootstrap, bảng D1–D4 (dấu, Holm, bỏ 5 ngày, lag), bảng kinh tế khớp tính lại bằng vòng lặp; đơn vị log-return. **Không look-ahead:** với mọi dự báo, tín hiệu và cả đại lượng bên trong (tham số GARCH/HMM, mu/sd, centroid JM), đổi dữ liệu sau T0 không làm đổi đầu ra tại các ngày ≤ T0, với T0 chạy trên các ngày refit và ngày kề.

**Kiểm tra bộ test bằng đột biến cố ý (mutation testing).** Ba tập mutant, mỗi cái là một sửa sai nhỏ có chủ ý trên bản copy tạm; **đây chỉ là các tập mutant này, không phải bằng chứng bộ test đầy đủ**. (1) Tập của tôi và của reviewer vòng trước: bộ test hiện tại bắt **131/132** (sống sót: bỏ điều kiện `turnover ≤ B&H` trong phí hòa vốn, một nhánh thừa tương đương). (2) Tập 54 mutant của reviewer vòng 2: **53/54** bị bắt (bộ test trước vòng 2 chỉ bắt 33/54; 21 mutant sống sót ở các chỗ như ghép cột trong `run.py`, σ*, sàn HMM, đường GARCH hỏng, phần trăm bootstrap, mô phỏng). Mutant sống sót duy nhất, "bỏ ép long trước ngày tham chiếu" trong `bocpd_signal`, tương đương: p NaN được đọc là 0,5 nên hysteresis vẫn ở trạng thái long ban đầu, dòng ép long là thừa. (3) Tập 24 mutant của reviewer vòng 3 (chỉ ra các chỗ chưa có test: ngày biên, `outcome_end` trong `economic.main` và `significance`, lưới 600, cận của `build_forecasts`/`build_signals`, tính chặt của `read_results`): trước khi thêm test, file kết quả của reviewer có 11 mutant sống sót; sau đó **24/24** bị bắt. Bộ test VN-C hiện có 276 test (toàn repo 373).

## Kết quả mô phỏng (200 chuỗi mỗi cấu hình, T = 2970, bỏ 1224 ngày đầu, seed cố định; chạy lại ở vòng 1 cùng seed; vòng 2 không chạy lại vì không đổi mô hình hay mô phỏng)

Chế độ thật: σ = 0,7% / 1,6%, xác suất đổi 1/400 (thấp→cao), 1/100 (cao→thấp). A: kỳ vọng 0 ở hai chế độ; B: +0,08% / −0,10%. Đuôi N hoặc t5 (t5 **cùng ν = 5 với BOCPD-t**, nên đây là điều kiện thuận lợi nhất cho BOCPD-t; mô phỏng **chỉ có hai kiểu đuôi, N và t5**, không kiểm tra đuôi bị chỉ định sai, ví dụ ν khác 5). `up` = chế độ thấp→cao (tín hiệu đúng là cash), `down` = cao→thấp (đúng là long). Chạy lại ở vòng 1 với cùng seed: các cột của BOCPD-N, BOCPD-t, JM-fix, JM-vol **giống hệt lần 1**; chỉ HMM2 đổi (6 dòng của bảng tóm tắt) vì EM giữ lần lặp tốt nhất: 244/1.200 chuỗi HMM2 khác ở ít nhất một thước đo mức chuỗi (số chuyển/năm, báo động giả/năm, tỉ lệ cash), và 245 nếu tính thêm một chuỗi chỉ lệch một độ trễ (17 so với 16 ngày); các mô hình khác không chuỗi nào đổi. Đầy đủ 6 cấu hình và mọi cột trong `results/simulation_summary.csv`.

**Bảng 1: các thước đo của kế hoạch (PLAN §8.15).** `báo động giả/năm` = số lần chuyển sang cash khi chế độ thật là thấp, chia cho số **năm lịch** (chia cho tất cả các năm, không chỉ năm chế độ thấp). `trễ` = trung vị số ngày, **chỉ tính các lần phát hiện được**, đo từ lúc đổi thật đến tín hiệu đúng (tính 0 nếu tín hiệu đã đúng ngay ngày đổi). `bỏ lỡ` = tỉ lệ lần không phát hiện trước lần đổi kế tiếp.

| cấu hình | mô hình | chuyển/năm | báo động giả/năm | tỉ lệ cash | bỏ lỡ tăng | trễ tăng | bỏ lỡ giảm | trễ giảm |
|---|---|---|---|---|---|---|---|---|
| switch_N_A | BOCPD-N | 1,31 | 0,36 | 0,52 | 0,04 | 1 | 0,18 | 21 |
| switch_N_A | BOCPD-t | 1,01 | 0,20 | 0,49 | 0,06 | 3 | 0,23 | 25 |
| switch_N_A | JM-fix | 1,54 | 0,52 | 0,47 | 0,23 | 0 | 0,19 | 19 |
| switch_N_A | JM-vol | 0,83 | 0,09 | 0,26 | 0,25 | 24 | 0,13 | 48 |
| switch_N_A | HMM2 | 1,09 | 0,04 | 0,22 | 0,10 | 8 | 0,04 | 10 |
| switch_t5_A | BOCPD-N | 3,21 | 1,30 | 0,53 | 0,01 | 0 | 0,09 | 16 |
| switch_t5_A | BOCPD-t | 1,41 | 0,42 | 0,51 | 0,04 | 3 | 0,19 | 24 |
| switch_t5_A | JM-fix | 1,58 | 0,52 | 0,50 | 0,21 | 0 | 0,21 | 21 |
| switch_t5_A | JM-vol | 0,90 | 0,13 | 0,27 | 0,22 | 26 | 0,14 | 51 |
| switch_t5_A | HMM2 | 3,46 | 0,52 | 0,17 | 0,08 | 8 | 0,02 | 6 |
| switch_t5_B | BOCPD-N | 3,21 | 1,29 | 0,52 | 0,05 | 0 | 0,09 | 14 |
| switch_t5_B | BOCPD-t | 1,45 | 0,41 | 0,49 | 0,06 | 2 | 0,18 | 21 |
| switch_t5_B | JM-fix | 1,33 | 0,38 | 0,47 | 0,19 | 4,5 | 0,25 | 54 |
| switch_t5_B | JM-vol | 0,88 | 0,12 | 0,28 | 0,25 | 24 | 0,15 | 50,5 |
| switch_t5_B | HMM2 | 3,42 | 0,54 | 0,18 | 0,11 | 8 | 0,02 | 5 |
| nochange_N | BOCPD-N | 0,69 | 0,35 | 0,49 |  |  |  |  |
| nochange_N | BOCPD-t | 0,41 | 0,21 | 0,45 |  |  |  |  |
| nochange_N | JM-fix | 1,79 | 0,90 | 0,60 |  |  |  |  |
| nochange_N | JM-vol | 0,94 | 0,47 | 0,29 |  |  |  |  |
| nochange_N | HMM2 | 2,17 | 1,08 | 0,69 |  |  |  |  |
| nochange_t5 | BOCPD-N | 3,10 | 1,55 | 0,55 |  |  |  |  |
| nochange_t5 | BOCPD-t | 0,86 | 0,44 | 0,52 |  |  |  |  |
| nochange_t5 | JM-fix | 1,68 | 0,84 | 0,59 |  |  |  |  |
| nochange_t5 | JM-vol | 1,03 | 0,52 | 0,26 |  |  |  |  |
| nochange_t5 | HMM2 | 0,49 | 0,25 | 0,00 |  |  |  |  |

**Bảng 2: thước đo thêm sau khi thấy kết quả (post hoc, mô tả).** Bảng 1 trộn hai chuyện: tín hiệu *đã ở đúng trạng thái* trước khi chế độ đổi (vì tín hiệu long/cash dao động liên tục, độ trễ bằng 0 chỉ là may), và tín hiệu *đang sai* phải phát hiện. Bảng 2 tách chúng. `báo động giả / năm chế độ thấp` chia cho số năm mà chế độ thật là thấp (mẫu số đúng cho "báo động giả"; cột cũ chia cho năm lịch nên nhỏ hơn khoảng 20%). `đã cash trước lần tăng` = tỉ lệ lần tăng biến động mà tín hiệu đã ở cash từ ngày trước. `trễ / bỏ lỡ nếu đang sai` chỉ tính các lần mà ngày trước đó tín hiệu đang ở trạng thái sai.

| cấu hình | mô hình | báo động giả / năm chế độ thấp | cash khi chế độ thấp | đã cash trước lần tăng | tăng: trễ nếu đang sai | tăng: bỏ lỡ nếu đang sai | đã long trước lần giảm | giảm: trễ nếu đang sai | giảm: bỏ lỡ nếu đang sai |
|---|---|---|---|---|---|---|---|---|---|
| switch_N_A | BOCPD-N | 0,45 | 0,40 | 0,39 | 3 | 0,06 | 0,04 | 22 | 0,19 |
| switch_N_A | BOCPD-t | 0,25 | 0,37 | 0,35 | 6 | 0,09 | 0,05 | 28 | 0,25 |
| switch_N_A | JM-fix | 0,65 | 0,42 | 0,42 | 27 | 0,40 | 0,34 | 60,5 | 0,29 |
| switch_N_A | JM-vol | 0,12 | 0,13 | 0,13 | 27 | 0,29 | 0,24 | 55 | 0,17 |
| switch_N_A | HMM2 | 0,06 | 0,04 | 0,04 | 9 | 0,11 | 0,11 | 11 | 0,04 |
| switch_t5_A | BOCPD-N | 1,62 | 0,42 | 0,44 | 3 | 0,02 | 0,01 | 16 | 0,09 |
| switch_t5_A | BOCPD-t | 0,52 | 0,39 | 0,40 | 6 | 0,06 | 0,04 | 26 | 0,19 |
| switch_t5_A | JM-fix | 0,65 | 0,46 | 0,47 | 29 | 0,39 | 0,34 | 67 | 0,32 |
| switch_t5_A | JM-vol | 0,16 | 0,15 | 0,15 | 31 | 0,26 | 0,21 | 57 | 0,17 |
| switch_t5_A | HMM2 | 0,65 | 0,03 | 0,03 | 8 | 0,08 | 0,19 | 7 | 0,02 |
| switch_t5_B | BOCPD-N | 1,62 | 0,41 | 0,42 | 3 | 0,08 | 0,05 | 15 | 0,10 |
| switch_t5_B | BOCPD-t | 0,52 | 0,37 | 0,38 | 6 | 0,10 | 0,06 | 24 | 0,19 |
| switch_t5_B | JM-fix | 0,48 | 0,39 | 0,39 | 23 | 0,31 | 0,21 | 78,5 | 0,32 |
| switch_t5_B | JM-vol | 0,15 | 0,16 | 0,16 | 29 | 0,30 | 0,24 | 58 | 0,20 |
| switch_t5_B | HMM2 | 0,68 | 0,03 | 0,03 | 8 | 0,12 | 0,23 | 7 | 0,02 |

Cách đọc, theo thứ tự từ chắc đến yếu:

1. **Q2 (cần likelihood t?) chỉ được ủng hộ rất hẹp trong mô phỏng (chỉ hai kiểu đuôi, N và t5), và không được ủng hộ trên dữ liệu thật.** Khi đuôi thật là t5 (đúng bằng ν của mô hình), BOCPD-N báo động giả nhiều gấp khoảng 3 lần BOCPD-t (1,30 so với 0,42 lần chuyển sang cash mỗi năm lịch; 1,62 so với 0,52 mỗi năm chế độ thấp), **đổi lại BOCPD-t phát hiện các lần biến động hạ chậm hơn và bỏ lỡ nhiều hơn** (nếu đang sai: trễ trung vị 24–26 ngày so với 15–16, bỏ lỡ 19% so với 9–10%). Khi đuôi là N, BOCPD-t cũng ít báo động giả hơn (0,25 so với 0,45 mỗi năm chế độ thấp) nhưng cũng chậm hơn (trễ giảm 28 so với 22 ngày, bỏ lỡ 25% so với 19%): tức là phần lớn khác biệt là "BOCPD-t kém nhạy hơn", không chỉ "BOCPD-t bền vững hơn". Trên dữ liệu thật D2 = +0,0101, p Holm = 0,14.
2. **Độ trễ "nhanh" của BOCPD và JM-fix trong bảng 1 bị thổi phồng bởi chuyện đã đúng sẵn.** Trước một lần biến động tăng, BOCPD-t đã ở cash sẵn 35–40% số lần, JM-fix 39–47%, dù chế độ thật chỉ cao 20% thời gian: vì cash share của chúng gần 50% bất kể chế độ (xem 4). Khi tách ra (bảng 2, nếu đang sai): lần tăng biến động bị phát hiện với trễ trung vị 6 ngày (BOCPD-t, bỏ lỡ 6–10%), 3 ngày (BOCPD-N, bỏ lỡ 2–8%), 8–9 ngày (HMM2, 8–12%), nhưng 23–29 ngày (JM-fix, **bỏ lỡ 31–40%**) và 27–31 ngày (JM-vol, 26–30%). Với lần biến động hạ (nếu đang sai): BOCPD-t 24–28 ngày (bỏ lỡ 19–25%), BOCPD-N 15–22 ngày (9–19%), JM-fix 60–79 ngày (29–32%), JM-vol 55–58 ngày (17–20%), HMM2 7–11 ngày (2–4%).
3. **Kiểm duyệt cuối chuỗi: không đáng kể với BOCPD, nhưng làm Bảng 1 đánh giá thấp tỉ lệ bỏ lỡ của JM (và HMM2).** Đoạn cuối chuỗi bị cắt bởi hết dữ liệu, không phải bởi lần đổi kế tiếp, nên tín hiệu chưa có đủ thời gian để phát hiện. Tỉ lệ bỏ lỡ của lần giảm khi bỏ đoạn cuối so với khi giữ (cấu hình switch_N_A): BOCPD-t 23,0% so với 23,3%, BOCPD-N 18,6% so với 18,3% (gần như bằng nhau); **JM-fix 21,0% so với 19,4%** (switch_t5_A: 24,8% so với 21,2%); **JM-vol 14,0% so với 12,8%**; **HMM2 4,1% so với 3,5%**. Vậy với JM-fix, JM-vol và HMM2 các số bỏ lỡ trong Bảng 1 hơi thấp hơn giá trị khi chuỗi đủ dài (Bảng 1 đánh giá thấp tỉ lệ bỏ lỡ của JM); cột `ph_miss_rate_excl_final_*` và `ph_miss_rate_final_segment_*` trong `results/simulation_summary.csv` có đủ số.
4. **Tỉ lệ cash của BOCPD ≈ 50% bất kể chế độ thật** (chế độ cao chỉ chiếm 20% thời gian): 0,45–0,55 trong chuỗi không điểm đổi và 0,49–0,53 trong chuỗi có điểm đổi; ngay cả trong lúc chế độ thật là thấp BOCPD-t vẫn ở cash 37–39% số ngày (bảng 2: cột "cash khi chế độ thấp" trong file csv). Đây là hệ quả của việc so với trung vị chạy của chính nó, nên "báo động giả" của BOCPD không so trực tiếp được với của HMM hay JM.
5. HMM2 rất nhạy với đuôi dày: nochange_t5 tỉ lệ cash 0,00 (tín hiệu gần như không bao giờ chuyển sang cash); switch_t5: 3,4–3,5 lần chuyển/năm so với 1,1 ở đuôi N; nochange_N: cash 0,69.
6. Tất cả chỉ từ 200 chuỗi mỗi cấu hình, không có khoảng tin cậy; trung vị là của các lần phát hiện được; mô phỏng chỉ hai chế độ với σ biết trước.


## Kết quả dữ liệu thật (dev, quyết định từ 2015-01-01, 2.245 ngày)

**Điểm log mật độ y_{t+2}** (đơn vị log-return, cao hơn tốt hơn) và QLIKE (thấp hơn tốt hơn, proxy range):

| mô hình | log score | QLIKE |
|---|---|---|
| STATIC-t | 3,0692 | 0,6735 |
| BOCPD-N | 3,1084 | 0,5261 |
| **BOCPD-t** | 3,1185 | 0,5659 |
| BOCPD-t (H = 1/125) | 3,1219 | 0,5694 |
| BOCPD-t (H = 1/500) | 3,1146 | 0,5716 |
| EWMA-N | 3,0769 | 0,4958 |
| EWMA-t | 3,1187 | 0,4958 |
| GARCH-t | 3,1308 | 0,4873 |
| GARCH-t5 (mô tả; fit lại thật, ν = 5) | 3,1318 | 0,5092 |
| HMM2-N | 3,1146 | 0,5175 |

(Lần 1: GARCH-t5 3,1320 / 0,4873 vì khi đó chỉ chấm lại đường phương sai của GARCH-t bằng t5; HMM2-N 3,1148 / 0,5171.)

**D1–D4** (DM, h = 2, HAC lag 7, HLN, hai phía; Holm chỉ trên 4 phép; mean_diff = điểm BOCPD-t trừ điểm đối thủ):

| | đối thủ | mean_diff | p | p Holm | p (lag 21) | CI bootstrap 95% | p sau bỏ 5 ngày lớn nhất |
|---|---|---|---|---|---|---|---|
| D1 | STATIC-t | +0,0494 | 0,0001 | 0,0003 | 0,0008 | [0,023; 0,080] | 0,0002 |
| D2 | BOCPD-N | +0,0101 | 0,072 | 0,143 | 0,079 | [−0,001; 0,022] | 0,31 |
| D3 | EWMA-t | −0,0002 | 0,960 | 0,960 | 0,961 | [−0,007; 0,007] | 0,49 |
| D4 | GARCH-t | −0,0123 | 0,0051 | 0,0154 | 0,0042 | [−0,020; −0,004] | 0,0001 |

**Trung bình theo năm của mean_diff (điểm BOCPD-t trừ đối thủ; mô tả):**

| năm | D1 (STATIC-t) | D2 (BOCPD-N) | D3 (EWMA-t) | D4 (GARCH-t) |
|---|---|---|---|---|
| 2015 | −0,0071 | +0,0006 | +0,0020 | −0,0235 |
| 2016 | +0,0127 | −0,0036 | +0,0088 | −0,0174 |
| 2017 | +0,0507 | −0,0102 | +0,0029 | −0,0098 |
| 2018 | +0,0915 | +0,0225 | −0,0128 | −0,0082 |
| 2019 | +0,0648 | +0,0061 | −0,0054 | −0,0008 |
| 2020 | +0,0451 | +0,0435 | +0,0012 | −0,0064 |
| 2021 | +0,0599 | +0,0141 | +0,0105 | −0,0068 |
| 2022 | +0,1253 | +0,0099 | +0,0060 | −0,0083 |
| 2023 | +0,0013 | +0,0078 | −0,0152 | −0,0294 |

Đọc bảng năm: D1 dương 8/9 năm và rất lớn năm 2018–2022; D4 âm cả 9 năm (GARCH-t hơn đều đặn nhưng nhỏ); D3 dương 6/9 năm, âm 3/9, tổng bằng ≈ 0; D2 dương 7/9 năm nhưng 73% tổng nằm ở 2018 và 2020 (cơ sở: tổng chênh lệch điểm từng ngày theo năm, tức trung bình năm nhân số ngày của năm; 2020 một mình 48%, trung bình năm của 2020 là +0,0435); bỏ 5 ngày lớn nhất thì p = 0,31.

**QLIKE (DM, h = 2, lag 7; mô tả, không hiệu chỉnh đa kiểm định).** Hiệu = QLIKE(đối thủ) − QLIKE(BOCPD-t); dương nghĩa BOCPD-t tốt hơn.

| đối thủ | hiệu | thống kê | p |
|---|---|---|---|
| STATIC-t | +0,108 | +3,40 | 0,0007 |
| BOCPD-t (H = 1/125) | +0,004 | +1,07 | 0,28 |
| BOCPD-t (H = 1/500) | +0,006 | +1,74 | 0,083 |
| BOCPD-N | −0,040 | −4,06 | 0,0001 |
| HMM2-N | −0,048 | −3,34 | 0,0009 |
| GARCH-t5 | −0,057 | −5,69 | < 0,0001 |
| EWMA-N, EWMA-t | −0,070 | −6,74 | < 0,0001 |
| GARCH-t | −0,079 | −7,51 | < 0,0001 |

Trên QLIKE, BOCPD-t thua mọi mô hình có phương sai tham số (EWMA, GARCH, HMM) và cả BOCPD-N; thắng STATIC-t.

**Độ nhạy theo hazard H (mô tả; H = 1/250 được chọn tay trước khi chạy và không tune).** Log score: H = 1/125 cao hơn H chính 0,0034 (DM mô tả p = 0,0015), H = 1/500 thấp hơn 0,0039 (p = 0,0001). Tức là trong mẫu này H lớn hơn một chút cho điểm tốt hơn; không đổi H vì điều đó (sẽ là tune theo kết quả). Số tín hiệu: H = 1/125 cash 59,5%, 3,2 chuyển/năm; H = 1/500 cash 54,8%, 2,6 chuyển/năm (chính: 55,6%, 2,6).

Diễn giải thẳng: D1 là kiểm tra tối thiểu (có điểm đổi tốt hơn không có), BOCPD-t thắng. **Q1 (D3, D4): BOCPD-t không tốt hơn EWMA-t (khác biệt ≈ 0) và kém GARCH-t** (p Holm 0,015), và kém trên QLIKE (mọi EWMA, GARCH, HMM đều thấp hơn). **Q2 (D2): trên dữ liệu thật không được ủng hộ**: hướng đúng (+0,0101) nhưng p Holm = 0,14, và khi bỏ 5 ngày lớn nhất thì p = 0,31. So với VN-A (M1, mô tả): BOCPD-t hơn EWMA(0,94) của VN-A 0,087 nhưng kém mô hình tốt nhất của VN-A (BayesHAR λ = 0,995 + US + cal, chọn sau khi biết kết quả dev, nên lạc quan) 0,022; VN-A dùng proxy range và tập thông tin khác.

**Kinh tế (mô tả, 2017–2023, phí 27,5 bps một chiều = 55 khứ hồi, trễ 0)**:

| chiến lược | Sharpe | lợi suất/năm | vol | MDD | tỉ lệ cash | chuyển/năm |
|---|---|---|---|---|---|---|
| B&H | 0,51 | 8,7% | 20,5% | −48% | 0 | 0,14 |
| Vol-target | 0,51 | 7,2% | 16,1% | −37% | 0 | 23,7 |
| JM-CV | 0,83 | 9,0% | 11,2% | −17% | 0,68 | 1,73 |
| JM-fix (λ = 50) | 0,69 | 7,8% | 12,0% | −24% | 0,67 | 1,44 |
| JM-vol | 0,56 | 4,6% | 8,7% | −27% | 0,68 | 1,44 |
| **BOCPD-hysteresis** | 0,99 | 9,2% | 9,3% | −20% | 0,56 | 2,60 |
| BOCPD (luật 0,5, mô tả) | 0,83 | 7,4% | 9,2% | −22% | 0,56 | 8,66 |
| HMM2 | 0,12 | 0,7% | 14,3% | −43% | 0,28 | 6,78 |
| Tỉ trọng hằng = exposure trung bình của BOCPD (0,44) | 0,51 | 4,3% | 9,1% | −25% | (luôn đầu tư 44%) | 0,14 |
| Tỉ trọng hằng = exposure trung bình của JM-CV (0,32) | 0,51 | 3,1% | 6,5% | −18% | (luôn đầu tư 32%) | 0,14 |

("Chuyển/năm" tính cả lần vào lệnh đầu tiên từ cash.)

**Theo mức phí (Sharpe):** 

| phí một chiều | B&H | JM-CV | JM-fix | BOCPD-hysteresis | BOCPD (0,5) | HMM2 |
|---|---|---|---|---|---|---|
| 15 bps | 0,51 | 0,85 | 0,70 | 1,03 | 0,95 | 0,18 |
| 27,5 bps | 0,51 | 0,83 | 0,69 | 0,99 | 0,83 | 0,12 |
| 55 bps | 0,51 | 0,79 | 0,65 | 0,91 | 0,56 | −0,01 |

Phí hòa vốn so với B&H: BOCPD-hysteresis 47 bps/chiều, JM-CV 45 bps/chiều, BOCPD luật 0,5 13 bps; các chiến lược khác "không xác định". Mức phí lớn thì luật 0,5 (nhiều lần chuyển) sụp, hysteresis chịu được.

**Tương phản chính (mô tả):** Sharpe(BOCPD-hysteresis) − Sharpe(JM-CV) = +0,16, CI bootstrap dừng 95% [−0,89; 1,20] (khối 21; khối 10: [−0,84; 1,19]; khối 63: [−0,87; 1,20]). **Không phân biệt được hai tín hiệu.** Mọi CI so với B&H cũng rộng (BOCPD − B&H: +0,48, [−0,30; 1,27]; JM-CV − B&H: +0,32, [−0,49; 1,17]); các CI không được hiệu chỉnh đa kiểm định.

**Xếp hạng BOCPD so với JM phụ thuộc λ.** Sharpe của JM với λ cố định (27,5 bps; **tính sau khi biết kết quả, chỉ là hindsight, không phải luật dùng được**): λ = 5: 1,05; 15: 0,91; 35: 0,80; 70: 0,66; 150: 0,24. JM-CV chọn λ theo tháng (5/15/35/70/150 lần lượt 16/17/24/18/9 tháng) cho 0,83. BOCPD-hysteresis (0,99) cao hơn JM với λ ≥ 15 nhưng **thấp hơn λ = 5** (1,05); dấu của "BOCPD − JM" vì thế phụ thuộc vào cách chọn λ, và không có cách nào chọn λ đúng trước khi biết kết quả ngoài CV.

**Có phải "timing" không? So với tỉ trọng hằng cùng exposure (post hoc, mô tả).** Tỉ trọng hằng bằng exposure trung bình có Sharpe đúng bằng B&H (chia tỉ lệ không đổi Sharpe), nên so Sharpe với tỉ trọng hằng không nói gì về timing. Cách so có ý nghĩa hơn là chênh lệch **lợi suất ròng trung bình năm hóa** với tỉ trọng hằng cùng exposure: BOCPD-hysteresis − hằng(0,44): +4,6%/năm, CI bootstrap dừng 95% [−2,5%; +11,7%] (khối 21); JM-CV − hằng(0,32): +6,0%/năm, [−2,0%; +14,3%]. Cả hai CI chứa 0 (khối 10 và 63 cũng chứa 0: BOCPD [−2,8%; +11,9%] và [−1,7%; +11,1%]; JM-CV [−1,9%; +13,8%] và [−1,4%; +14,2%]). Lưu ý các CI này coi mức exposure hằng là **cố định** (trung bình của chính chiến lược, tính một lần trên cả mẫu, không lấy lại mẫu trong bootstrap), nên hơi hẹp hơn thực tế. Và 7 năm không đủ để tách "timing" khỏi may rủi; tôi **không** kết luận timing có giá trị.

**Theo năm (post hoc, mô tả; lợi suất ròng năm, phí 27,5):**

| | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |
|---|---|---|---|---|---|---|---|
| B&H | +58,4% | −16,5% | +5,3% | +25,0% | +40,0% | −32,1% | +7,7% |
| BOCPD-hysteresis | +49,0% | −4,5% | +0,2% | +14,1% | +15,4% | −16,4% | +17,5% |
| JM-CV | +39,5% | +0,3% | 0,0% | +25,9% | +15,7% | −6,1% | −5,0% |
| tỉ lệ cash BOCPD-hyst | 4% | 86% | 31% | 63% | 62% | 82% | 60% |
| tỉ lệ cash JM-CV | 40% | 69% | 100% | 76% | 20% | 91% | 84% |

Hai chiến lược cash giảm lỗ ở 2018 và 2022 và bỏ lỡ nhiều ở 2017 và 2021. **Tỉ lệ cash của BOCPD không phải "luôn ≈ 50%":** trung bình dài hạn gần 50% vì tham chiếu là trung vị chạy của chính nó, nhưng theo năm dao động từ 4% (2017) đến 86% (2018), và JM-CV nằm cash cả năm 2019. Vì thế tín hiệu BOCPD là "biến động hiện tại cao hơn trung vị chạy của chính nó từ 2013", không phải "thị trường xấu".

**JM "bear" thật ra là gì (post hoc, bảng cụm mỗi lần refit trong `results/jm_refit_diagnosis.csv`).** Chỉ tính 15 lần refit từ 2016-08-09 trở đi (các lần refit có hiệu lực trong giai đoạn kinh tế 2017–2023; 19 lần refit tất cả, 4 lần đầu nằm trước). Với JM-fix (λ = 50): cụm "bear" (cụm có lợi suất trung bình thấp hơn) là cụm đa số ở 14/15 lần refit (trung vị 70% số ngày của cửa sổ), lợi suất trung bình trung vị −0,02%/ngày so với +0,18%/ngày ở cụm kia. Tỉ số độ lệch chuẩn bear/other có trung vị 1,09 (nhỏ hơn 1 ở 5/15 lần): bear chỉ **hơi** biến động hơn. Với λ nhỏ tỉ số lớn hơn nhưng vẫn khiêm tốn: λ = 5: 1,27 (nhỏ hơn 1 ở 1/15 lần); λ = 15: 1,20 (3/15); và JM-CV dùng λ = 5 hoặc 15 trong 33/84 tháng. (JM-vol thì khác hẳn: bear là cụm biến động cao, tỉ số trung vị 1,95, 0/15 lần nhỏ hơn 1, vì đặc trưng là log-vol.) Kết luận hẹp: JM-fix/JM-CV **tách chủ yếu theo lợi suất/xu hướng, chỉ yếu theo biến động**; vì vậy tôi không gọi chúng là "bộ phát hiện chế độ biến động". Tôi **không** dùng bảng này để giải thích vì sao JM nằm cash 67–68% thời gian: JM-vol (bear là biến động cao) cũng nằm cash 68%, nên con số đó không phân biệt được hai cách tách.

Độ trễ thêm 1/4/9 ngày (không chạy lại CV; mọi chiến lược bắt đầu từ cash k ngày đầu): Sharpe BOCPD-hysteresis 0,92 / 0,96 / 0,63; JM-CV 0,81 / 0,82 / 0,94. Chỉ số của **BOCPD-hysteresis** đổi so với lần 1 (0,92 / 0,97 / 0,64) vì sửa lỗi bắt đầu từ cash; số của JM-CV không đổi giữa các lần.

## Giới hạn và những điều không được kết luận

- **Chỉ một thị trường, một mẫu dev ngắn, một đường đi lịch sử: 7 năm (2017–2023) cho phần kinh tế.** Sharpe chênh lệch có CI rộng quanh 0; **không có gì giữa BOCPD, JM và B&H phân biệt được về thống kê.** Kinh tế không vào Holm và không có ý nghĩa nhân quả. Lợi suất theo năm cho thấy hai chiến lược cash kiếm được nhờ vài giai đoạn (2018, 2022) nên rất nhạy với đường đi.
- **Không mù:** VN-A đã chấm EWMA/GARCH trên cùng dữ liệu; các giai đoạn 2018, 2020, 2022 ai cũng biết; ngoài ra các reviewer đã nhìn thêm dữ liệu dev (Sharpe theo λ, placebo, biến thể cổ tức) ngoài pipeline (xem trials.md). H, ν, ngưỡng 0,7/0,3, lưới, họ λ, đặc trưng JM đều là lựa chọn tay trước khi chạy, không tune; không quy sự khác biệt giữa JM-CV và BOCPD cho "penalty so với prior".
- **Cách "bear" của BOCPD và của JM khác nhau về bản chất:** BOCPD cash khi biến động hiện tại cao hơn trung vị chạy của chính nó, JM-CV/JM-fix cash khi "không đang trong xu hướng tăng mạnh". So hai thứ này như hai cách "phát hiện chế độ biến động" là sai; xem phần JM "bear" ở trên.
- **Chỉ số giá không cổ tức, tiền mặt 0%** (xem đầu file): B&H thấp hơn thực tế, chiến lược cash nhiều thiệt hơn thực tế.
- 10 lần khởi tạo k-means++ của JM chỉ cho nghiệm tốt nhất trong 10, không phải tối ưu toàn cục; HMM2 chỉ là một mốc tham chiếu có EM địa phương.
- Độ nhạy theo hazard (1/125, 1/500) và lưới 600 (tín hiệu trùng 100% số ngày) chỉ mô tả. Dự báo mật độ 2 bước của GARCH là xấp xỉ t chuẩn hóa. Chưa làm: MCS, PIT/coverage.
- Các bảng ghi "post hoc" được thêm sau khi đã thấy kết quả lần 1; chúng mô tả, không dùng để chỉnh gì.
- Holdout 2024+ chưa chạm; phải khóa trước khi mở holdout VN-A (2026-12-20), và PLAN.md cần được commit trước đó.

## Từ điển ngắn (giải thích bằng tiếng Việt thường)

- **DM (Diebold-Mariano):** phép thử xem hai mô hình dự báo có tốt như nhau không, dựa trên chênh lệch điểm từng ngày.
- **HAC (lag 7, 21):** cách tính sai số chuẩn có tính đến việc chênh lệch của các ngày liền nhau tương quan với nhau (lag = số ngày liền kề được tính đến).
- **HLN:** hiệu chỉnh cỡ mẫu nhỏ cho phép thử DM.
- **Holm:** cách điều chỉnh p-value khi làm nhiều phép thử cùng lúc (ở đây chỉ 4 phép D1–D4), để không "may mắn" tìm ra kết quả.
- **Bootstrap dừng (stationary bootstrap):** lấy mẫu lại từng khối ngày liền nhau (độ dài trung bình 21, 10 hoặc 63 ngày) để ước lượng khoảng tin cậy mà không giả định các ngày độc lập.
- **Placebo:** chạy cùng quy trình trên một thứ mà đáng lẽ không có tác dụng, để xem quy trình có "tìm ra" kết quả giả không.
- **Ex post (hindsight):** tính sau khi đã biết kết quả; không dùng được như một luật giao dịch thật.
- **Mutant (mutation testing):** tôi cố ý sửa sai một chỗ nhỏ trong code (đảo dấu, lệch một ngày...) rồi chạy bộ test; nếu test vẫn xanh thì test chưa bảo vệ chỗ đó ("mutant sống sót").
- **Look-ahead:** dùng thông tin của tương lai để quyết định hôm nay.

**Các khái niệm Bayes và đo lường dùng trong file này** (giải thích cho người mới học Bayes):

- **Prior (tiên nghiệm):** niềm tin của mình về một đại lượng chưa biết *trước khi* nhìn dữ liệu mới. Ví dụ: trước khi xem hôm nay, tôi tin độ biến động hằng ngày thường quanh 1%.
- **Likelihood (hàm hợp lý):** mô hình cho biết dữ liệu quan sát được "khả dĩ" đến mức nào nếu đại lượng chưa biết nhận một giá trị cụ thể. Ví dụ: nếu độ biến động thật là 1% thì một ngày giảm 5% là cực hiếm (likelihood thấp); nếu là 3% thì khá bình thường (likelihood cao). Dữ liệu "ủng hộ" những giá trị làm likelihood cao.
- **Posterior (hậu nghiệm):** niềm tin *sau khi* kết hợp prior với dữ liệu: posterior ∝ prior × likelihood (rồi chuẩn hóa để tổng xác suất bằng 1). Posterior của hôm nay trở thành prior của ngày mai; đó là cách "cập nhật online".
- **Bộ lọc (filter):** cách tính posterior từng ngày chỉ bằng dữ liệu đến hết ngày đó (không nhìn tương lai), nên dùng được để ra quyết định thật. Khác với "smoother" dùng cả dữ liệu sau đó để đoán lại quá khứ.
- **Run length (độ dài đoạn hiện tại):** số ngày kể từ lần đổi chế độ gần nhất, theo mô hình. BOCPD không biết chắc, nên giữ một xác suất cho từng giá trị run length. Nếu xác suất dồn vào 0–5 ngày thì bộ lọc đang tin là vừa có thay đổi; nếu dồn vào vài trăm ngày thì tin là chế độ ổn định.
- **Hazard H:** xác suất tiên nghiệm, mỗi ngày, rằng có một thay đổi chế độ (prior của việc "đổi"). H = 1/250 nghĩa là trung bình khoảng một lần đổi mỗi 250 ngày giao dịch (xấp xỉ một năm). Đây là tham số mình đặt tay trước khi chạy, không tune theo kết quả.
- **Log score (điểm log mật độ):** log của mật độ dự báo tại giá trị thật xảy ra sau đó. Mô hình gán xác suất cao cho điều thực sự xảy ra thì điểm cao; mô hình quá tự tin mà sai bị phạt nặng. Cao hơn là tốt hơn; ở đây tính bằng đơn vị log-return.
- **QLIKE:** thước đo sai số của dự báo *phương sai* so với một thước đo biến động quan sát được (ở đây là proxy từ giá cao/thấp/đóng cửa): QLIKE = p/h − log(p/h) − 1, với p là proxy và h là phương sai dự báo. Thấp hơn là tốt hơn, bằng 0 khi h = p. Dự báo phương sai quá thấp bị phạt nặng hơn quá cao.
- **Hysteresis (độ trễ ngưỡng):** quy tắc hai ngưỡng để tránh đổi vị thế liên tục. Ở đây: chuyển sang cash khi xác suất "biến động cao" vượt 0,7, chỉ quay lại long khi xuống dưới 0,3; nằm giữa 0,3 và 0,7 thì giữ vị thế cũ. Luật 0,5 (một ngưỡng) đổi vị thế nhiều hơn hẳn (8,66 so với 2,60 lần/năm).
- **Sharpe:** lợi suất trung bình chia độ lệch chuẩn của lợi suất, quy ra năm (nhân √252); ở đây tiền mặt 0%. Cao hơn là "lợi suất trên mỗi đơn vị rủi ro" tốt hơn; không nói gì riêng về rủi ro đuôi.
- **MDD (max drawdown):** mức sụt giảm lớn nhất của giá trị tài khoản từ một đỉnh xuống đáy kế tiếp (−48% nghĩa là có lúc tài khoản mất gần một nửa so với đỉnh trước đó).
- **Student-t so với Normal (đuôi dày):** phân phối Normal coi các ngày biến động rất lớn gần như không xảy ra; Student-t (ở đây ν = 5) cho các ngày đó khả năng cao hơn nhiều ("đuôi dày"), đúng hơn với lợi suất tài chính. Dùng Normal cho dữ liệu đuôi dày làm bộ lọc hiểu nhầm một ngày sốc là dấu hiệu đổi chế độ, nên báo động giả nhiều hơn.

## Cần làm trước khi mở holdout VN-C (danh sách, chưa làm)

Holdout VN-C là 2024-01-01 trở đi; hiện loader cố ý từ chối mọi ngày sau 2023-12-31. Việc cần làm (theo reviewer), chỉ liệt kê:

1. Tham số hóa ngày và đường dẫn (hiện ghim cứng 2023-12-31, file dev, `LAST_OUTCOME`), nhưng vẫn giữ mã băm file.
2. Thư mục kết quả riêng cho holdout (không ghi đè `results/` của dev).
3. `significance.py` và `economic.py` cắt theo holdout (hiện đọc toàn bộ file kết quả dev).
4. Xử lý M1 (so với VN-A) cho holdout: file VN-A holdout nằm sau khóa riêng của VN-A.
5. Cách vào năm 2024: bắt đầu từ cash hay mang vị thế từ cuối 2023, và các quyết định ngày 2023-12-28/29 (kỳ nắm giữ vắt qua 2024-01-01).
6. Ghim phiên bản thư viện (numpy, pandas, scipy, numba, arch) để chạy lại được đúng kết quả.
7. Khóa một lần (one-time lock) như VN-A: chạy holdout đúng một lần, ghi vào `trials.jsonl`.
8. Commit PLAN.md, PLAN.sha256, code và test **trước 2026-12-20** (mốc mở holdout VN-A), để có mốc thời gian kiểm chứng được bằng lịch sử git.
