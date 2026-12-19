# Đề xuất phương pháp: bản sau phản biện (v2)

> Ngày: 2026-11-18. Thay thế `PROPOSALS_v1.md` (vẫn giữ để đối chiếu). Danh sách thay đổi và lý do: `CHANGELOG.md`.
> Dựa trên: 6 file `topics/`, hai bài phản biện `review/R1_methodology.md` (phương pháp, thống kê, novelty) và `review/R2_feasibility.md` (dữ liệu, phí, khả thi, trích dẫn), cùng vòng tìm kiếm bổ sung `review/R3_targeted_search.md` (tóm tắt ở §8). Các mục gắn nhãn **[R4]**/**[R5]** được bổ sung sau vòng 4 (`review/R4_vn_data_access.md`, `review/R4_au_data.md`) và vòng 5 (`review/R5_core_papers.md`, `notes/round5/`, `resources/`). Khi có mâu thuẫn, thông tin R4/R5 là mới nhất.
> Phạm vi đã chốt: **3 phương pháp cho VN + 3 cho Úc**, dữ liệu ngày, chỉ số và cổ phiếu lớn, mỗi bộ ít nhất 1 phương pháp Bayes. **Chưa triển khai.**

---

## 0. Đọc nhanh

### 0.1 Ba điều quan trọng nhất từ vòng phản biện

1. **Phạm vi v1 quá tải.** Chỉ riêng AU-1 hoặc VN-1 của v1 đã đủ việc cho cả kỳ nghỉ của một người mới học Bayes. Vì vậy bản này vẫn giữ **thực đơn 3 + 3** như đã chốt, nhưng thêm một **MVP bắt buộc** (§1) chỉ gồm 2 ô của thực đơn, dùng **cùng một bộ code**. Các ô còn lại là stretch hoặc future work.
2. **Sharpe không phải bằng chứng.** Với 4–6 khủng hoảng và holdout 2,9 năm, chênh lệch Sharpe nhỏ nhất phát hiện được (MDE) ≈ 1,0 (R1 §4). Thước đo chính (**primary endpoint**) của mọi phương pháp vì thế là **chất lượng dự báo hằng ngày**: log score, QLIKE, MCS trên khoảng 3.000–4.500 ngày. Sharpe sau phí chỉ là phần **mô tả**, kèm khoảng tin cậy bootstrap và MDE.
3. **Lỗi log-weight trong Menictas–Oates–Wand (2025) đã được xác nhận** (Algorithm 4 tr. 233, Algorithm 6 tr. 236 bản Wiley; Supplement S.2.3). Mô phỏng cho thấy posterior gần như không lệch nhờ có Gibbs move, nhưng **ESS sụp về 1 ở hầu hết các bước khi |ȳ|/σ lớn**. Đây là một "reproduction note" có giá trị. Chỉ nên **liên hệ riêng tác giả** sau khi bạn tự tái hiện được kết quả này.

### 0.2 Thực đơn sau phản biện

| Mã | Thị trường | Phương pháp | Bayes? | Vai trò | Thay đổi so với v1 |
|---|---|---|---|---|---|
| **AU-A** | Úc | Dự báo mật độ volatility online có **stabilized forgetting**, theo 3 tầng: (a) collapsed exact → (b) IBIS kiểu Wand (đã sửa log-weight) → (c) Student-t | ✔ | **MVP, lõi** | Sửa từ AU-1: thêm baseline collapsed, định vị lại novelty (**2/5** sau R5; R1/R3 ghi 2–3/5), sửa lệch thời gian, đổi target sang lợi suất giao dịch được; [R5] thêm baseline HARL/HARSL/SHAR/LHAR, chấm proxy bằng QLIKE |
| **VN-A** | VN | **Cùng phương pháp và cùng code** với AU-A, áp cho VN30, có điều chỉnh cho biên độ giá | ✔ | **MVP, lõi** | Mới (R1 §5.1, R2 §6) |
| **VN-C** | VN | **Timing long/cash VN30 theo regime: robust BOCPD (Bayes) so với statistical jump model** | ✔ / ✘ | MVP, lớp kinh tế | Thay VN-3 (reversal lỗ sau thuế và spread), gộp VN-2 |
| **VN-B** | VN | **SV có giá ẩn và price-limit censoring**, lọc bằng particle filter; nghiên cứu mô phỏng cùng thí nghiệm tự nhiên 15/01/2013 (ngày đã xác minh ở R4) | ✔ | Stretch (tuần 7) | Sửa từ VN-1: mô hình giá ẩn, hạ novelty xuống 3/5, bỏ Markov switching và PMMH theo quý |
| **AU-B** | Úc | **Truyền dẫn qua đêm Mỹ→ASX:** β_t của close→open qua DLM-discount; đo lường và hedging, có placebo | ✔ | Future work / phụ | Sửa mạnh từ AU-2: bỏ mục tiêu alpha open→close |
| **AU-C** | Úc | **Panel cổ phiếu ASX20 với random effects và forgetting** (Algorithm 6 của Wand, prior Huang–Wand): beta/volatility thay đổi theo thời gian có shrinkage | ✔ | Future work | Thay AU-3 (thiếu dữ liệu ngành) |

**Câu hỏi nghiên cứu thống nhất của MVP:**
> *Suy luận Bayes online có forgetting có cải thiện dự báo mật độ của lợi suất ngày (qua volatility) so với các mô hình tất định (HAR, GARCH, EWMA) ở một thị trường phát triển (ASX200) và một thị trường cận biên có biên độ giá (VN30) không? Khi nào thì SMC thực sự cần thiết so với lời giải gần chính xác? Và cải thiện đó còn lại bao nhiêu sau phí khi dùng cho volatility targeting?*

---

## 1. MVP 6–8 tuần (bắt buộc) và thứ tự ưu tiên

Nguồn: R2 §6 có điều chỉnh theo R1. Giả định 20–25 giờ/tuần. Tuần 4–5 trùng Giáng sinh và năm mới; ASX nghỉ 25/12, 28/12, 1/1, 26/1 và đóng sớm 24/12, 31/12.

| Tuần | Học (tối thiểu) | Làm | Đầu ra kiểm tra được |
|---|---|---|---|
| **0** (trước **30/11/2026**) | — | (1) **[R4] Dữ liệu VN:** phương án chính là **xuất Excel OHLC từ CafeF** (VNINDEX, VN30INDEX; tối đa 1 năm mỗi lần), đối chiếu chéo với investing.com. vnstock v6 cần key gắn với tài khoản CTCK (DNSE/SSI/TCBS/FHSC), nên hạn 30/11 chỉ còn quan trọng nếu bạn **đã có** tài khoản ở một CTCK đó. (2) Hỏi UTS Library hoặc QFRC về LSEG/Datastream và **bộ dữ liệu SIRCA nào** UTS được dùng (UTS là thành viên SIRCA, đã xác minh). (3) Tải và snapshot STW.AX, IOZ.AX, ^AXJO, ^GSPC, VN30, VN-Index, E1VFVN30, VN30F1M. Ghi version, ngày tải, nguồn và checksum. | `data/README.md` |
| **1** | BDA3 Ch. 1–3 (conjugate Normal–Inverse-Gamma, predictive Student-t) | Lịch giao dịch 3 thị trường; **bảng thời gian UTC** cùng unit test chống look-ahead; tích lũy lợi suất Mỹ qua ngày nghỉ châu Á và Tết; lọc lỗi OHLC. Baseline EWMA, GARCH(1,1)-t, HAR và HARL/LHAR (OLS rolling/expanding; [R5]). Viết và khóa **PREREG.md** (git tag). | Test pass; bảng baseline |
| **2** | Kalman/DLM, discount (Särkkä Ch. 1–6 lướt; West–Harrison phần discount) | **Tầng (a): DLM-discount và collapsed exact** cho HAR (lưới trên phương sai). Bộ đánh giá gồm log score, CRPS, QLIKE, PIT, DM, MCS. | Log score so với baseline, cả 2 thị trường |
| **3** | Importance sampling, SMC/IBIS (Doucet–Johansen §1–4; Chopin 2002) | **Tầng (b): IBIS** cho hồi quy tuyến tính (Algorithm 4 có sửa log-weight). **Kiểm chứng với posterior chính xác.** Tái hiện hiện tượng ESS sụp khi dùng log-weight như trong paper. | Đồ thị SMC khớp lời giải đóng; ESS |
| **4** | Forgetting, DMA (Raftery 2010 §3; Kulhavý–Zarrop 1993) | Thêm stabilized forgetting vào IBIS. Kiểm chứng với lời giải đóng có chiết khấu. Mô phỏng có changepoint biết trước. Online BMA trên λ (có forgetting α). | Đúng số học; ESS theo λ |
| **5** | — | Walk-forward ASX200 và VN30. So sánh (a), (b), DLM, rolling, HAR/HARL, HARSL, SHAR, LHAR, GARCH ([R5]). **VN-C:** BOCPD (Normal–Gamma, Student-t) và `jumpmodels` trên cả 2 thị trường. | **Bảng dự báo chính** |
| **6** | DSR/PBO, SPA, Ledoit–Wolf (lướt) | Lớp kinh tế: vol-targeting long/cash; phí theo 3 kịch bản; break-even; Sharpe có bootstrap và MDE. **Chạy pseudo-holdout một lần.** | Bảng sau phí |
| **7** (stretch, chọn 1) | Bootstrap PF; Tobit/censored likelihood | (i) **Tầng (c):** Student-t chỉ chạy được bằng SMC, kèm spline $f$ (Algorithm 6); **hoặc** (ii) **VN-B** dạng mô phỏng. | 1 hình, 1 bảng |
| **8** | — | Báo cáo 3–5 trang, README tái lập, CI test | Báo cáo + repo |

**Nếu trễ, bỏ theo thứ tự:** tuần 7, rồi phần SMC trên VN30 (VN30 chỉ giữ DLM/collapsed), rồi phần BOCPD của VN-C (chỉ giữ jump model làm baseline regime). **Không bao giờ bỏ** phần kiểm chứng với lời giải đóng ở tuần 3–4.

---

## 2. Hạ tầng chung (sửa theo phản biện)

Chi tiết ở `topics/backtest_methodology.md`. Các thay đổi so với v1 được đánh dấu **[mới]**.

1. **PREREG.md** khóa trước khi chạm dữ liệu 2024+ (git tag). Mỗi phương pháp có **một primary endpoint** [mới]:
   - AU-A/VN-A: chênh lệch log score trung bình so với tầng (a).
   - VN-C: QLIKE và log score của mô hình mật độ, cùng độ trễ phát hiện theo định nghĩa cơ học.
   - VN-B: bias trên mô phỏng.
2. **Pseudo-holdout** 2024-01 → 2026-11 [mới: đổi tên vì các sự kiện trong giai đoạn này đã được biết khi thiết kế]. Báo cáo chủ yếu bằng metric dự báo. Có thêm **paper trading forward** 12/2026–1/2027, chỉ để minh họa.
3. **Bảng thời gian** [mới; R1 N4, R2 T5]:
   - S&P 500 đóng cửa 16:00 New York, tương ứng **06:00–08:00 Sydney** (tùy DST) và **03:00–04:00 Hà Nội**. Như vậy lợi suất S&P của ngày Mỹ D−1 là thông tin hợp lệ trước phiên châu Á ngày D.
   - Mọi biến có timestamp UTC. Unit test kiểm tra feature time < decision time.
   - Lợi suất Mỹ được tích lũy qua các ngày châu Á nghỉ.
4. **Thực thi và horizon phải khớp nhau** [mới].
   - **Úc:** quyết định trước 10:00 ngày t+1, dùng close ASX ngày t và close S&P của ngày Mỹ t. Khớp ở **OSPA t+1 bằng STW/IOZ**. Lợi suất mục tiêu là **open-to-open** của ETF. Trước 23/6/2025, open của ETF là đấu giá so le; ghi nhận đây là giới hạn.
   - **VN:** quyết định sau close t, khớp **ATC t+1**. Vị thế chịu rủi ro ngày t+2, nên **target là σ của ngày t+2 (h = 2)**. Không khớp mua khi giá đóng ở trần; T+2.
5. **Dữ liệu** [mới; R2 N1, N4]:
   - **Không dùng open của ^AXJO**: Yahoo gán open ≈ close hôm trước, kể cả sau 6/2025.
   - Úc dùng **OHLC của STW.AX** (chuỗi có từ 1/2008, nhưng OHLC thật từ 1/2009; xem [R4] bên dưới) kèm cổ tức để có total return; IOZ.AX (từ 12/2010) để robustness. ^AXJO chỉ dùng cho close-to-close dài hạn (R2 ghi range thật từ khoảng 2002; R4 quét toàn chuỗi thấy H≠L từ 3/4/2000).
   - **[R4] Bổ sung sau khi quét toàn chuỗi Yahoo** (`review/R4_au_data.md`):
     - Open ^AXJO bằng close hôm trước ở 50–99% số ngày trong các giai đoạn 2002–03, 2012–20 và 2024–26, nhưng chỉ 4–28% trong 2004–11 và 2021–22. Như vậy lỗi phụ thuộc giai đoạn, nhưng vẫn **không dùng được** để tách overnight và intraday.
     - STW năm 2008 chỉ có close, nên range dùng được từ 2009.
     - STW có 3 dòng lỗi năm 2009 (close tròn 38,00/40,00); phải lọc.
     - Cổ tức STW trên Yahoo chỉ có từ 6/2013 và có một lần ghi trùng (9/2024). Vì vậy total return trước 2013 cần nguồn cổ tức khác.
     - **UTS là thành viên SIRCA (đã xác minh).** Nên hỏi thư viện về dữ liệu ASX qua SIRCA. Nếu có, SIRCA có thể thay Yahoo cho toàn bộ phần Úc.
     - Stooq từ 3/2026 cần API key.
   - **[R5] Proxy volatility và dữ liệu phụ** (`resources/DATA_SOURCES.md`):
     - Giữ target dựa trên OHLC.
     - Dùng **Oxford-Man RV của .AORD** (bản sao VBLab, 2000 → 02/2021; thư viện gốc ngừng từ 2022, điều khoản là "tự do dùng nếu trích dẫn") để **kiểm tra chất lượng proxy range** và chạy lại xếp hạng mô hình với RV làm proxy (robustness).
     - Covariate tùy chọn: **A-VIX = `^AXVI`** (Yahoo, từ 2008).
     - Lãi suất phi rủi ro cho Úc: RBA F1.
     - VN không có dữ liệu intraday miễn phí và không có chỉ số kiểu VIX.
     - Target RV thật chỉ thêm vào nếu SIRCA (LSEG Tick History) cấp quyền sớm.
   - VN dùng chỉ số VN30 (chính thức từ **6/2/2012**; trước đó là backfill nên không dùng) và VN-Index để robustness. MVP không cần giá thô từng mã.
   - Không commit dữ liệu (giấy phép vnstock từ 30/11/2026; theo R4, không nguồn miễn phí nào cho phép tái phân phối, trừ dataset Mendeley CC BY).
   - **[R4] Nguồn VN:**
     - Trong vnstock v6, **không có nguồn chỉ số VN nào chạy được mà không có key**. Các key DNSE/SSI/TCBS/FHSC đều gắn với tài khoản tại CTCK tương ứng. Riêng SSI phải đăng ký tại quầy và yêu cầu IP cố định.
     - **Phương án chính cho MVP:** xuất Excel OHLC từ **CafeF**, mỗi lần tối đa 1 năm, rồi đối chiếu chéo với investing.com (ToS cấm phân phối lại).
     - Dự phòng: dataset Mendeley (CC BY, 2000–2021), chưa rõ có OHLC.
     - Chất lượng giá open của chỉ số VN chưa xác minh; kiểm tra ở tuần 1.
6. **Phí:** giữ 3 kịch bản của v1 (VN 30/55/110 bps; VN30F 3/6/15 bps; Úc 20/40/80 bps khứ hồi). R2 đã kiểm tra lại là hợp lý; thuế phái sinh VN ≈ 0,85 bps/chiều. Báo cáo **break-even cost**.
7. **Kiểm định** [mới; R1 §4]:
   - Dự báo: DM với HAC, **MCS** (Hansen–Lunde–Nason 2011), **QLIKE** (Patton 2011, robust với proxy volatility có nhiễu).
   - Kinh tế: Sharpe, Sortino, MDD, CE với **stationary block bootstrap**; chênh lệch Sharpe theo **Ledoit–Wolf (2008)**; luôn báo cáo **MDE**.
   - DSR/PBO giữ lại như **chặn dưới về sự thận trọng**, không coi là bằng chứng hiệu quả. M đếm **mọi** cấu hình của mọi phương pháp, kể cả lần chạy thăm dò.
8. **Mốc khủng hoảng định nghĩa bằng luật cơ học** ghi trước [mới; R1 T12]: ngày đầu tiên drawdown từ đỉnh 252 ngày vượt 15%, **hoặc** vol 22 ngày vượt phân vị 90% của dữ liệu quá khứ. Áp cùng luật cho mọi thị trường.
9. **Hyperparameter và chuẩn hóa chỉ từ dữ liệu quá khứ** [mới; R1 T10]: σ* của vol-targeting, vị trí knot spline, chuẩn hóa covariate (rank hoặc tanh-z trên cửa sổ quá khứ).
10. **[R5] Công cụ** (`resources/REPOS.md`):
    - **Stack đề xuất:** Python 3.12 + `uv`, numpy/scipy, `particles`, `arch` (**pin phiên bản**: v9 đã đổi mặc định của SPA và HAC), `statsmodels`, `scoringrules`, `jumpmodels`, `exchange_calendars` (có XASX, **không có lịch HOSE**, phải tự dựng). Không dùng JAX.
    - `particles.IBIS` **không có forgetting**, nên phải tự viết lớp con.
    - `jumpmodels.predict_online` dùng cả x_t, nên **phải dịch tín hiệu thêm 1 ngày** để tránh look-ahead.
    - GAS, Realized GARCH và kiểm định Ledoit–Wolf phải tự viết.
    - `pypbo` (AGPL) và `HRW` (GPL): chỉ đọc công thức, không copy mã.
11. **Baseline volatility chung** [mới; R1 §3.3]: EWMA (0,94), GARCH(1,1)-t, **HAR** (Corsi 2009), **GAS/Beta-t-EGARCH** (Creal–Koopman–Lucas 2013), **Realized GARCH với range** (Hansen–Huang–Shek 2012; nếu kịp). **HAR-TVP** (Bekierman–Manner 2018) là đối thủ trực tiếp của AU-A/VN-A, cần ít nhất nêu và so sánh định tính; cài đặt nếu kịp.
    - **[R5] Bổ sung bắt buộc:** **HARL** (log-HAR OLS), **HARSL** (Bekierman–Manner), **SHAR** (Buccheri–Corsi 2021), **LHAR** (Corsi–Renò). Luôn so forgetting với HARL. Loss trên proxy là **QLIKE** (không dùng MSE trên log hay HMSE). Chi tiết: `review/R5_core_papers.md` §(b) và mục AU-A bên dưới.

---

## 3. Úc

### AU-A: Dự báo mật độ volatility online có stabilized forgetting (mở rộng Menictas–Oates–Wand 2025)  ⭐ MVP

**Câu hỏi nghiên cứu.**
- (Q1) Forgetting có cải thiện **log score của lợi suất open-to-open** của STW so với phiên bản tham số tĩnh, rolling window, HAR, GARCH và GAS không?
- (Q2) Khi nào SMC (IBIS) **thực sự cần**? Tức là khi nào nó tốt hơn lời giải collapsed gần chính xác: chỉ khi likelihood không liên hợp (Student-t), hay cả khi có nhiều tham số phương sai?
- (Q3) Trọng số và ESS của IBIS hành xử thế nào theo λ và theo số chiều P, kèm hệ quả của lỗi log-weight trong bản in?

**Mô hình.**
- **Đặc tả.** Gọi $v_t$ là proxy log-variance của ngày t, tính bằng log của **Yang–Zhang hoặc Garman–Klass từ OHLC của STW**; robustness dùng $\log(r_t^2 + c)$. Khi đó
  $$v_{t+1} = \beta_0 + \beta_d v_t + \beta_w \bar v_{t-4:t-1} + \beta_m \bar v_{t-21:t-5} + f(z_t) + \varepsilon_{t+1}.$$
  - Các thành phần HAR **không chồng lấn**, theo R1 M7.
  - $f$ là spline trên **một** chiều, $z_t$ = lợi suất S&P của ngày Mỹ t (đã biết trước OSPA t+1) hoặc lợi suất ASX ngày t (leverage effect). K ≈ 8–12 (R1 T2).
  - Dự báo mật độ của lợi suất: $r_{t+1} \mid \cdot \sim t_\nu(0, \hat\sigma_{t+1})$, với $\hat\sigma^2_{t+1}$ suy ra từ posterior predictive của $v_{t+1}$.
  - **Primary endpoint** là log score của $r_{t+1}$, đại lượng quan sát chính xác, không phải của proxy.
- **Stabilized forgetting.** $\pi_n(\theta) \propto p_0(\theta)\prod_{i\le n} p(y_i\mid\theta)^{\lambda^{n-i}}$.
  - **Prior không bị chiết khấu.** Nếu chiết khấu prior Half-Cauchy thì target trở thành improper khi $\lambda^n \le 1/2$ (R1 §2.2).
  - Trọng số tăng dần: $p(y_{n+1}\mid\theta)\,\tilde L_n(\theta)^{\lambda-1}$, với $\tilde L_n$ tính từ sufficient statistics chiết khấu **trước khi** thêm quan sát mới. **Log-density phải đầy đủ**, có số hạng $-y^\top W y/2\sigma^2$.
  - λ ∈ {1; 0,999; 0,998; 0,995}. Online BMA có forgetting α trên trọng số mô hình (Raftery et al. 2010).
  - Biến thể **partial forgetting** (Dedecius–Nagy–Kárný 2012): chỉ chiết khấu intercept và σ².
  - Ghi rõ trong báo cáo: power posterior **không** phải posterior của một mô hình sinh dữ liệu. Nó được đánh giá prequential bằng scoring rule.
- **Ba tầng suy luận:**
  - **(a) Collapsed exact.** Lưới tất định trên $(\log\sigma^2, \log\sigma^2_u)$; $(\beta, u)$ tích phân giải tích. Đây vừa là gold standard, vừa là baseline rẻ.
  - **(b) IBIS / resample–move** (Algorithm 4/6 có sửa log-weight), Gibbs move liên hợp. Unit test **bất biến tịnh tiến** của y.
  - **(c) Student-t** cho $\varepsilon$ (scale mixture). Không còn dạng đóng, nên IBIS phải tính $\tilde L_n$ trên dữ liệu đã lưu. **Đây là nơi đóng góp SMC đứng vững.**

**Tín hiệu (lớp kinh tế, chỉ mô tả).** $w_t = \min(1, \sigma^*/\hat\sigma_{t+1})$, σ* cố định từ warm-up, no-trade band. Khớp ở OSPA t+1 bằng STW/IOZ. Không dùng SPI: mỗi hợp đồng ≈ A$210k, không hợp tài khoản nhỏ.

