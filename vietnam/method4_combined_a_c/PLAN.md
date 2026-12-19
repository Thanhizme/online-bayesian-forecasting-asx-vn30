# VN-AC: kết hợp VN-A (biến động) và VN-C (chế độ) — kế hoạch bản 3 (chưa khóa, chờ Thanh chọn ở §7)

Bản 1 viết 2026-11-26; bản 2 cùng ngày, sau 2 phản biện (thống kê, khả thi). **Ý tưởng ghép nảy ra SAU khi đã thấy kết quả dev của VN-A và VN-C (2015–2023).** Dữ liệu dev không phải bằng chứng. Holdout ≥ 2024 chưa chạy mô hình nào, nhưng **không hoàn toàn mù**: diễn biến thị trường 2024–2026 và kết quả holdout Úc đã biết.

## 0. Luật an toàn

1. Không sửa file của VN-A (`vietnam/method1_bayes_forgetting/`, `core/`, `australia/*.py`, `vietnam/*.py`) hay các file VN-C ở commit `4ad5500`. Chỉ ghi trong `vietnam/method4_combined_a_c/` và `tests/test_vn_ac_*.py`. Không tạo `.py` ở cấp `vietnam/`. Khóa VN-AC (nếu có) dùng `.git/vn_ac_holdout/`.
2. Không đọc dữ liệu 2024+ trước khi các khóa liên quan cho phép.
3. Dev chỉ đọc hai file, kiểm SHA-256 trước khi parse:
   - `data/frozen_vn_a/vn_a_forecasts_dev_daily.csv`: `0f9fef8656d3dd8a65e431ea1b3dabcfddb263795301c7692112d20f21a8185e`.
   - `vietnam/method2_bocpd_vs_jump/results/signals_daily.csv` (không nằm trong git vì `.gitignore`): `f9618d9db77a56dde648334f8ac326ada01c66e653d6f5aeef83c0fe10d5a18d`, trùng hash ghi trong `trials.jsonl` của VN-C.
4. Chạy dev chỉ in trọng số, turnover, tương quan, MDE. **Không in Sharpe hay lợi suất** của bất kỳ chiến lược VN-AC nào trên dev.

## 1. Điều phản biện đã chỉ ra (đo trên dev, chỉ ở mức tín hiệu, không xem lợi suất)

- **Hai nguồn khớp:** 1.766 ngày chung, 0 dòng thiếu, 0 lệch `outcome_end`, |Δy_next| tối đa 1e-16. Cả hai nhắm y_{t+2}.
- **Quy tắc ghép bản 1 (w = s × min(1, σ*/√h)) gần trùng công tắc BOCPD (SW-C):** khi s=1, mục tiêu vol ≥ 0,95 ở 96% số ngày; tương quan lợi suất ròng 0,998. Lý do: BOCPD-hyst đã là tín hiệu biến động (cash khi biến động cao hơn trung vị chạy), còn σ* là độ lệch chuẩn vô điều kiện. Không có "phép ghép" thật để kiểm định. **Không đổi σ* hay ngưỡng để cứu phép ghép**, vì đó là chọn trên dev.
- **Công suất:** holdout ≈ 715 quyết định (2024-01-02 → outcome_end ≤ 2026-11-20). MDE (80%, 5% hai phía, ρ từ dev, khối 21): SW-C vs VT-A ≈ 1,6 Sharpe năm hóa; vs mua-giữ ≈ 1,7. Chỉ khoảng 2,6 lần chuyển/năm, tức 3–4 đợt cash trong holdout. **Mọi chênh Sharpe thực tế (< 0,5) không phát hiện được.**
- **Thành phần chọn sau khi thấy dev:** BOCPD-hyst đứng đầu VN-C; VT-A theo R0 (hằng ngày, dải 5%) trong khi luật đăng ký của VN-A là R3.

## 2. Đề xuất chính (phương án A): phụ lục mô tả, không phải nghiên cứu riêng

Trên holdout, chạy một lần, chỉ mô tả, đặt cạnh nhau:

| Dòng | Định nghĩa |
|---|---|
| SW-C | w = s_t (BOCPD-hyst của VN-C) |
| VT-A (R0) | `core.backtest.positions(h_t, σ*, band 0,05)` |
| VT-A (R3) | luật đăng ký của VN-A (đổi mỗi 5 quyết định) |
| C-main | xem §3; dự kiến gần trùng SW-C |
| Mua-giữ | w = 1 |

