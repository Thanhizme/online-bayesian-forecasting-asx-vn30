# VN-C: kế hoạch holdout (bản sửa đổi của PLAN.md, bản 2, chưa khóa; §6 ưu tiên hơn §0–§5)

Viết 2026-11-26. Thanh chọn phương án D của `vietnam/method4_combined_a_c/PLAN.md`: không làm VN-AC riêng, mà đưa một bảng so sánh ghép (mô tả) vào holdout của VN-C. Mọi thiết lập mô hình của VN-C giữ nguyên như commit `4ad5500` (PLAN.md §8). Tài liệu này chỉ thêm: dữ liệu holdout, khóa một lần, cách chấm holdout, bảng ghép.

**Không hoàn toàn mù:** đã biết diễn biến thị trường 2024–2026, kết quả holdout Úc, và mọi kết quả dev của VN-A, VN-C. Ý tưởng bảng ghép nảy ra sau khi thấy dev.

## 0. Luật an toàn

1. Không sửa file nào ở commit `4ad5500` (thư mục VN-C), của VN-A, `core/`, `australia/*.py`, `vietnam/*.py`. Code holdout chỉ nằm trong `vietnam/method2_bocpd_vs_jump/holdout/` và `tests/test_vn_c_holdout_*.py`.
2. Trước 2026-12-20 và trước khi bước 1 của VN-A (`forecast_consolidated`) đã xong: **không đọc giá 2024+** dưới bất kỳ hình thức nào. Chỉ được kiểm tra ngày (đọc riêng cột ngày, như `vietnam.data.source_dates`) và chạy preflight trên dữ liệu ≤ 2023.
3. Khóa riêng, chạy mỗi bước đúng một lần, bản ghi ở `<git-common-dir>/vn_c_holdout/`, có bản sao `holdout/holdout_openings.jsonl`. Khóa là bản sao điều chỉnh của `vietnam/method1_bayes_forgetting/holdout_guard.py` (không import, không sửa bản gốc).
4. Mọi lần chạy ghi `trials.jsonl` của VN-C (bản ghi start trước khi đọc giá, end trước khi in kết quả).

## 1. Dữ liệu holdout

- Chuỗi giá dựng bằng `vietnam.data.load_vn30(last_day=2026-11-20)` (dữ liệu ghép, giống VN-A), **bên trong** bước khóa.
- Trước khi dựng: SHA-256 của 4 file raw VN phải khớp `data_sha256` trong `vietnam/method1_bayes_forgetting/holdout_plan.json` (`VN30INDEX.csv`, `VN30_vci.csv`, `VN30_dnse.csv`, `VNINDEX_dnse.csv`).
- Phần ≤ 2023-12-29 của chuỗi này phải trùng từng giá trị với `data/vn_c_dev/vn30_to_2023.csv` (dừng nếu khác).
- Không tải dữ liệu mới.

## 2. Các bước và điều kiện mở

| Bước | Cần có trước | Làm gì |
|---|---|---|
| `vnc_forecast` | ngày ≥ 2026-12-20; code và kế hoạch = tag `pre-holdout-vn-c`; mã băm dữ liệu và thư viện khớp; VN-A `forecast_consolidated` đã `done` | dựng dữ liệu, chạy mọi mô hình và tín hiệu VN-C liên tục từ 2012 đến 2026-11-20 (không khởi động lại), lưu file holdout |
| `vnc_statistics` | `vnc_forecast` đã `done` và đầu ra không đổi; VN-A `forecast_consolidated` đã `done` | chấm D1–D4, kinh tế, bảng ghép (§4), lưu và ghi log rồi mới in |

Thư viện ghim: python 3.14.0, numpy 2.4.3, scipy 1.17.1, pandas 3.0.1, arch 8.0.0, numba 0.64.0.

**Preflight (trước khi mở, chỉ dữ liệu ≤ 2023):** code holdout chạy trên `vn30_to_2023.csv` phải tái lập file dev hiện có: `forecasts_daily.csv` và `signals_daily.csv` (mã băm `f9618d9d…a18d`), sai lệch ≤ 1e-12.

## 3. Chấm holdout (giữ nguyên thiết lập dev)

