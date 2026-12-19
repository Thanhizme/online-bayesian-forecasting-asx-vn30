# VN-C: kế hoạch đăng ký trước (bản 2, đã khóa)

Bản 1 và bản 2 viết 2026-11-25, trước khi có code hoặc kết quả VN-C nào. Bản 2 sửa theo phản biện thống kê; **khi §3–§6 và §8 khác nhau thì §8 thắng**.

## 0. Luật an toàn (không được vi phạm)

1. Dữ liệu duy nhất được đọc: `data/vn_c_dev/vn30_to_2023.csv` (SHA-256 `69c631edb5b169b5ba85e97a029d1ea8b940975dd418eebdb0dbbd9644306e8a`, ngày cuối 2023-12-29). Loader kiểm tra mã băm và từ chối ngày sau 2023-12-31. Không đọc `data/raw`, không tải mạng. Ngoại lệ duy nhất: so sánh mô tả M1 đọc `data/frozen_vn_a/vn_a_forecasts_dev_daily.csv` (chỉ dev).
2. Không sửa, thêm, xóa file trong `core/`, `australia/`, `vietnam/*.py`, `vietnam/method1_bayes_forgetting/`, `data/frozen_vn_a/`, `pyproject.toml`. Chỉ ghi trong `vietnam/method2_bocpd_vs_jump/` và `tests/test_vn_c_*.py`. Được import `core/`.
3. Không cài hoặc nâng cấp thư viện. Jump model, HMM tự viết bằng numpy/scipy/numba (không dùng `jumpmodels`, `hmmlearn`).
4. Không `git commit`, không push, không chạy `vietnam/method1_bayes_forgetting/run.py` hay `significance.py`.
5. Mỗi lần chạy trên dữ liệu thật ghi một dòng `trials.jsonl` (`core.trials.log_trial` với đường dẫn của VN-C).

## 1. Câu hỏi

Bayes (BOCPD, persistence bằng prior cố định, không tune) so với jump model (persistence bằng penalty tune theo Sharpe-CV): (Q1) BOCPD có dự báo mật độ lợi suất tốt hơn EWMA, GARCH và một Student-t không có điểm đổi không? (Q2) Likelihood bền vững (Student-t) có cần không? (Q3) Tín hiệu long/cash của hai cách khác nhau thế nào về số lần chuyển, độ trễ, và kết quả sau phí?

Kỳ vọng ghi trước: Q1 không chắc (GARCH có thể thắng); Q2 có; Q3 mô tả là chính vì mẫu ngắn.

**Điều đã biết trước (không mù):** VN-A đã chấm EWMA, GARCH-t, HAR, BayesHAR trên cùng VN30 2015–2023; lịch sử thị trường (2018, 2020, 2022) ai cũng biết.

## 2. Dữ liệu và thời điểm

- y_t = log(C_t / C_{t−1}), chỉ số giá VN30, không cổ tức. Ghi phép đổi sang % trong mô hình.
- Quyết định sau đóng cửa t, khớp ATC t+1, hưởng lợi suất đóng cửa t+1 → t+2. **Đại lượng dự báo: y_{t+2}** cho thông tin đến y_t.
- Khởi động 2012-02-06 → 2014-12-31. Chấm mật độ: quyết định từ 2015-01-01, kỳ nắm giữ kết thúc trước 2024 (như VN-A). Chấm kinh tế: từ 2017-01-01 (cần lịch sử cho λ-CV).
- Không có mô hình nào dùng thông tin sau ngày t. Có test: thay đổi dữ liệu sau t không làm đổi dự báo và tín hiệu tại t.

## 3. Mô hình mật độ cho y_{t+2}

| Tên | Định nghĩa |
|---|---|
| STATIC-t | Một đoạn duy nhất (H=0), cùng likelihood và prior với BOCPD-t |
| BOCPD-N | Likelihood N(0, σ²); trong mỗi run length, hậu nghiệm σ trên lưới rời rạc |
| BOCPD-t | Likelihood t_ν(0, s²), ν=5 cố định; hậu nghiệm log s trên lưới; run length đến R_max=1500, gộp khối lượng ở cuối |
| EWMA-N, EWMA-t | RiskMetrics λ=0,94, N và t_5 (cùng phương sai) |
| GARCH-t | GARCH(1,1)-t zero-mean, cửa sổ mở rộng, fit lại mỗi 21 ngày, dự báo phương sai 2 bước |
| HMM2-N | HMM Gauss 2 trạng thái, EM trên cửa sổ mở rộng, fit lại mỗi 21 ngày, lọc, dự báo hỗn hợp 2 bước |

- Lưới log s: 60 điểm đều, từ 0,15% đến 8%/ngày. Prior log s ~ Normal(m0, 0,6²), m0 = log(MAD chuẩn hóa của 250 ngày đầu 2012–2013), cố định.
- Hazard H=1/250 (chính); độ nhạy 1/125, 1/500 (mô tả).
- Dự báo 2 bước: đẩy phân phối run length 2 bước không quan sát (có thể có điểm đổi), rồi trộn.