**Baseline.** Tầng (a); DLM-discount; online SMC tĩnh (λ = 1); HAR/HARL rolling/expanding; GARCH(1,1)-t; GAS-t; EWMA; [R5] HARSL, SHAR, LHAR (xem "Thay đổi thiết kế theo R5" bên dưới; HARSL chính là HAR-TVP kiểu Bekierman–Manner).

**Đánh giá.**
- Log score (primary), CRPS, QLIKE, coverage, PIT; DM, MCS.
- Accuracy kiểu Wand của (b) so với (a); thời gian chạy.
- **ESS và tần suất resample theo λ và P.**
- Mô phỏng có changepoint.
- Kinh tế mô tả kèm MDE.

**Novelty: 2/5** (R5; sau R1/R3 là 2–3/5, lịch sử ở `CHANGELOG.md`). Đoạn dưới là lập luận ở mức R1/R3; phần cập nhật R5 nằm ngay sau.
- Forgetting và power discounting đã có từ lâu: Smith 1979; Kulhavý–Zarrop 1993.
- Sufficient statistics có forgetting trong particle filter đã có: Özkan et al. 2013; Dedecius–Hofman 2012.
- HAR có tham số thay đổi theo thời gian đã có: Bekierman–Manner 2018; Buccheri–Corsi 2021.
- **Đóng góp có thể bảo vệ là tổ hợp và đánh giá:**
  - (i) stabilized forgetting trong IBIS kiểu Menictas–Oates–Wand cho penalized-spline mixed model, kèm **phân tích trọng số và ESS**, và reproduction note về log-weight;
  - (ii) phân định rõ **khi nào SMC cần**, bằng so sánh với collapsed exact và trường hợp Student-t;
  - (iii) đánh giá OOS trung thực trên hai thị trường.

  *R3 đã kiểm tra: LF-IBIS (arXiv 2607.01741) là IBIS dạng ABC cho reinforcement learning, không có forgetting, nên **không trùng**. Chưa thấy ai làm đúng tổ hợp này, nhưng từng thành phần đều đã có (Djurić et al. 2002; Dedecius–Hofman 2012; Papež 2016; Masegosa et al. 2017), nên phải trích đủ. Theo OpenAlex, Menictas et al. 2025 chưa có bài nào trích dẫn.*

