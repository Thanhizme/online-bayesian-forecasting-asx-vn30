# VN-C holdout: cách mở và thứ tự

Kế hoạch: [HOLDOUT_PLAN.md](HOLDOUT_PLAN.md) (§6 ưu tiên hơn §0–§5). Khóa: `guard.py`. Chạy: `run_holdout.py`. Holdout = quyết định từ 2024-01-01, outcome_end ≤ 2026-11-20 (khoảng 716 quyết định).

## Kiểm tra trước 2026-12-20 (không mở gì)

**Hôm nay (trước 2026-12-20) không mở gì.** Chỉ làm các việc không đọc giá 2024+. Các lệnh dưới đây là kiểm tra, chưa phải bước mở:

```
python -m pytest -q tests/test_vn_c_holdout_guard.py tests/test_vn_c_holdout_pieces.py tests/test_vn_c_holdout_e2e.py   # test khóa, các thành phần (gồm dòng ETF), chạy giả lập toàn bộ (~2 phút)
python vietnam/method2_bocpd_vs_jump/holdout/run_holdout.py --preflight      # mã băm raw, tái lập dev, chạy thử trên dữ liệu giả (~30 giây); KHÔNG đọc file LSEG
python vietnam/method2_bocpd_vs_jump/holdout/run_holdout.py --preflight-etf  # (b') Thanh tự chạy: đọc file LSEG ETF, cắt ở 2023-12-29, chỉ in số đếm
python vietnam/method2_bocpd_vs_jump/holdout/run_holdout.py --compute-plan   # (đã làm) ghi rho, MDE, mã băm vào holdout_plan.json; bị từ chối sau khi đóng băng
```

Ba file test được liệt kê rõ (không dùng ký tự đại diện); Mọi test holdout chuyển `trials.jsonl`, `results/` và các bản sao của khóa sang thư mục tạm (fixture tự động ở đầu mỗi file) và, sau khi chạy file, so mã băm SHA-256 của **nội dung** (không chỉ tên file) của: `trials.jsonl`, `holdout_openings.jsonl`, `freeze.json` (bản sao của khóa), mọi file trong `holdout/results/`, mọi file trong `vietnam/method2_bocpd_vs_jump/results/` (kết quả dev), mọi file trong `.git/vn_c_holdout/` và `.git/vn_a_holdout/`, `HOLDOUT_PLAN.md` và `holdout_plan.json`; file vắng mặt được ghi là vắng mặt. Ngoài ra, khi chạy dưới pytest mà `guard.ROOT` là repo thật, `guard.state_dir(create=True)` từ chối tạo `.git/vn_c_holdout/` (sự cố 2026-11-26 trong `trials.md`).

## Thứ tự các bước

Bước 1 làm trước 2026-12-20 00:00 UTC. Từ 2026-12-20 mở các bước 2 trở đi, chỉ khi Thanh yêu cầu.

1. **Hạn chót: trước 2026-12-20 00:00 UTC** (`not_before`; theo giờ Việt Nam là 07:00 ngày 2026-12-20, nên phải xong trước 07:00 sáng hôm đó theo giờ VN; giờ ghi trong `freeze.json` là UTC). Thanh phải chạy `--preflight-etf` (đọc file LSEG, cắt ở 2023-12-29, chỉ in số đếm gồm `n_bad_date_rows` và phiên bản openpyxl) **trước khi commit và tạo tag**, vì file LSEG chưa từng được đọc và nếu đọc lỗi thì phải sửa code trước khi tag: commit mọi thứ, tạo tag chú thích `pre-holdout-vn-c`, rồi `python .../run_holdout.py --write-freeze`. Lệnh này ghi `freeze.json` (commit của tag, mã băm HOLDOUT_PLAN.md và holdout_plan.json, giờ UTC) vào `.git/vn_c_holdout/`, và chép `forecasts_daily.csv`, `signals_daily.csv`, `diagnostics.json` của dev (đã kiểm mã băm) vào `.git/vn_c_holdout/dev_results/`. **Sau bước này không chạy lại các script dev** (`run.py`, `significance.py`, `economic.py`): khóa và preflight dùng bản sao đã chép nên chạy lại không chặn được và không đổi được đầu vào, nhưng cũng không nên làm. Nó từ chối nếu đã quá `not_before`, nếu code khác tag, hoặc nếu VN-A đã `begin`. **Không có freeze.json thì `vnc_forecast` không mở được.**
2. **VN-A bước 1** (`forecast_consolidated`) chạy trước, bằng lệnh của VN-A. VN-C từ chối nếu freeze.json không sớm hơn bản ghi `begin` của bước này, nếu bước này chưa `done`, hoặc nếu `vn_a_holdout/running.lock` đang bị giữ. VN-C không ghi gì vào thư mục của VN-A.
3. `python .../run_holdout.py --step vnc_forecast`: dựng giá bằng `load_vn30_text_cut(2026-11-20)` (đọc file raw như văn bản, cắt dòng trước khi đọc số, rồi `data.consolidate`; preflight dùng cùng hàm với ngày cắt 2023-12-29), chạy mọi mô hình và tín hiệu liên tục từ 2012 (không khởi động lại), lưu file. **Chỉ in số dòng và mã băm.**
4. `python .../run_holdout.py --step vnc_statistics`: D1–D4 holdout, bảng kinh tế, bảng ghép (SW-C, VT-A(R3), VT-A(R0), C-main, mua-giữ), dòng ETF E1VFVN30 (mô tả, §6.16; `etf_line.py`), MDE. Lưu và ghi log rồi mới in.
5. Các bước còn lại của VN-A (thứ tự VN-A không đổi).