Báo cáo: Sharpe, lợi suất năm, MDD, turnover, tỉ lệ cash; chênh Sharpe SW-C − VT-A(R0) với stationary block bootstrap theo cặp (khối 21; độ nhạy 10 và 63; B = 10.000; CI 95% percentile; seed 20261126); chênh lợi suất ròng so với danh mục tỉ trọng hằng cùng exposure (Sharpe không đo được giá trị chọn thời điểm). Luôn in MDE cạnh CI. Không dùng chữ "có ý nghĩa"; không kết luận "ghép tốt hơn".

Kỳ vọng ghi trước: mọi CI chứa 0; C-main ≈ SW-C.

## 3. Định nghĩa chính xác

- **σ*** = 0,011551184542165865 (`sigma_star` đã chốt của VN-A); h_t = `var` của `BayesHAR(lam=1.0)+US+cal`.
- **C-main:** u = `core.backtest.positions(h, BacktestConfig(sigma_star=σ*, band=0.05))` trên toàn chuỗi (vị thế ảo, bắt đầu 0, cập nhật cả khi s=0); w_t = s_t·u_t. Test: s≡1 trùng VT-A(R0); h≡σ*² cho w = s (vì ngày đầu |1−0| > 0,05).
- **Phí** một chiều 27,5 bps (chính), 15 và 55 (độ nhạy). Tiền mặt lãi 0. Sharpe trên lợi suất ròng, ddof=1, ×√252.
- **Thời gian:** quyết định đầu là ngày giao dịch đầu ≥ 2024-01-02, mọi chiến lược bắt đầu từ cash; bỏ quyết định 2023-12-28/29. Quyết định cuối: outcome_end ≤ 2026-11-20 (`holdout_end` của VN-A). BOCPD chạy liên tục từ 2012, không khởi động lại.
- **Ghép:** so khớp tập (date, outcome_end) chính xác; dừng nếu thiếu dòng, khác outcome_end, hay |Δy_next| > 1e-10. Giữ mọi dòng, kể cả `clean_data=False`.
- **Biến thể mô tả, cố định từ bây giờ:** JM-CV thay BOCPD (chỉ nếu VN-C sinh JM-CV holdout); trễ thêm 1 ngày theo quy ước `signals.lag_weights` của VN-C (mọi chiến lược ở cash k ngày đầu).

## 4. Phụ thuộc và thứ tự (bắt buộc)

1. **Trước 2026-12-20:** xây phần holdout cho VN-C bằng **file mới** trong thư mục VN-C (không sửa file của `4ad5500`). Loader mới ghim hash dữ liệu ghép cắt ở 2026-11-20 (cùng dữ liệu và ngày dừng với `holdout_plan.json` của VN-A), khóa và tag riêng. Có test chứng minh: cắt ở 2023-12-29 thì giá trùng `vn30_to_2023.csv` và `BOCPD-hyst` trùng file dev.
2. **Trước 2026-12-20:** commit kế hoạch này (và code, test, MDE) với tag `pre-holdout-vn-ac`, **trước khi mở bất kỳ holdout nào**.
3. **Từ 2026-12-20:** mở VN-A (4 bước), rồi VN-C, rồi chạy VN-AC **ngay sau** khi có tín hiệu của cả hai.
4. Nếu bước 1 hoặc 2 chưa xong trước 2026-12-20 thì **hủy VN-AC**, không thiết kế lại sau khi đã thấy VN-A.

Giới hạn còn lại: bước 4 của VN-A in luôn kết quả giao dịch VN-A (gồm vol-targeting) trước khi VN-AC chạy. Vì C-main ≈ SW-C, kết quả VN-AC gần như biết trước khi VN-C mở. Đây là lý do thêm để chỉ coi VN-AC là phụ lục mô tả.

## 5. Phương án B (không khuyến nghị): thiết kế lại phép ghép

Đổi σ*, ngưỡng hay cách ghép để phép ghép khác SW-C. Mọi thay đổi như vậy được chọn **sau khi đã thấy dev**, nên phải gắn nhãn "chọn theo dev" và vẫn chỉ có MDE ≈ 1,6. Chỉ làm nếu Thanh muốn nó như một bài tập kỹ thuật.