**⚠️ [R5] Cập nhật novelty sau khi đọc toàn văn** (`review/R5_core_papers.md`, `notes/round5/`): **hạ xuống 2/5.**
- Target stabilized forgetting với prior không chiết khấu đã được viết tường minh trong Özkan et al. 2013 (App. A.2).
- Masegosa et al. 2017 (ICML) gọi nó là "power prior đệ quy", và đã **học λ online** (HPP/MHPP) trên chính hồi quy tuyến tính Bayes.
- Partial forgetting đã có ở Dedecius.
- HAR có hệ số trôi theo thời gian đã có ở Bekierman–Manner 2018 và SHAR của Buccheri–Corsi 2021.
- **Lợi ích kỳ vọng nhỏ:** TVP cải thiện loss khoảng 0,1–2% trong literature. PREREG phải **đăng ký trước khả năng kết quả null**.

Phần còn bảo vệ được:
- (i) IBIS với MCMC move, kèm phân tích ESS;
- (ii) likelihood Student-t hoặc spline, nơi không có dạng đóng;
- (iii) reproduction note về lỗi log-weight;
- (iv) so sánh online BMA trên lưới λ với **HPP của Masegosa**;
- (v) đánh giá hai thị trường.

Thay đổi thiết kế theo R5:
- Thêm baseline **HARL, HARSL, SHAR, LHAR**.
- **Không** chấm bằng MSE trên log hay HMSE (không robust theo Patton 2011). Dùng **QLIKE trên proxy range không chệch**, với thành phần qua đêm là biến riêng.