Mỗi bước tự chạy lại preflight (≤ 2023 và dữ liệu giả) trước khi ghi bản ghi `begin`; nếu preflight hỏng thì không có gì được ghi.

## Điều kiện khóa từ chối

Trước `not_before`; code (`core`, `vietnam/*.py`, `vietnam/method2_bocpd_vs_jump/**` gồm `holdout/` và HOLDOUT_PLAN.md, `tests/test_vn_c_holdout_guard.py`, `tests/test_vn_c_holdout_pieces.py`, `tests/test_vn_c_holdout_e2e.py`) khác tag; mã băm raw hoặc file dev khác; phiên bản thư viện (kể cả numba) khác; tag đã đổi commit sau freeze; freeze không sớm hơn `not_before` (UTC) hoặc VN-A `begin`; bản sao file dev đổi; VN-A đã có bản ghi của bước khác `forecast_consolidated` (với `vnc_forecast`); bước đã ghi `...:end` vào `trials.jsonl` (không chạy lại được); VN-A chưa xong hoặc đầu ra đổi; bước đã `done`; bước đã bắt đầu mà không có `--resume-reason`; bước phụ thuộc chưa xong hoặc đầu ra đổi; tiến trình khác đang chạy; bản ghi mất nhưng còn dấu vết.

## Nếu một bước sập

Chỉ chạy lại khi chưa in kết quả nào, kèm lý do (ghi vào log): `--step vnc_forecast --resume-reason "mất điện"`. Nếu phải sửa code: tag mới, trong `holdout_plan.json` thêm `amends` (commit của bản ghi `begin` gần nhất) và `amend_reason`; không được đổi ngày, mã băm, σ\*, thiết lập (`design_sha256` phải giữ nguyên). Nếu JM-CV không chạy xong thì bỏ JM-CV và tương phản chính, ghi lý do (cần tag sửa đổi).

## Dòng ETF E1VFVN30 (HOLDOUT_PLAN §6.16)

Chỉ nằm trong `vnc_statistics` (không bao giờ trong `vnc_forecast`), mô tả, không vào Holm. File `data/raw/LSEG/E1VFVN30.HM.xlsx` được ghim SHA-256 trong `holdout_plan.json["etf"]` (nên `design_sha256` bao phủ nó), **không** nằm trong `data_sha256` để khóa không từ chối cả holdout khi file mất. Thiếu file, sai mã băm hay bất kỳ lỗi nào của dòng này: dòng ETF bị bỏ, lý do nằm trong `vnc_etf_info_holdout.csv` và trong log, phần còn lại không đổi. `etf_line.py` đọc ô ngày trước, bỏ dòng sau ngày cắt mà không chạm ô giá (giới hạn: openpyxl tự giải mã các ô của một dòng khi trả dòng đó; ô openpyxl không giải mã được vẫn làm openpyxl lỗi). Lệnh `--preflight-etf` (b') chỉ do Thanh chạy; giấy phép LSEG của UEH chưa xác nhận: chỉ chạy cục bộ, chỉ báo cáo số tổng hợp.

## Giới hạn cần nhớ

- Khóa chống nhầm lẫn, không chống cố ý vượt qua. VN-A có thể lấy `running.lock` ngay sau khi VN-C kiểm tra (không có khóa chung giữa hai bên).
- Khi `vnc_forecast` chạy, kết quả R3 và mua-giữ 2024–2026 đã được VN-A bước 1 in ra; thiết kế đã khóa trước đó nên không đổi được (HOLDOUT_PLAN §6.2). Không hoàn toàn mù.
- MDE là xấp xỉ i.i.d.; CI bootstrap thường rộng hơn. Không dùng chữ "có ý nghĩa" cho bảng ghép.