- **Mật độ:** quyết định t có ngày ≥ 2024-01-01 và outcome_end ≤ 2026-11-20. D1–D4 như PLAN §5/§8.13 (DM h=2, lag 7, Holm trên 4). Độ nhạy: lag 21, bootstrap, bỏ 5 ngày |d| lớn nhất, theo năm, QLIKE. Kỳ vọng ghi trước, theo dev: D1 dương, D2 không rõ, D3 ≈ 0, D4 âm.
- **Kinh tế:** quyết định đầu tiên là ngày giao dịch đầu ≥ 2024-01-01; mọi chiến lược bắt đầu từ cash tại đó (kể cả JM-CV, BOCPD; tín hiệu được tính liên tục từ 2012 nhưng vị thế ảo trước 2024 bị bỏ). Phí 15 / 27,5 / 55 bps một chiều (chính 27,5). Chiến lược và chỉ số như `economic.py`. Tương phản chính: BOCPD-hyst − JM-CV, bootstrap theo cặp khối 21 (độ nhạy 10, 63), B = 10.000, seed như dev. Luôn in MDE.
- **σ\* của VolTarget VN-C:** giữ giá trị dev (sd(y) đến 2014-12-31).

## 4. Bảng ghép (mô tả, theo VN-AC PLAN §8–§9)

Đầu vào thêm: `vietnam/method1_bayes_forgetting/results/vn_a_forecasts_holdout_daily.csv`, kiểm SHA-256 bằng `outputs_sha256` trong bản ghi `done` của `forecast_consolidated` (`<git-common-dir>/vn_a_holdout/openings.jsonl`). Lấy h_t = `var` của `BayesHAR(lam=1.0)+US+cal`, σ\*_A = 0,011551184542165865.

| Dòng | Định nghĩa |
|---|---|
| SW-C | w = BOCPD-hyst |
| VT-A(R3) | `core.backtest.positions(h, BacktestConfig(σ*_A, **RULES["R3"]))`, k = 0 tại quyết định đầu ≥ 2024-01-01 |
| VT-A(R0) | như trên, R0 (dải 5%, hằng ngày); độ nhạy, nhãn "chọn theo dev" |
| C-main | u = positions(h, σ*_A, band 0,05) trên toàn holdout (vị thế ảo bắt đầu 0); w = s·u |
| Mua-giữ | w = 1 |

- Ghép theo (date, outcome_end) chính xác; dừng nếu thiếu dòng, lệch outcome_end, hay |Δy_next| > 1e-10.
- Tương phản: SW-C − VT-A(R3) (Sharpe, bootstrap như §3); mỗi dòng so với danh mục tỉ trọng hằng cùng exposure (w̄ của chính nó; vào lệnh từ cash ngày đầu, không tái cân bằng).
- MDE = (1,96 + 0,84)·√252·√(2(1−ρ)/T), Sharpe đặt 0, ρ = tương quan lợi suất ròng ngày trên dev; ρ và MDE tính trước khi mở và ghi vào `holdout_plan.json`.
- Kỳ vọng ghi trước: mọi CI chứa 0; C-main gần trùng SW-C. Không dùng chữ "có ý nghĩa", không kết luận "ghép tốt hơn".

## 5. Lịch

1. Trước 2026-12-20: code, test, preflight, MDE, review; commit và tag `pre-holdout-vn-c`. Nếu không kịp thì bỏ holdout VN-C và bảng ghép (ghi lý do), không thiết kế lại sau khi VN-A mở.
2. Từ 2026-12-20, chỉ khi Thanh yêu cầu: VN-A bước 1 → `vnc_forecast` → `vnc_statistics` → các bước còn lại của VN-A (thứ tự VN-A không đổi).

## 6. Bản 2: sửa sau phản biện (ưu tiên hơn §0–§5)