**Cần học gì** (theo thứ tự):
1. Bayes cơ bản: BDA3 Ch. 1–3. Hồi quy Bayes: BDA3 Ch. 14. Hierarchical: Ch. 5, lướt.
2. MCMC, Gibbs: BDA3 Ch. 10–12. Biến phụ cho Half-Cauchy (Wand et al. 2011).
3. Kalman/DLM, discount factor: Särkkä Ch. 1–6; West–Harrison (mượn thư viện); Raftery et al. 2010 §3.
4. Importance sampling, SMC, ESS, resampling: Doucet–Johansen 2011 §1–4.
5. IBIS / resample–move: Chopin 2002; Gilks–Berzuini 2001 (tải tay).
6. **Menictas–Oates–Wand 2025 cùng Supplement**: đọc kỹ §2–5 và Algorithm 3–6.
7. Penalized spline = mixed model, O'Sullivan basis: Wand & Ormerod 2008; Ruppert–Wand–Carroll 2003 Ch. 3–4 (tải tay).
8. Forgetting: Kulhavý–Zarrop 1993; Dedecius et al. 2012 (partial forgetting); Smith 1979; [R5] Özkan et al. 2013 (App. A.2) và Masegosa et al. 2017 (HPP, ICML), cả hai có PDF ở `papers/round5/`.
9. Volatility: HAR (Corsi 2009, tải tay); proxy dựa trên range (Garman–Klass, Yang–Zhang); Patton 2011 (QLIKE); GAS (Creal et al. 2013); [R5] Bekierman–Manner 2018, Buccheri–Corsi 2021, Corsi–Renò (LHAR). Tóm tắt ở `notes/round5/`.
10. Đánh giá: Gneiting–Raftery 2007; Diebold–Mariano; MCS.