**Kiểm tra tính đúng (bắt buộc, trước khi chạy dữ liệu thật):** (a) BOCPD-N trên lưới so với nghiệm liên hợp chính xác trên chuỗi ngắn (lưới mịn, prior tương ứng); (b) so với liệt kê mọi phân đoạn trên chuỗi T ≤ 10; (c) dự báo tích phân bằng 1; (d) H=0 trùng STATIC; (e) HMM: lọc so với liệt kê đường đi; (f) JM: DP so với vét cạn trên chuỗi ngắn, λ=0 ra k-means; (g) không look-ahead.

## 4. Tín hiệu long/cash (kinh tế, từ 2017)

- **JM-CV:** K=2; features Shu–Yu–Mulvey (EWM downside deviation hl 10; EWM Sortino hl 20, 60), chuẩn hóa bằng dữ liệu cửa sổ quá khứ; cửa sổ 1000 ngày (mở rộng đến khi đủ 1000); refit 126 ngày; online DP; λ chọn đầu mỗi tháng trong {5, 15, 35, 70, 150} bằng Sharpe sau phí trên 500 ngày validation bằng suy luận online. Trạng thái bear = trạng thái có lợi suất trung bình trong mẫu fit thấp hơn.
- **JM-fix:** λ=50 cố định, không CV.
- **BOCPD:** cash khi P(s_{t+2} > s_ref | y_{1:t}) > 0,5, s_ref = trung vị mở rộng của trung vị hậu nghiệm s; biến thể có trễ (vào cash > 0,7, về long < 0,3).
- **HMM:** cash khi xác suất lọc trạng thái phương sai cao > 0,5; trung bình trượt 10 ngày.
- **Vol-target:** w=min(1, σ*/σ̂) với EWMA; **B&H**.
- Phí một chiều 15/27,5/55 bps (khứ hồi 30/55/110; chính 55); tiền mặt sinh lãi 0. Dùng `core.backtest.run` với `w` cho trước.
- Báo cáo: Sharpe, MDD, số lần chuyển/năm, turnover, phí hòa vốn so với B&H, chênh lệch Sharpe với stationary block bootstrap 95% CI; trễ thêm 1, 4, 9 ngày.

## 5. Kiểm định chính (DM log score, HAC, HLN; Holm 4 phép)

- D1 BOCPD-t vs STATIC-t
- D2 BOCPD-t vs BOCPD-N
- D3 BOCPD-t vs EWMA-t
- D4 BOCPD-t vs GARCH-t

Báo cáo thêm: QLIKE (proxy `core.features.true_range_gk`), bỏ 5 ngày |d| lớn nhất, trung bình theo năm, MCS nếu dễ. Kinh tế không vào Holm và không được kết luận nhân quả.

M1 (mô tả): BOCPD-t so với VN-A EWMA/BEST trên cùng ngày.

## 6. Mô phỏng (làm trước dữ liệu thật)

Chuỗi 2 chế độ (σ thấp/cao) với đổi chế độ ngẫu nhiên, đuôi N và t_5; và chuỗi không có điểm đổi. Đo: độ trễ phát hiện trung vị, tỉ lệ báo động giả, số lần chuyển/năm cho BOCPD-N, BOCPD-t, JM-fix, HMM. Seed cố định, ≥200 chuỗi.

## 7. Holdout

VN-C không chạm 2024+ đêm nay. Kế hoạch phải được khóa **trước khi** mở holdout VN-A (2026-12-20), vì mở VN-A sẽ để lộ thông tin về cùng giai đoạn. Khóa riêng cho VN-C sẽ làm sau, chỉ khi Thanh yêu cầu.

## 8. Bản 2: các thay thế (ưu tiên hơn §3–§6)