1. **Preflight (thay §2):** (a) Code holdout gọi `run.assemble` và các hàm `economic.py` nguyên bản; chỉ gán lại hằng trong tiến trình (`run.LAST_OUTCOME = 2026-11-21`, `economic.ECON_START = 2024-01-01`, các ràng buộc ngày tương tự), không sửa file, không dùng `read_results`; danh sách gán lại ghi sẵn trong code. (b) Trên `vn30_to_2023.csv`, dòng ≤ 2023-12-27 trùng `forecasts_daily.csv` (`f789468e81290c6abbb43430c5f07ec11ddea70c1a857b3c626152dd706284c7`) và `signals_daily.csv` (`f9618d9db77a56dde648334f8ac326ada01c66e653d6f5aeef83c0fe10d5a18d`): số ≤ 1e-12, tín hiệu 0/1 bằng hệt. (c) Nối vào dev 720 ngày giả lập (seed cố định, t₅, σ bằng của dev, high/low dựng từ close), chạy trọn `vnc_forecast` và `vnc_statistics` với file VN-A giả và khóa giả trong repo tạm: dòng ≤ 2023-12-27 vẫn trùng (b), không NaN từ 2024, ghi thời gian chạy.
2. **Chứng minh khóa trước VN-A:** trước 2026-12-20 ghi `freeze.json` (commit của tag, SHA-256 của HOLDOUT_PLAN và `holdout_plan.json` của VN-C, giờ UTC) vào `<git-common-dir>/vn_c_holdout/`. `vnc_forecast` từ chối nếu tag khác commit đã ghi, hoặc giờ ghi ≥ `time_utc` của bản ghi `begin` của `forecast_consolidated` trong `vn_a_holdout/openings.jsonl`. Câu "không hoàn toàn mù" thêm: khi chạy `vnc_forecast` đã thấy kết quả R3 và mua-giữ 2024–2026 do VN-A bước 1 in; thiết kế khóa trước đó nên không đổi được.
3. **Bước bị sập:** chỉ chạy lại với lý do ghi log (như `resume_reason` của VN-A) và chỉ khi chưa in kết quả nào. Nếu phải sửa code: tag mới có `amends` và lý do; không được đổi ngày, mã băm, σ\* hay thiết lập. Nếu JM-CV không chạy xong trong bước khóa thì bỏ JM-CV và tương phản chính, ghi lý do.
4. **Trạng thái qua mốc 2024 (thay câu ở §3):** w_t lấy nguyên từ chuỗi tính liên tục từ 2012: hysteresis, λ của JM-CV (CV dùng 500 quyết định cuối, kể cả dev), dải VolTarget VN-C, s_ref mở rộng từ 2013 đều không reset. "Bắt đầu từ cash" chỉ nghĩa vị thế trước quyết định đầu = 0 để tính phí vào lệnh. Với trễ k: cắt ở 2024 trước, rồi cash k ngày. Riêng VT-A và C-main tính `positions` lại từ 2024 (vị thế 0, k=0), giống VN-A.
5. **Kiểm dữ liệu trước khi mở (thêm vào §0.2):** được gọi `load_vn30(last_day=2023-12-29)` sau khi kiểm mã băm raw; lệnh này cắt trước khi ghép nguồn (như dev VN-A), nên giá 2024+ không vào phép tính nào. Preflight chứng minh close, low, high trùng hệt `vn30_to_2023.csv` (mã băm `69c631…6e8a`).
6. **Bảng kinh tế ghi trước:** bảng chính, trễ 1/4/9, phí hòa vốn, các cặp so với mua-giữ (khối 21), so với tỉ trọng hằng, bảng theo năm. Các bảng `posthoc_*` của dev nay là ghi trước. Không in Sharpe ex post của các đường λ cố định.
7. **MDE:** ρ tính ở 27,5 bps trên ngày quyết định chung 2017-01-01 → 2023-12-27, cho từng cặp (SW-C/VT-A(R3), BOCPD-hyst/JM-CV), dùng `data/frozen_vn_a/vn_a_forecasts_dev_daily.csv`; T = số ngày quyết định holdout lấy từ `source_dates`. MDE là xấp xỉ i.i.d.; CI bootstrap thường rộng hơn.
8. **`vnc_forecast` không lộ kết quả:** chỉ in số dòng và mã băm; `trials.jsonl` dùng `split="holdout"`.
9. Quyết định 2023-12-28/29 không thuộc dev lẫn holdout. Holm α = 0,05 hai phía, chỉ trên D1–D4 holdout, không gộp với dev.
10. **Nguồn gốc mã:** khóa VN-C băm `vietnam/method2_bocpd_vs_jump/**` (gồm `holdout/`, HOLDOUT_PLAN), `core`, `vietnam/*.py`, và `tests/test_vn_c_holdout_*.py`.
11. **Với khóa VN-A:** không ghi gì vào `vietnam/method1_bayes_forgetting/`; khóa VN-C dùng file lock riêng và từ chối nếu `vn_a_holdout/running.lock` đang bị giữ.
12. **Bảng ghép:** phí 27,5 bps cho mọi dòng chính. Nếu VT-A(R3) khác số VN-A đã lưu quá 1e-10 thì dừng.
13. **Một seed cho cả holdout (vòng review 4, đánh số tiếp vòng 1–3 của dev trong trials.md):** bootstrap của bảng ghép dùng đúng seed của kinh tế và D1-D4: `economic.BOOT_SEED = significance.BOOT_SEED = 20261125`; `run_step` dừng (trước `begin`) nếu hai hằng này khác seed của kế hoạch (`check_seeds`). Seed 20261126 còn lại trong code chỉ là seed dữ liệu giả của test và preflight (`SYNTHETIC_DATA_SEED`). Seed 20261126 trước đây của bảng ghép bị bỏ. Seed, `holdout_start` và `tol` (1e-12) nằm trong `holdout_plan.json` (mã băm thiết kế `design_sha256`), code đọc từ kế hoạch; sửa đổi không được đổi chúng.
14. **Preflight và bước thật không phân tích giá 2024+ (thay §6.5):** mỗi file raw được đọc dưới dạng văn bản; chỉ giữ dòng tiêu đề và các dòng có ngày (10 ký tự đầu) <= ngày cắt TRƯỚC khi có bất kỳ số nào được đọc thành float; sau đó dựng bảng như `data.load_source` (cùng `read_csv`, `index_col`, `sort_index`, `.loc[:last]`) và gọi `data.consolidate(src, last)` như `load_vn30`. Hàm `load_vn30_text_cut`. Preflight dùng ngày cắt 2023-12-29 và chứng minh close, low, high trùng hệt `vn30_to_2023.csv`; bước `vnc_forecast` thật (sau `begin`) dùng cùng hàm với ngày cắt 2026-11-20. Test thay `pd.read_csv` để khẳng định không dòng nào sau ngày cắt tới bộ phân tích số. Lần preflight thật đầu tiên (2026-11-26) đã dùng `load_vn30(last_day=2023-12-29)`, xem trials.md.
15. **Sửa sau vòng review 4 (cùng cách đánh số như §6.13):** (a) `vnc_forecast` từ chối nếu VN-A có bản ghi của bước khác ngoài `forecast_consolidated` (thứ tự VN-A: VN-C chạy trước các bước còn lại). (b) `--write-freeze` chép `forecasts_daily.csv`, `signals_daily.csv` và `diagnostics.json` của dev (cả ba có mã băm trong `data_sha256`, đã kiểm) vào `<git-common-dir>/vn_c_holdout/dev_results/`; từ đó khóa và `read_dev_results` dùng bản sao đã kiểm mã băm, chạy lại dev không chặn được holdout (và cũng không đổi được nó); không chạy lại dev sau khi đóng băng. Preflight (b) và (c) cũng đọc các bản sao này (preflight (c) lấy chúng trước khi vào repo tạm), nên sửa file `results/` sống sau freeze không đổi đầu vào của preflight; có test. (c) Không cho chạy lại bước mà bản ghi `vnc_holdout_<bước>:end` đã nằm trong `trials.jsonl` (kết quả đã sinh ra). (d) `amends` chỉ bỏ qua kiểm tra mã băm của `holdout_plan.json` khi đã có bản ghi `begin` và bản sửa đổi được chấp nhận (đúng commit của `begin` gần nhất, có lý do, tên tag mới). (e) `freeze.json` phải có giờ UTC < `not_before` (00:00 UTC) và mọi so sánh "hôm nay" dùng ngày UTC. (f) `CODE_PATHS` thêm `:(glob)*.py` (file .py ở gốc repo). (g) `match_vn_a` căn theo `reindex` theo thứ tự của bảng VN-C.
16. **Dòng ETF E1VFVN30 (mô tả, thêm 2026-11-27 trước khi khóa; Thanh chọn phương án a).** Mục đích: xem tín hiệu VN-C trên một tài sản mua được thật. Không kiểm định, không vào Holm, không đổi kết quả chính.
    - **Nguồn:** `data/raw/LSEG/E1VFVN30.HM.xlsx` (LSEG Workspace tại UEH, tải 2026-11-26), ghim SHA-256 `810eea2ffbe610dcb7eaf0059dd6b646b541e758c51db449876b14e3dff64bfa`. Giấy phép LSEG của UEH chưa xác nhận: chỉ chạy cục bộ, chỉ báo cáo số tổng hợp.
    - **Đọc file:** code holdout tự đọc file xlsx bằng openpyxl (read_only); với mỗi dòng, đọc ô ngày trước và bỏ dòng có ngày > ngày cắt trước khi chạm ô giá. Preflight cắt ở 2023-12-29; bước `vnc_statistics` cắt ở 2026-11-20. Không dùng `tools/lseg_clean.py`.
    - **Giá:** cột `Close`, **chưa điều chỉnh cổ tức**. Bỏ dòng không có `Close`. Giá được đưa lên lịch VN30 ghép bằng cách lấy giá đóng cửa gần nhất trước hoặc bằng ngày đó (forward fill); lợi suất ETF của kỳ nắm giữ (ngày t+1 → t+2 của VN-C) = log(C_ETF(outcome_end) / C_ETF(ngày trước outcome_end trên lịch VN30)). Ngày đầu tiên có giá ETF: 2014-10-06; holdout không bị ảnh hưởng.
    - **Ngày bất thường:** ngày có |lợi suất ETF| > 0,07 (log) được đếm và báo cáo. Bản chính dùng giá thô; độ nhạy ghi trước: thay lợi suất ETF của những ngày đó bằng lợi suất VN30 cùng ngày.
    - **Chiến lược (tỉ trọng giữ nguyên như trên VN30, chỉ đổi tài sản):** BOCPD-hyst, JM-CV, VT-A(R3), mua-giữ ETF. Phí 27,5 bps một chiều; tiền mặt lãi 0; vào từ cash ở quyết định đầu ≥ 2024-01-01.
    - **Báo cáo:** Sharpe, lợi suất năm, MDD, turnover, tỉ lệ cash, chênh lệch theo dõi (tracking difference: lợi suất năm ETF mua-giữ trừ VN30 mua-giữ), số ngày bất thường; CI bootstrap (như §3, seed như §6.13) cho BOCPD-hyst − mua-giữ ETF, chỉ mô tả.
    - **Kỳ vọng ghi trước:** kết quả trên ETF gần với trên VN30 trừ đi chênh lệch theo dõi; mọi CI chứa 0.
    - Nếu file không còn hoặc mã băm khác: bỏ dòng ETF, ghi lý do; không ảnh hưởng phần còn lại của holdout.
    - **Cài đặt (thêm 2026-11-27, không đổi thiết kế ở trên):** `holdout/etf_line.py`; chỉ gọi từ `vnc_statistics`. SHA-256 của file nằm trong `holdout_plan.json["etf"]` cùng ngưỡng 0,07 (nên `design_sha256` bao phủ chúng) và **không** nằm trong `data_sha256`, vì khóa từ chối cả holdout khi một file trong `data_sha256` mất, còn dòng ETF phải tự bỏ được. Lịch VN30 lấy từ cột `date` và `outcome_end` của bảng tín hiệu; kết quả: `vnc_etf_info_holdout.csv` (trạng thái, số ngày bất thường, chênh lệch theo dõi gộp và sau phí 27,5 bps), `vnc_etf_table_holdout.csv`, `vnc_etf_contrast_holdout.csv` và hai bảng độ nhạy `..._anomaly_sensitivity`. Preflight (b'): `run_holdout.py --preflight-etf`, do Thanh tự chạy, đọc file thật cắt ở 2023-12-29, chỉ in số đếm; `--preflight` không đọc file LSEG. Giới hạn của việc "không chạm ô giá": openpyxl tự giải mã mọi ô của một dòng khi trả dòng đó, nên mã của ta không đọc ô giá sau ngày cắt, nhưng không ngăn được openpyxl giải mã chúng. `etf_info` ghi thêm phiên bản openpyxl (không ghim, chỉ ghi lại) và số dòng có ô ngày không đọc được (`n_bad_date_rows`; `--preflight-etf` cũng in hai số này). Thanh phải chạy `--preflight-etf` trước khi commit và tạo tag `pre-holdout-vn-c`, và bước 1 phải xong trước 2026-12-20 00:00 UTC (07:00 giờ Việt Nam).