**Cần làm gì:** theo bảng §1, tuần 1–7.

---

### AU-B: Truyền dẫn qua đêm Mỹ→ASX: β_t của close→open (đo lường và hedging)  (future work / phụ)

**Câu hỏi.** Độ nhạy $\beta_t$ của **lợi suất close→open của STW** với S&P 500 ngày Mỹ trước đó thay đổi thế nào theo thời gian và theo regime? Hedge bằng β_t động có giảm phương sai sai số hedge so với β cố định hoặc rolling không?

**Những gì đã bỏ so với v1, và lý do:**
- Bỏ mục tiêu alpha open→close. Open của chỉ số trên Yahoo là close hôm trước (R2 N1). Trước 6/2025, open của chỉ số bị stale nên tạo predictability giả (R1 N5). Literature cũng không ủng hộ tiếp diễn tuyến tính: Todorova 2017 cho thấy cổ phiếu lớn của Úc **đảo chiều** sau đêm có tin rất xấu; Lou–Polk–Skouras 2019 cho thấy lợi nhuận tách hẳn giữa overnight và intraday.
- Bỏ dẫn chứng R²_OS +11%, vì đó là dữ liệu tháng; R²_OS toàn mẫu là −0,685% (R1 T9).

**Mô hình.** $r^{co}_{STW,t} = \alpha_t + \beta_t r^{SPX}_{t-1} + \delta_t \Delta AUD_{t-1} + \varepsilon_t$, dùng DLM-discount và DMA. Mở rộng: SV cho $\varepsilon$.

**Đánh giá.**
- Log score, phương sai sai số hedge (đo hằng ngày, đủ power).
- **Placebo trước và sau 23/6/2025:** nếu một hiệu ứng chỉ có trước khi bỏ mở cửa so le, đó là artifact.

**Novelty.** TB. Thiết kế gốc tách open/close: Hamao–Masulis–Ng 1990.

**Cần học.** Như AU-A tới bước 3. Thêm Hamao et al. 1990, Lou et al. 2019, Todorova 2017 và vi cấu trúc ASX.

**Cần làm.** Dữ liệu STW OHLC, ^GSPC, AUDUSD; căn giờ; DLM-discount; placebo; báo cáo β_t.

---

### AU-C: Panel cổ phiếu ASX20 với random effects và forgetting  (future work)

**Câu hỏi.** Một mô hình mixed model online $r_{it} = \alpha_i + \beta_{it} r^{mkt}_t + \varepsilon_{it}$ (với $(\alpha_i, \beta_i)$ là random effects theo prior Huang–Wand và có forgetting) có cho beta và volatility thay đổi theo thời gian **ổn định hơn và dự báo tốt hơn** rolling beta từng mã không?

**Vì sao thay AU-3.** Chỉ số ngành ASX trên Yahoo chỉ có từ 3/2013, chỉ là chỉ số giá, và không bao gồm GFC (R2 N5). Ngoài ra, 11 ngành không đủ bậc tự do (R1).

**Điểm mạnh.** Dùng lại hạ tầng của AU-A. Nối thẳng với Algorithm 6 của Wand và prior Huang–Wand 2013.