## 6. Kiểm tra code (nếu làm)

Ghép đúng ngày; không look-ahead; hai test cơ học ở §3; phí khớp `core.backtest.run`; dev chỉ in trọng số, turnover, tương quan, MDE.

## 7. Cần Thanh chọn

- **A (khuyến nghị):** giữ VN-AC là phụ lục mô tả như §2, làm các bước §4 trước 2026-12-20.
- **B:** thiết kế lại phép ghép, ghi rõ chọn theo dev.
- **C:** bỏ VN-AC; chỉ nêu ý tưởng ghép trong phần "hướng mở rộng" của báo cáo.

## 8. Bản 3: sửa sau phản biện vòng 2 (ưu tiên hơn §0–§7 khi khác nhau)

1. **[Chặn, đã sửa] Không tạo file dữ liệu 2024+ trước 2026-12-20.** Loader holdout của VN-C ghim **mã băm các file raw** đã có trong `holdout_plan.json` của VN-A. Chuỗi giá dựng bằng `vietnam.data.load_vn30(last_day=2026-11-20)` **bên trong** bước khóa của VN-C, sau 2026-12-20. Trước ngày đó chỉ kiểm ngày và test (cắt ở 2023-12-29 thì trùng `vn30_to_2023.csv`, BOCPD-hyst trùng file dev). Thay §4.1.
2. **Phần holdout VN-C là một bản sửa đổi của VN-C**, phủ Q1–Q3: tag `pre-holdout-vn-c`, `not_before` 2026-12-20, khóa riêng ở `.git/vn_c_holdout/` (bản sao riêng của guard, vì `holdout_guard.py` ghim đường dẫn VN-A). File mới đặt trong `vietnam/method2_bocpd_vs_jump/holdout/`, để không đổi mã băm nguồn gốc của VN-C. Bản này bắt buộc sinh cả JM-CV; nếu không chạy xong trong bước khóa thì bỏ biến thể JM-CV và ghi lý do.
3. **Tương phản chính:** SW-C − VT-A(R3), vì R3 là luật VN-A đã đăng ký; k=0 tại quyết định đầu 2024. R0 chỉ là độ nhạy, gắn nhãn "chọn theo dev". Thay §2.
4. **MDE** = (z₀,₉₇₅ + z₀,₈)·√252·√(2(1−ρ)/T), Sharpe đặt 0, ρ = tương quan lợi suất ròng ngày trên dev (ghi số vào kế hoạch khi tính). Câu §1 sửa thành: "công suất phát hiện chênh 0,5 chỉ khoảng 10%".
5. **Danh mục tỉ trọng hằng:** w̄ = trung bình w_t của chính chiến lược trên holdout; vào lệnh từ cash ngày đầu (phí w̄·c), không tái cân bằng. **Bootstrap:** Politis–Romano, chỉ số chung cho cặp, seed 20261126 cho mọi (khối, phí), Sharpe tính lại mỗi mẫu với ddof=1.
6. **Đầu vào VN-A holdout:** `vn_a_forecasts_holdout_daily.csv`, kiểm hash bằng `outputs_sha256` trong bản ghi `done` của bước `forecast_consolidated`. Sửa §4: chính **bước 1** của VN-A (không phải bước 4) đã in kết quả giao dịch R3 và lưu R0–R3.
7. ρ = 0,998 ở §1 đo cho quy tắc bản 1 (không có dải); khi làm code phải kiểm lại với dải 5% và vị thế ảo ở §3.
8. Hai file đầu vào dev không nằm trong git; khi làm code, commit bản sao vào `method4_combined_a_c/inputs/` cùng mã băm.

## 9. Khuyến nghị sau vòng 2: phương án D (gộp vào VN-C)

Không làm VN-AC thành nghiên cứu riêng. Đưa **một bảng mô tả ghi trước** vào bản sửa đổi holdout của VN-C (mục 8.2): SW-C, VT-A(R3), VT-A(R0, độ nhạy), C-main, mua-giữ, cùng chênh SW-C − VT-A(R3) và chênh so với tỉ trọng hằng, kèm MDE. Như vậy bớt được một khóa và một tag, và dồn thời gian trước 2026-12-20 vào việc khóa VN-C, vốn là việc bắt buộc. Nếu việc khóa VN-C không xong trước 2026-12-20 thì bỏ cả bảng này.