1. **Lưới:** 300 điểm log s. CDF nội suy tuyến tính trong ô; trung vị và P(s > s_ref) tính từ CDF này. Báo cáo lại với 600 điểm; tín hiệu hai bản phải khớp ≥ 99% số ngày.
2. **Luật BOCPD chính:** hysteresis 0,7/0,3 (khởi đầu long, ở giữa giữ nguyên); luật 0,5 chỉ mô tả. s_ref(t) = trung vị của các trung vị hậu nghiệm từ 2013-01-01 đến t. Luôn báo cáo tỉ lệ ngày cash và so thêm với danh mục tỉ trọng hằng bằng exposure trung bình (mô tả, hậu nghiệm).
3. **Nhãn JM:** dữ liệu thật như §4; fit chỉ có một trạng thái → long. Mô phỏng A: trung bình 0 ở cả hai chế độ, nhãn JM theo downside deviation. Mô phỏng B: +0,08% / −0,10%, nhãn như §4.
4. **JM-CV:** bỏ 120 ngày burn-in của feature. Cửa sổ fit = min(1000, số ngày có), tối thiểu 500. Lịch refit neo một lần, cách 126 ngày, dùng chung cho CV và giao dịch; refit cuối ngày t chỉ dùng feature ≤ t. Mean/sd chuẩn hóa và centroid lấy từ cửa sổ fit, giữ đến refit sau. DP online chạy trên 1000 ngày cuối (hoặc ít hơn). CV ở quyết định đầu tháng t: 500 quyết định cuối có lợi suất đã biết (≤ t−2; nếu chưa đủ thì dùng số có); phí 55 bps khứ hồi; bắt đầu từ cash; Sharpe NaN = −∞; hòa → λ lớn hơn; tất cả −∞ → λ=50. Hàm mục tiêu có hệ số 1/2; 10 khởi tạo k-means++, seed cố định. λ chọn ở 55 bps được dùng cho mọi mức phí.
5. **Dự báo 2 bước:** π_t(s)=p(s_t|y_{1:t}) đã cập nhật y_t, chưa áp hazard; p(s_{t+2}|y_{1:t}) = (1−H)²π_t + [1−(1−H)²]·prior.
6. **Không cắt run length:** bộ lọc trên lưới π_t ∝ [(1−H)π_{t−1}+H·prior]·lik (chính xác khi H hằng). Đệ quy run length đầy đủ chỉ để kiểm thử và mô tả. y_1..y_250 dùng cả trong m0 và likelihood; chấm từ 2015 nên không rò rỉ.
7. **Prior:** m0 = log(1,4826·trung vị|y|, 250 ngày đầu). BOCPD-t, STATIC-t: tâm m0 − log 1,077. BOCPD-N: tâm đó + ½log(5/3); lưới dịch tương ứng.
8. **GARCH:** thêm mô tả GARCH-t5 (ν=5 cố định, ngoài Holm). Mật độ 2 bước = t_ν chuẩn hóa với phương sai h_{t+2} (xấp xỉ). D4 không quy riêng cho điểm đổi.
9. **EWMA:** trên y²: h_{t+1}=0,94h_t+0,06y_t²; h đầu = trung bình y² của 22 ngày đầu; h_{t+2}=h_{t+1}; EWMA-t: scale² = 0,6h.
10. **Đơn vị:** mọi log score theo đơn vị log-return (cộng log 100); phương sai chia 10⁴. M1 ghép theo ngày quyết định và kiểm tra y_next khớp ≤ 1e-10; ghi rõ VN-A dùng proxy range nên khác tập thông tin.
11. **Thêm JM-vol:** một feature log EWM √(y²) hl 10, λ=50, nhãn theo mức biến động. Không quy khác biệt JM-CV và BOCPD cho penalty hay prior. H, ν, ngưỡng cũng là lựa chọn tay.
12. **HMM:** trung bình 0; tối thiểu 500 ngày; 10 khởi tạo (seed cố định) + nghiệm cũ, lấy log-likelihood cao nhất; σ² ≥ 1e-3·phương sai mẫu; ≤ 500 vòng, tol 1e-6; trạng thái cao = σ lớn hơn. Mật độ dùng p_t P². Tín hiệu: trung bình 10 ngày nhân quả của xác suất lọc, cash khi > 0,5.
13. **DM:** `dm_test(h=2)`, hai phía, lag 7 chính; lag 21 và stationary bootstrap là độ nhạy. Holm chỉ D1–D4; kiểm định gần đúng (tham số mở rộng). D1 là kiểm tra tối thiểu; chỉ D3–D4 trả lời Q1.
14. **Tương phản kinh tế chính (mô tả):** BOCPD-hysteresis − JM-CV, 55 bps khứ hồi, trễ 0. Bootstrap dừng theo cặp trên lợi suất ròng, khối trung bình 21 (độ nhạy 10, 63), B=10.000, CI percentile, seed cố định. Các CI khác chưa hiệu chỉnh; không nói "có ý nghĩa". Không chạy lại CV theo độ trễ hay H.
15. **Mô phỏng:** T=2970, bỏ 1224 ngày đầu. Markov p = 1/400 (thấp→cao), 1/100 (cao→thấp); σ = 0,7% / 1,6% (độ lệch chuẩn; N và t5 bằng nhau). Trễ = số ngày từ đổi thật đến tín hiệu đúng, kiểm duyệt ở lần đổi kế tiếp, báo cáo tỉ lệ bỏ lỡ. Báo động giả = số lần chuyển sang cash mỗi năm khi chế độ thật thấp. Gồm JM-vol. Mô phỏng không được đổi thiết lập dữ liệu thật nếu không ghi sai lệch.
16. **Chỉ số thời gian:** w_t ghép y_{t+2}; outcome_end = ngày t+2 < 2024-01-01. QLIKE proxy = true_range_gk(C_{t+1}, H_{t+2}, L_{t+2}, C_{t+2}).
17. **Phí:** `cost_bps_side` 15 / 27,5 / 55; chính 27,5 (= 55 khứ hồi). σ* = sd(y) đến 2014-12-31; vol-target band 5%. Mọi chiến lược bắt đầu từ cash 2017 và trả phí vào lệnh. Phí hòa vốn: "không xác định" nếu lợi suất gộp ≤ B&H hoặc turnover ≤ B&H.