**Lưu ý.** ASX20 hiện tại là mẫu có điều kiện (survivorship). Chấp nhận được cho câu hỏi ước lượng beta, **không** dùng cho chiến lược cross-section.

**Cần học.** Như AU-A, thêm Huang & Wand 2013 (prior covariance) và Menictas–Di Credico–Wand 2023 (streamlined random effects).

---

## 4. Việt Nam

### VN-A: Dự báo mật độ volatility online có forgetting cho VN30  ⭐ MVP

**Câu hỏi.** Như AU-A (Q1, Q2). Thêm câu hỏi so sánh: **lợi ích của forgetting có lớn hơn ở thị trường cận biên** (nhiều thay đổi cấu trúc: biên độ 2013, T+2 2022, KRX 2025, nâng hạng 2026) so với ASX không?

**Điều chỉnh cho VN:**
- Lợi suất chỉ số VN30 từ 6/2/2012 (khoảng 3.600 ngày), qua Tết thì tích lũy.
- **Horizon h = 2**, vì khớp ATC t+1 (§2.4).
- Thêm covariate **tỷ lệ mã VN30 chạm trần/sàn ngày t** nếu lấy được từ dữ liệu từng mã (tùy chọn). Đây là cách nhẹ để đưa thông tin price limit vào mà không cần mô hình censoring.
- Proxy volatility từ OHLC của chỉ số VN30. **Cần kiểm tra chất lượng open/high/low của chỉ số VN** (giá trị ATO); nếu không tin cậy thì dùng $\log(r^2 + c)$.
- Lớp kinh tế: long/cash qua E1VFVN30 (từ 9/2014); trước 2015 backtest trên chỉ số. Không dùng hedge VN30F trong MVP.

**Rủi ro riêng.** Mẫu ngắn hơn ASX. Dữ liệu lấy tay từ CafeF (vnstock v6 cần key gắn tài khoản CTCK; R4), chất lượng giá open của chỉ số chưa xác minh. Chỉ số VN-Index có stale prices (ưu tiên VN30).

**Cần học / cần làm:** chung với AU-A. Thêm `topics/vietnam_market.md` A1–A3 (biên độ, T+2, phí).

---

### VN-C: Timing long/cash VN30 theo regime: robust BOCPD (Bayes) so với statistical jump model  (MVP, lớp kinh tế)

**Câu hỏi.** Hai cách mã hóa **persistence** của regime cho ra tín hiệu ổn định, ít giao dịch, và có lợi sau phí ở mức nào:
- (a) **Bayes:** BOCPD với hazard và prior **cố định từ trước** (không tune trên backtest), bản robust (Student-t hoặc DSM);
- (b) **ML:** statistical jump model với λ được tune bằng Sharpe-CV (Shu et al. 2024)?

Phép so sánh này đặc biệt có ý nghĩa ở VN, nơi phí và thuế cao, và trên cả ASX200 để đối chứng.

**Vì sao thay VN-3 và gộp VN-2.**
- VN-3 lỗ ngay cả khi phí môi giới bằng 0: thuế bán cộng spread ≈ 20–30 bps khứ hồi, ngang lợi nhuận gộp ≤ 23 bps/tuần. Con số 23 bps còn là alpha trên toàn HOSE+HNX, không phải VN30 (R1 M3, R2 N2).
- Jump model chỉ là baseline (novelty 1/5). Đặt nó **đối đầu** với một phương pháp Bayes thì tạo ra một câu hỏi thật ("prior so với penalty được tune"). Đây là ý tưởng 1 trong `regime_methods_synthesis.md`, và là phương án R1 đề xuất thay VN-3.

**Mô hình.**
- **BOCPD** (Adams–MacKay 2007): mô hình trong đoạn là Normal–Gamma, rồi Student-t, rồi DSM-robust (Altamirano et al. 2023, có code; R3 kiểm tra license).
  - Hazard H = 1/250, cố định ghi trước. Độ nhạy H ∈ {1/125; 1/500}.
  - Prior hiệu chỉnh trên dữ liệu trước giai đoạn OOS.
  - Tín hiệu: σ dự báo hỗn hợp theo run length, cộng xác suất "vừa có changepoint".
- **Jump model** (`jumpmodels`; R3 kiểm tra license và `predict_online`). Features của Shu et al. 2024, giữ cố định. λ theo Sharpe-CV, **ghi rõ đây là ngoại lệ trong PREREG** (R1 T8). Thêm một biến thể λ cố định theo số lần chuyển kỳ vọng ≈ 1/năm.
- Gaussian HMM có median filter, cùng mức làm trơn để so cho công bằng (R1 M2).

**Tín hiệu.** Exposure 0/1 hoặc liên tục. Khớp ATC t+1 (VN) hoặc OSPA t+1 (Úc). Kiểm tra trễ 2, 5, 10 ngày.

**Đánh giá.**
- Primary: QLIKE và log score của σ dự báo từ BOCPD so với EWMA/GARCH; số lần chuyển mỗi năm; độ trễ phát hiện theo mốc cơ học.
- Kinh tế mô tả: Sharpe, MDD, turnover, break-even, kèm Ledoit–Wolf và MDE. VN30 OOS bắt đầu khoảng 2017 nên MDE ≈ 0,67.
- **Mô phỏng tham số hóa** có regime để lấy phân phối độ trễ và tỉ lệ báo động giả.

**Novelty.** TB: so sánh trực tiếp prior Bayes với penalty được tune, trên thị trường cận biên có ma sát thật, với kiểm định trung thực. Ghi chú: kết quả "đơn giản thắng" vẫn là kết quả hợp lệ.

**Cần học:**
1. BOCPD (Adams–MacKay 2007, đã có note); robust BOCPD (Knoblauch et al. 2018; Altamirano et al. 2023).
2. Jump model (Nystrup et al. 2020, tải tay; Shu et al. 2024); HMM filtered và smoothed (Bulla et al. 2011).
3. Vol-targeting và phản biện của nó (Moreira–Muir 2017; Cederburg et al. 2020).
4. Ledoit–Wolf 2008; block bootstrap; DSR/PBO.

**Cần làm:** tuần 5–6 của §1. Hạ tầng dùng chung với VN-A/AU-A.

---

### VN-B: SV có giá ẩn và price-limit censoring, lọc bằng particle filter  (stretch: tuần 7, dạng mô phỏng)

**Câu hỏi.**
- (1) Trên dữ liệu mô phỏng có biên độ ±7%: bỏ qua censoring, hoặc dùng censoring kiểu "mất hẳn" như v1, làm lệch φ, τ, $h_t$ và độ trễ phát hiện bao nhiêu so với mô hình **giá ẩn** đúng?
- (2) **Thí nghiệm tự nhiên 15/1/2013** (HOSE nới biên độ từ ±5% lên ±7%): mô hình đúng không nên cho volatility ẩn "nhảy" tại ngày này. Mô hình bỏ qua censoring sẽ cho một bước nhảy giả.

**Mô hình (sửa theo R1 N1).**
- $\log P^*_t = \log P^*_{t-1} + \mu + e^{h_t/2}\varepsilon_t$, $\varepsilon_t \sim t_\nu$ với ν có prior chặt trong [5, 30].
- $h_t = \bar h + \phi(h_{t-1} - \bar h) + \tau\eta_t$. **Một regime**; Markov switching chỉ thêm nếu log score ủng hộ (R1 T4).
- $\log P_t = \text{clip}(\log P^*_t, \log L^-_t, \log L^+_t)$, với $L^\pm$ tính từ **giá tham chiếu của Sở**. Biên độ trong log là bất đối xứng: +0,0677 / −0,0726.
- Khoảng chênh $g_t = \log P^*_t - \log P_t$ nằm trong trạng thái particle, nên phần bị cắt **dồn sang ngày sau** đúng như cơ chế thật (continuation +1,18% của Truong et al. 2007).
- Lợi suất định nghĩa là $r_t = \log(P_t/\text{Ref}_t)$ (R1 T7).
- Suy luận:
  - **Bước 0:** đếm tần suất chạm biên theo mã và năm, để biết censoring có đủ thường xuyên không (R1 T6).
  - Bootstrap/APF với tham số cố định cho phần mô phỏng.
  - Dữ liệu thật: **SMC² một lượt** (`particles`) hoặc PMMH một lần cộng refit năm, **không** PMMH theo quý (R1 T5).
  - Chọn số particle theo tiêu chí độ lệch chuẩn của log-likelihood (Doucet et al. 2015; Pitt et al. 2012).

**Baseline.** SV bỏ qua censoring; **censored-GARCH-t bằng MLE** (kiểu Wei 2002); GAS-t.

**Novelty (sau phản biện): 3/5.**
- Censoring do price limit **đã có**: Kodres 1993 (Tobit-GARCH); Chou 1997 (Gibbs, biến ẩn, Đài Loan); Calzolari–Fiorentini 1998; Wei 2002 (censored-GARCH Bayes); Wei–Chiang 2004; **Hsieh–Yang 2009 (censored SV)**. **Bắt buộc trích dẫn** các bài này.
- Phần còn lại có thể là mới:
  - (i) áp cho VN;
  - (ii) lọc **online** bằng particle filter với trạng thái giá ẩn;
  - (iii) hệ quả lên độ trễ phát hiện;
  - (iv) thí nghiệm tự nhiên 2013.
- **Theo R3:** Hsieh–Yang 2009 ước lượng **offline**, gần như chắc chắn bằng MCMC (suy từ danh mục tham khảo; toàn văn bị paywall). Wei 2002 có thể đã xử lý chuỗi nhiều ngày chạm biên liên tiếp bằng Gibbs. Vì vậy **không được nhận** là người đầu tiên mô hình hóa phần dồn sang ngày sau. Novelty còn lại là (ii) lọc **online** bằng PF, (iii) độ trễ phát hiện, và (iv) natural experiment **cho HOSE**. Thiết kế dùng đợt đổi biên độ làm thí nghiệm tự nhiên đã có ở ChiNext (Tang 2023), Đài Loan 2015 và Hàn Quốc 2015, nên cần trích các bài này. **Vẫn phải đọc toàn văn Hsieh–Yang 2009 và Wei 2002 trước khi chốt** (tải tay qua UTS).
- ✅ **[R4] Ngày đổi biên độ đã xác minh: 15/01/2013**, áp dụng cho cả hai sàn: HOSE ±5% → ±7%, HNX ±7% → ±10%. UBCKNN công bố ngày 09/01/2013; bản tin phiên 15/01 có mã HOSE tăng 6,84%. Mốc "tháng 6/2013" không có nguồn. Cơ sở pháp lý: TT 74/2011/TT-BTC. Số hiệu văn bản chấp thuận năm 2013 chưa tìm được. HOSE cũng điều chỉnh giá tham chiếu khi trả cổ tức tiền mặt (QĐ 352/QĐ-SGDHCM 2021, Điều 10.3). Chi tiết: `review/R4_vn_data_access.md`.
- Censoring chỉ có ý nghĩa ở **cấp cổ phiếu hoặc ETF**, vì chỉ số VN30 gần như không bao giờ chạm biên. VN-B vì vậy làm trên 3–5 mã, không làm trên chỉ số.

**Dữ liệu.** 3–5 mã niêm yết liên tục từ 2010. Giá tham chiếu, hoặc lợi suất so với tham chiếu, cần kiểm chứng trên vài ngày GDKHQ (R2 N4.3).

**Cần học.** Nền của AU-A tới bước 4; SV (Kim–Shephard–Chib 1998 §1–3); PMMH và SMC² (Andrieu et al. 2010; Chopin et al. 2013; docs `particles`); Tobit và censored likelihood; các paper price limit ở trên.

**Cần làm.** Bước 0 → mô phỏng 3 mô hình → thí nghiệm 2013 → (nếu kịp) 3–5 mã.

---

## 5. Lộ trình học (gắn với MVP)

| Tuần | Chủ đề | Tài liệu (đã xác minh tồn tại) | Dùng ngay cho |
|---|---|---|---|
| 1 | Bayes cơ bản, conjugacy, predictive t | BDA3 Ch. 1–3 (PDF miễn phí, trang Gelman) | Tầng (a) |
| 2 | Kalman, DLM, discount, forgetting | Särkkä & Svensson 2023 Ch. 1–6 (bản online); Raftery et al. 2010 §3; Kulhavý–Zarrop 1993 | DLM, collapsed |
| 3 | Importance sampling, SMC, ESS, resampling, IBIS | Doucet–Johansen 2011 §1–4; Chopin 2002 (tải tay); BDA3 §10.4 | Tầng (b) |
| 4 | Gibbs, Half-Cauchy biến phụ; đọc kỹ Menictas–Oates–Wand 2025 | BDA3 Ch. 11; Wand et al. 2011; paper và Supplement | Tầng (b) + forgetting |
| 5 | BOCPD, jump model, HMM filtered | Adams–MacKay 2007; Shu et al. 2024; Bulla et al. 2011 | VN-C |
| 6 | Đánh giá dự báo và backtest | Gneiting–Raftery 2007; Patton 2011; Hansen et al. 2011 (MCS); Ledoit–Wolf 2008; Bailey–López de Prado 2014 | Bảng kết quả |
| 7 | (stretch) Spline mixed model **hoặc** SV/PF/censoring | Wand–Ormerod 2008 / KSC 1998; Doucet–Johansen §2; Hsieh–Yang 2009 | Tầng (c) hoặc VN-B |

Không cần học trước: MSSV, SMC² (trừ khi làm VN-B), BONE, Markov-switching GARCH, Bayesian VAR.

---

## 7. Giới hạn của lit review (cần biết khi viết báo cáo)

- Các tài liệu sau mới chỉ đọc abstract hoặc qua nguồn thứ cấp: Nystrup 2020, Aydınhan 2024, Cederburg 2020, Hoang & Luu (MS-GARCH VN), Vo & Phan (herding), Mian & Adam 2000, Rapach et al. 2013, Fearnhead–Liu 2007, Hsieh–Yang 2009 và các paper price limit (Wei 2002, Chou 1997). [R5] Cũng chưa có toàn văn: **Corsi 2009, Chopin 2002, Djurić et al. 2002, Molnár 2012** (`notes/round5/not_obtained_djuric_chopin_molnar_hsieh_wei.md`). Xem `MANUAL_DOWNLOAD.md`.
- [R5] Bekierman–Manner 2018, Patton 2011 và Buccheri–Corsi 2021 mới đọc bản WP/accepted; số liệu có thể lệch nhẹ so với bản tạp chí.
- Gắn nhãn đúng loại tài liệu khi trích:
  - Working paper: Allen et al. 2012, Truong et al. 2007, Siliverstovs 2015 (bản WP).
  - Kỷ yếu hội nghị: Henker et al. 2011 (số liệu giải mã thủ công).
  - Preprint: Murru–Wand 2026.
  - Tạp chí trong nước: Hoang et al. 2022.
- Các con số "đã khớp note" (R1 phụ lục A) kế thừa độ tin cậy của notes.
- Biểu phí gốc SSI/VND/TCBS/VPS chưa tìm được; IM VN30F 17% mới qua báo chí.
- ~~Kiểm tra Yahoo dựa trên mẫu nhỏ.~~ [R4] Đã quét toàn chuỗi ^AXJO, STW.AX, IOZ.AX (`review/R4_au_data.md` §1). Chất lượng open của chỉ số VN vẫn chưa kiểm, làm ở tuần 1.

---

## 8. Cập nhật từ vòng tìm kiếm bổ sung (R3)

Nguồn: `review/R3_targeted_search.md`. Phần lớn chỉ đọc abstract hoặc bản ghi thư mục; PDF đã tải nằm ở `papers/round3/`. Bảng giữ kết luận của R3; chỗ nào đã bị R4/R5 thay thế thì có ghi chú **[R4]**/**[R5]** ngay trong ô.

| Câu hỏi | Kết luận | Hệ quả cho thiết kế |
|---|---|---|
| Hsieh–Yang 2009: PF hay MCMC? Có giá ẩn không? | Offline, gần như chắc chắn MCMC (suy luận). Wei 2002 có thể đã xử lý chạm biên nhiều ngày. Chưa thấy PF online cho SV có giá ẩn và price limit. | VN-B: novelty dựa vào lọc online, độ trễ phát hiện và natural experiment HOSE. Không nhận "đầu tiên mô hình hóa phần dồn". Đọc toàn văn 2 bài trước khi chốt. |
| Natural experiment đổi biên độ | Đã có cho ChiNext (Tang 2023), Đài Loan 2015, Hàn Quốc 2015. HOSE chưa ai làm. ~~Ngày đổi của HOSE mâu thuẫn (15/1/2013 hay 6/2013).~~ **[R4] Đã xác minh: 15/01/2013** (HOSE ±5% → ±7%, HNX ±7% → ±10%); mốc 6/2013 không có nguồn. | Trích các bài trên. Dùng 15/01/2013; số hiệu văn bản chấp thuận 2013 vẫn chưa tìm được (chỉ cần để trích). |
| LF-IBIS 2026 có trùng AU-A không? | Không: đó là IBIS dạng ABC cho RL, không có forgetting. | Theo R3, novelty của AU-A giữ ở mức 2–3/5 (tổ hợp và đánh giá). **[R5] Hạ xuống 2/5** (Özkan 2013 App. A.2; Masegosa 2017 HPP, ICML). Trích Djurić 2002, Dedecius–Hofman 2012, Papež 2016, Masegosa 2017. |
| BOCPD làm risk overlay, có backtest sau phí | Chưa thấy bài peer-reviewed nào; chưa có cho ASX/VN. `DSM-bocd`: MIT license, cập nhật 8/2023, phụ thuộc JAX 0.4.1 (có thể phải ghim phiên bản). | VN-C có khoảng trống thật. Nếu DSM-bocd khó cài thì dùng BOCPD Student-t tự viết. |
| HAR khi chỉ có OHLC ngày; HAR cho VN | Chưa thấy HAR cho VN30/VN-Index. Nên dùng Garman–Klass/Parkinson **cộng thành phần qua đêm**, chấm bằng QLIKE (Korkusuz et al. 2023; Molnár 2012). Rodriguez et al. (arXiv 0901.1315) có SV dùng OHLC, ước lượng bằng SMC. **[R5]** Tác giả đầu của arXiv 0901.1315 là **ter Horst** (trích "ter Horst et al. 2009"); Korkusuz et al. 2023 dùng RV 5 phút làm target, range chỉ là biến X. | AU-A/VN-A: proxy = range trong ngày + (open_t − close_{t−1})². Úc lấy từ STW. **[R5]** Thành phần qua đêm nên là **biến hồi quy riêng**, không cộng gộp vào proxy (xem AU-A). Trích ter Horst et al. như hướng liên quan. |
| `jumpmodels` | Bản 0.1.1, Apache-2.0, có `predict_online`. Ứng dụng châu Á mới có Nhật. | Dùng được cho VN-C. VN là ứng dụng mới cho thị trường mới nổi. |
| Panel random effects có forgetting (AU-C) | Mới tìm nhanh được Bauer et al. 2008, Feng & He; kết luận còn yếu. | AU-C giữ ở mức future work; cần lit review riêng nếu chọn. |
