# Kiểm tra repo và thư viện mã nguồn mở cho MVP

Ngày truy cập chung: **18/11/2026** (trừ khi ghi khác). Bối cảnh: `PROPOSALS.md` §1–§4 (AU-A, VN-A, VN-C).

**Cách kiểm tra.**
- Metadata lấy trực tiếp từ GitHub REST API (`/repos`, `/commits?per_page=1`, `/issues`) và PyPI JSON (`pypi.org/pypi/<pkg>/json`).
- Một số repo được `git clone --depth 1` vào thư mục tạm để **đọc mã** (không cài, không chạy): `particles`, `blackjax`, `dynamax`, `pybats`, `pydlm`, `filterpy`, `arch`, `scoringrules`, `bayesian_changepoint_detection`, `DSM-bocd`, `jump-models`, `pypbo`, `vnstock`.
- Số dòng trích dẫn ứng với commit HEAD ngày 18/11/2026; chúng có thể lệch khi repo cập nhật.
- "Commit gần nhất" là commit trên nhánh mặc định. `pushed_at` có thể mới hơn do bot. "Issue mở" là `open_issues_count` của GitHub, đã gộp cả PR.
- Những gì chưa xác minh được ghi rõ là **[chưa xác minh]**.

---

## 1. Bảng đánh giá

Chú thích cột "Dùng cho": (a) collapsed exact / DLM-discount; (b) IBIS / resample–move; (c) Student-t; B = baseline; R = regime (VN-C); E = đánh giá; D = dữ liệu; T = tái lập.

### 1.1 SMC và state-space

| Repo | Dùng cho | License | Commit gần nhất / PyPI | Trưởng thành | Lưu ý API hoặc lỗi | KHUYẾN NGHỊ |
|---|---|---|---|---|---|---|
| **`particles`** (nchopin/particles) | (b), (c); SMC² cho VN-B | MIT | Commit 24/9/2026; PyPI **0.4 (6/11/2023)**. Nhánh master có thay đổi chưa phát hành (CHANGELOG "Future release": Dirichlet, `ThetaParticles.__len__`, sửa dataset Sonar). 515 sao, 13 issue mở. | Cao về học thuật: đi kèm sách Chopin–Papaspiliopoulos 2020. Classifier "Alpha". | `smc_samplers.IBIS` (dòng 775–797): `logG` = `model.logpyt(theta, t)`. Khi resample, move gọi `model.logpost(theta, t-1)`, và hàm này mặc định **cộng lại toàn bộ** `logpyt` từ 0..t (`StaticModel.loglik`, dòng 248–280), nên chi phí là O(t) mỗi lần move. **Không có forgetting.** Muốn có forgetting thì override cả `logpyt` (trả trọng số tăng dần $\log p(y_t\mid\theta) + (\lambda-1)\log\tilde L_{t-1}(\theta)$) lẫn `loglik` (trả log-likelihood chiết khấu từ sufficient statistics). Move mặc định là random-walk Metropolis thích nghi, waste-free (`MCMCSequenceWF`). Muốn Gibbs liên hợp thì tự viết lớp con của `ArrayMCMC`/`MCMCSequence` (dòng 557–716). Tham số là structured array (`StructDist`), không phải vector phẳng. Phụ thuộc: numpy, scipy, numba, scikit-learn, joblib. Issue mở đáng chú ý: #87 (cố định seed và tái lập), #99 (MvNormal có điều kiện). | **DÙNG** cho (b)/(c), làm khung SMC và đối chiếu. Pin theo **commit hash** của master, hoặc dùng 0.4 và chấp nhận thiếu các sửa lỗi nhỏ. Thanh vẫn phải tự viết lớp `StaticModel` có forgetting (xem §3). |
| **`blackjax`** | (b) tham khảo | Apache-2.0 | Commit 11/11/2026; PyPI 1.7.1 (2/10/2026). Python ≥ 3.11, **`jax>=0.9.0`**. 1.140 sao, 57 issue mở. | Cao, cộng đồng JAX. | `blackjax/smc/partial_posteriors_path.py` là "data tempering" (IBIS dạng batch). `log_weights_fn = logpost(mask_mới) − logpost(mask_cũ)`, với mask được *khai báo* là nhị phân. Nếu truyền mask thực $\lambda^{n-i}$ thì về mặt toán học ra đúng trọng số stabilized forgetting, nhưng đây **không phải cách dùng được tài liệu hóa** [chưa xác minh khi chạy]. Commit #1072 (11/2026) đổi thứ tự thành **mutation trước reweight**, tức là API mới đổi. Đánh giá log-posterior đầy đủ ở mỗi bước nên O(n). | **THAM KHẢO** (ý tưởng mask có trọng số). Không dùng cho MVP: rủi ro JAX và API còn đổi. |
| **`pymc`** (`pm.sample_smc`) | — | Apache-2.0 (GitHub ghi NOASSERTION do file license tùy biến) [chưa đọc file] | Commit 16/11/2026; PyPI 6.4.0 (1/11/2026), Python 3.12–3.14. | Rất cao. | `sample_smc` là **tempering** từ prior đến posterior trên toàn bộ dữ liệu cố định (kernel mặc định IMH). **Không** có IBIS hay thêm dữ liệu tuần tự (docs pymc.io, truy cập 18/11/2026). | **TRÁNH** cho (b). Có thể dùng làm MCMC "offline" để kiểm tra chéo posterior tại một vài thời điểm, nhưng tầng (a) đã làm việc đó. |
| **`dynamax`** (probml) | B (Kalman), tham khảo | MIT | Commit 13/10/2026 (dependabot); PyPI 1.0.3 (13/10/2026). Python ≥ 3.10; `jax`/`jaxlib` **không pin** trong `pyproject.toml`. 1.026 sao, 83 issue mở. | Khá (bộ công cụ của sách Murphy). | LGSSM, HMM, SLDS, Kalman mở rộng, ước lượng tham số bằng EM/SGD/HMC (qua blackjax). **Không có discount factor** và không có Normal–Inverse-Gamma với phương sai chưa biết theo kiểu West–Harrison. | **TRÁNH** cho MVP. Chỉ đáng dùng nếu làm HMM Gaussian bằng JAX, mà `hmmlearn` hoặc tự viết sẽ gọn hơn. |

### 1.2 DLM / Kalman

| Repo | Dùng cho | License | Commit / PyPI | Trưởng thành | Lưu ý | KHUYẾN NGHỊ |
|---|---|---|---|---|---|---|
| **`pybats`** (lavinei, nhóm West) | (a) DLM-discount | Apache-2.0 | Commit mã cuối **24/10/2021** ("Simulation Study"); push cuối 3/5/2023; PyPI **0.0.5 (1/8/2021)**. 121 sao, 11 issue mở (gần nhất 9/2024, chưa có phản hồi). | **Ngừng phát triển.** | `dglm.dlm(..., deltrend, delregn, delVar, n0, s0)`: discount riêng cho trend và regression, **discount phương sai kiểu beta-gamma** (`delVar`), predictive Student-t với `df=n` (`dlm.loglik` dùng `stats.t.logpdf`). Đây đúng là DLM-discount West–Harrison cần cho baseline. `update.update_dlm` (dòng 65+) ngắn, dễ đọc. Lỗi tiềm ẩn: `bin_dglm.marginal_cdf` dùng `sc.misc.comb`; [chưa xác minh] hàm này đã bị gỡ khỏi SciPy hiện đại, nhưng chỉ ảnh hưởng mô hình nhị thức. Phụ thuộc nbdev, seaborn. Chưa thử với pandas 2.x / numpy 2.x. | **THAM KHẢO** (đọc `pybats/update.py`, `pybats/dglm.py` để đối chiếu công thức). Nên **tự viết** DLM-discount khoảng 80 dòng numpy và unit test so với pybats trên một chuỗi nhỏ, nếu cài được trong env riêng. |
| **`pydlm`** (wwrechard) | (a) tham khảo | BSD-3-Clause | Commit 16/8/2026 (sửa README); PyPI 0.1.1.13 (13/8/2024). 498 sao, 38 issue mở. | Trung bình, bảo trì thưa. | Có discount cho từng component (`trend(..., discount=0.95)`). Phương sai quan sát được học qua `df` và `noiseVar` (`base/kalmanFilter.py` dòng 152–156), nhưng **không có discount phương sai**, và predictive trả về dạng mean/var Gaussian, không phải Student-t. Dùng `np.matrix` (`.A1`), là API numpy đang bị khuyến cáo bỏ. | **THAM KHẢO**. Không dùng làm baseline chính. |
| **`statsmodels`** | B (HAR OLS, kiểm định phụ), Kalman MLE | BSD-3-Clause | Commit 17/11/2026; PyPI 0.15.0 (27/8/2026), Python ≥ 3.10. | Rất cao. | `UnobservedComponents` và `MLEModel` ước lượng phương sai trạng thái bằng **MLE**, không có discount factor, không Bayes. Hữu ích cho: HAR-TVP kiểu random-walk coefficients (Bekierman–Manner) qua `MLEModel`; OLS với HAC (`cov_type='HAC'`) để làm DM test. | **DÙNG** (OLS/HAC, HAR-TVP nếu kịp). |
| **`filterpy`** (rlabbe) | — | MIT | Commit 26/10/2026; PyPI **2.0.0 (26/10/2026)**. Bản trước đó (1.4.5) đứng yên nhiều năm; changelog trong repo chỉ ghi tới 1.4.5. | Thấp–trung bình (công cụ giáo khoa). | Kalman, UKF, EnKF, IMM. Không có DLM Bayes với discount hay phương sai chưa biết. Bản 2.0.0 vừa ra sau thời gian dài im lặng; nội dung thay đổi [chưa xác minh]. | **TRÁNH** (không cần). |

### 1.3 Spline mixed model (O'Sullivan)

| Repo | Dùng cho | License | Phiên bản | Lưu ý | KHUYẾN NGHỊ |
|---|---|---|---|---|---|
| **`scipy.interpolate.BSpline`** | (a)(b)(c): dựng basis B và ma trận phạt Ω | BSD-3 | SciPy 1.18.1 (21/8/2026), Python ≥ 3.12 | Có `BSpline.design_matrix(x, t, k)` (sparse) và `BSpline(...).derivative(2)`. Đủ để dựng Z kiểu ZOSull: (1) knot vector có biên lặp, (2) Ω = ∫B''B''ᵀ bằng Simpson trên lưới, (3) phân rã trị riêng Ω, (4) $Z = B\,U_Z\,\mathrm{diag}(d_Z^{-1/2})$. | **DÙNG**. |
| R **`HRW`** — hàm `ZOSull` | Đối chiếu công thức | **GPL-2 \| GPL-3** | 1.0-6 (CRAN, 23/1/2026); mã `ZOSull.r` sửa lần cuối 4/10/2021 (M. P. Wand) | Chữ ký `ZOSull(x, range.x, intKnots, drv=0)`. Mặc định: range mở rộng 5% mỗi bên; tối đa 35 knot trong theo quantile của `unique(x)`. Trả về `length(x) × (len(intKnots)+2)` cột, đã bỏ phần tuyến tính (phần đó vào X). Phạt dựa trên đạo hàm bậc 2 và phân rã trị riêng (https://rdrr.io/cran/HRW/src/R/ZOSull.r). | **THAM KHẢO**: chỉ đọc. **Không chép mã** vào repo MIT vì GPL. Viết lại theo công thức Wand & Ormerod (2008) và kiểm tra số học: chạy `ZOSull` trong R một lần, xuất CSV, so sánh, rồi chỉ commit CSV kết quả. |
| `formulaic` / `patsy` (`bs()`) | — | MIT / BSD-2 | formulaic 1.2.2 (2/6/2026); patsy 1.0.3 (29/8/2026) | `bs()` cho B-spline thường **không có** phạt O'Sullivan và không có tách mixed model. Cũng cần cẩn thận vì knot mặc định tính từ **toàn bộ dữ liệu** truyền vào, dễ gây look-ahead. | **TRÁNH** cho phần spline (tự dựng bằng SciPy). |

### 1.4 Volatility (baseline)

| Repo | Dùng cho | License | Commit / PyPI | Lưu ý | KHUYẾN NGHỊ |
|---|---|---|---|---|---|
| **`arch`** (bashtage) | B: GARCH(1,1)-t, EWMA, HAR (HARX); E: MCS, SPA, StepM, stationary bootstrap, HAC | **NCSA/University of Illinois** (dạng BSD; GitHub hiển thị NOASSERTION) | Commit 16/11/2026; PyPI **9.0.0 (11/11/2026)**, Python ≥ 3.10. 1.685 sao, 34 issue mở. | Rất cao. **Bản 9.0 có thay đổi làm đổi kết quả**: `SPA`/`StepM` nay studentize mặc định (`studentize=True`); bandwidth Newey–West tự động đổi theo gói R `sandwich`; sửa lỗi RiskMetrics2006 và GJR với phân phối skew (`doc/source/changes/9.0.rst`). Các API cần dùng: `HARX(y, lags=[1,5,22], use_rotated=True)` cho HAR **không chồng lấn** (khớp R1 M7); `EWMAVariance`; `GARCH` + `StudentsT`; `arch.bootstrap.MCS(losses, size, method="R"/"max")`; `StationaryBootstrap`; `optimal_block_length`. Mới ở 9.0: `ARCHModel.append` (thêm dữ liệu, forecast không cần ước lượng lại) rất hợp cho walk-forward. **Không có** GAS hay Realized GARCH. | **DÙNG**. **Pin `arch==9.0.*`** và ghi phiên bản trong PREREG, vì kết quả SPA/MCS đổi giữa 8.x và 9.x. |
| **`pyflux`** (RJT1990) | B: GAS, Beta-t-EGARCH | BSD-3 | Commit mã cuối **16/12/2018**; PyPI 0.4.15 (16/6/2017). 93 issue mở. | **Bỏ rơi.** Có GAS và Beta-Skew-t-EGARCH (theo tài liệu). Khả năng build trên Python 3.12 và numpy 2 [chưa xác minh, khả năng thấp vì có Cython cũ]. | **TRÁNH**. Chỉ đọc docs để lấy công thức. |
| GAS trong Python (thay thế) | B | — | — | Tìm kiếm ngày 18/11/2026 **không thấy** gói Python GAS nào được bảo trì. Bên R có `gasmodel` (arXiv 2405.05073), `GAS` (Ardia et al.), `betategarch` (Sucarrat); Julia có `ScoreDrivenModels.jl`. | **Tự viết** GAS-t / Beta-t-EGARCH bằng MLE `scipy.optimize`, khoảng 100 dòng. Đối chiếu với R `betategarch` trên một chuỗi (§3). |
| Realized GARCH (Hansen–Huang–Shek 2012) | B (nếu kịp) | — | — | Không thấy bản Python đáng tin. `arch` không có lớp này. R `rugarch` có (`realizedVol`). | **Tự viết** nếu kịp; đối chiếu bằng `rugarch` hoặc dữ liệu replication JAE (journaldata.zbw.eu). Ưu tiên thấp. |

### 1.5 BOCPD và jump model (VN-C)

| Repo | Dùng cho | License | Commit / PyPI | Lưu ý | KHUYẾN NGHỊ |
|---|---|---|---|---|---|
| **`bayesian_changepoint_detection`** (hildensia) | R: BOCPD Normal–Gamma (Student-t predictive) | MIT | Commit 6/11/2026. **PyPI đổi tên thành `bayesian-changepoint` 1.2.2 (6/11/2026)**. Hai tên cũ `bayesian-changepoint-detection` 0.2.dev1 (2019) và `bayescd` 0.4 (2022) đã đóng băng. 782 sao, 3 issue mở. | Vừa được **viết lại hoàn toàn trên PyTorch** (1.1.0), và online API đổi so với 1.0.x (CHANGELOG). Phụ thuộc duy nhất là `torch>=2.0` (nặng). Có `streaming.OnlineChangepointDetector` (`update`, `run_length_posterior`, `changepoint_probability(lag)`), likelihood `StudentT` (Normal–Gamma liên hợp), test so với scipy và liệt kê toàn bộ phân đoạn. Hiện **không có** API trả trực tiếp **mật độ dự báo hỗn hợp theo run length** cho log score [chưa thấy trong `streaming.py`]. | **THAM KHẢO / dùng làm oracle test**. Bản BOCPD Normal–Gamma dùng trong MVP nên tự viết bằng numpy (khoảng 60 dòng) để lấy predictive mixture, rồi so với gói này trong test. |
| **`DSM-bocd`** (maltamiranomontero) | R: robust BOCPD (DSM-Bayes) | MIT | Push cuối **4/8/2023**; không có trên PyPI. 25 sao. | Mã tái lập paper ICML 2023. `bocpd.py` (60 dòng, numpy/scipy) chỉ trả **ma trận R (T+1)×(T+1) dày đặc**, tức O(T²) bộ nhớ, khoảng 100 MB với T ≈ 3.600, và không trả predictive. `models.DSMGaussian.log_pred_prob` ước lượng predictive bằng **Monte Carlo với b = 20 mẫu** từ TruncatedMVN, nên **log score bị nhiễu và có bias** (log của trung bình MC). Chỉ `omega_estimator.py` cần JAX 0.4.1 + `tensorflow_probability` + `optax`; README yêu cầu Python 3.9, NumPy 1.20.3, SciPy 1.7.1, JAX 0.4.1. | **THAM KHẢO** (port `bocpd.py` + `models.DSMGaussian` sang code của mình). Cố định ω bằng tay hoặc trên warm-up thay vì dùng `omega_estimator` (JAX cũ). Tăng b hoặc dùng quadrature khi tính log score. |
| `rbocpdms` (alan-turing-institute) | R: robust BOCPD β-divergence (Knoblauch et al. 2018) | MIT | **Archived**; push cuối 1/12/2018. | Mã nghiên cứu Python 2/3 cũ, nhiều module. | **TRÁNH** (chỉ đọc nếu cần đối chiếu β-divergence). |
| **`jumpmodels`** (Yizhan-Oliver-Shu/**jump-models**) | R: statistical jump model | Apache-2.0 | Commit cuối **12/1/2025**; PyPI **0.1.1 (4/10/2024)**, release duy nhất. 173 sao. Issue mở: #5 (matplotlib bắt buộc), #6, #7. Issue #9 (TypeError "Subscripted generics…") đóng 4/8/2025 mà không có bình luận. PR #8 "Leakage audit and tests" đóng 7/6/2025, [chưa xác minh đã merge]. | Link đúng: **https://github.com/Yizhan-Oliver-Shu/jump-models**. **Phát hiện quan trọng (đọc mã):** `predict_proba_online` (`jump.py` dòng 544–563) lấy `argmin` trên `values[t]` của DP, mà `values[t] = loss_mx[t] + min(values[t-1] + Λ)` (`dp`, dòng 80–130). Nhãn hàng t vì vậy **dùng cả quan sát x_t** (lọc, không phải dự báo). Docstring "based only on data prior to that row" dễ gây hiểu nhầm. **Bắt buộc dịch tín hiệu thêm ≥ 1 ngày.** Scaler trong `preprocess.py` phải fit chỉ trên cửa sổ train. Phụ thuộc matplotlib bắt buộc. | **DÙNG** (pin `jumpmodels==0.1.1`), kèm unit test look-ahead và shift. |

### 1.6 Scoring và kiểm định

| Repo | Dùng cho | License | Commit / PyPI | Lưu ý | KHUYẾN NGHỊ |
|---|---|---|---|---|---|
| **`scoringrules`** (frazane) | E: CRPS, log score | Apache-2.0 | Commit 8/11/2026; PyPI **0.12.0 (8/11/2026)**, **Python ≥ 3.12**, numpy ≥ 2.0. 109 sao, 27 issue mở. | Có `crps_t`, `crps_normal`, `crps_mixnorm`, `crps_ensemble` (dùng cho mẫu SMC), các bản weighted `twcrps_ensemble`/`owcrps_ensemble`, `logs_t`, `logs_mixnorm`; backend numpy/numba/jax. Phiên bản 0.x nên API có thể đổi. | **DÙNG**, pin `scoringrules==0.12.*`. |
| `properscoring` | E | Apache-2.0 | **Archived**; commit cuối 12/10/2022; PyPI 0.1 (2015). Repo đã chuyển sang `properscoring/properscoring`. | Chỉ có CRPS Gaussian và ensemble. | **TRÁNH** (dùng `scoringrules`). |
| **`arch.bootstrap`** | E: MCS, SPA, stationary bootstrap | NCSA | như trên | Xem dòng `arch`. | **DÙNG**. |
| DM test | E | — | — | Không có trong `arch` hay `statsmodels` dưới dạng hàm riêng. | **Tự viết** (≈ 20 dòng: OLS hằng số trên chênh lệch loss với HAC của `statsmodels`, kèm hiệu chỉnh Harvey–Leybourne–Newbold). |
| **`pypbo`** (esvhd) | E: PBO (CSCV), PSR, DSR, MinTRL | **AGPL-3.0** | Commit 6/7/2026 (PR "claude-bug-fixes"); **không có trên PyPI**. 145 sao. | `pbo.py`: `pbo()`, `psr()`, `dsr()`, `dsr_from_returns()`, `expected_max()`, `minTRL()`. Bẫy: `dsr_from_returns` dùng Sharpe **không annual hóa** (`factor=1`), nên `test_sharpe` phải cùng tần suất; `kurtosis` là kurtosis **thô** (không trừ 3); `expected_max` báo lỗi khi N < 5. README vẫn ghi "TODO: Add test cases". AGPL lây sang mã phân phối cùng. | **THAM KHẢO** (chỉ đọc công thức). **Tự viết** PSR/DSR/PBO (khoảng 60 dòng) để repo giữ được license MIT. |
| `mlfinlab` (Hudson & Thames) | — | **Độc quyền** ("all rights reserved"); repo công khai chỉ còn docs | Commit cuối 1/12/2021; **PyPI trả 404** (18/11/2026). | Đã chuyển sang thương mại; các fork trên GitHub vẫn mang hạn chế license (theo kết quả tìm kiếm). | **TRÁNH**. |
| Ledoit–Wolf (2008), kiểm định chênh lệch Sharpe | E | — | — | **Không thấy bản Python.** Bên R có `PeerPerformance` (Ardia–Boudt, CRAN) và repo `pfnaibert/LW-SR-VAR` (sửa từ file R của M. Wolf). | **Tự viết** HAC + studentized circular block bootstrap (dùng `arch.bootstrap.CircularBlockBootstrap`). Đối chiếu số với `PeerPerformance::sharpeTesting` trên một cặp chuỗi. |

### 1.7 Dữ liệu và lịch

| Repo | Dùng cho | License | Commit / PyPI | Lưu ý | KHUYẾN NGHỊ |
|---|---|---|---|---|---|
| **`yfinance`** | D: STW.AX, IOZ.AX, ^AXJO, ^GSPC | Apache-2.0 (code); dữ liệu theo ToS Yahoo, "personal use only" (README) | Commit 15/11/2026; PyPI 1.8.0 (3/11/2026). 111 issue mở. | `download(..., auto_adjust=True)` là **mặc định** (đã đọc `multi.py` dòng 73–77): Close bị điều chỉnh âm thầm. Phải truyền `auto_adjust=False, actions=True` để lấy OHLC thô và cổ tức riêng. Có `repair=` để sửa lỗi giá. Rate limit "Too Many Requests" tái diễn (nguồn thứ cấp). Các lỗi dữ liệu đã biết với ^AXJO và STW xem `PROPOSALS.md` §2.5 và `review/R4_au_data.md`. | **DÙNG** để snapshot một lần. Pin phiên bản, lưu parquet kèm checksum, không tải lại trong pipeline. |
| **`vnstock`** (thinh-vu) | D: VN30 | **Độc quyền** (giấy phép riêng tại vnstocks.com/onboard/giay-phep-su-dung); repo GitHub chỉ còn README và LICENSE | Commit 7/11/2026 ("retire"). **PyPI `vnstock` trả 404** (18/11/2026). | README: từ thế hệ 5 dùng **lõi Rust, gói dựng sẵn**, phân phối qua "kho phân phối chính thức của Vnstock" (không qua PyPI). **Các bản trước thế hệ 6 ngừng hoạt động từ 10/11/2026.** Thế hệ 6 yêu cầu key của nguồn (khớp R4). Mã mới đặt tại github.com/vnstock-hq. | **TRÁNH làm phụ thuộc cứng.** Dùng phương án CafeF/investing.com như `PROPOSALS.md` §2.5. Nếu có key thì dùng v6 trong một env tách riêng, chỉ để tải và snapshot. |
| **`exchange_calendars`** | D: lịch XASX, XNYS | Apache-2.0 | Commit 14/11/2026; PyPI 4.13.3 (14/11/2026), Python 3.10–3.x. | **Có `XASX`**: mở 10:00, đóng 16:00, đóng sớm thường lệ **14:10** (`exchange_calendar_xasx.py` dòng 183–196). **Không có HOSE (XSTC)**: đã liệt kê toàn bộ file `exchange_calendar_*.py`. | **DÙNG** cho ASX và NYSE. Unit test các ngày 24/12, 31/12, 26/1 năm 2026–27. |
| `pandas_market_calendars` | D | MIT | Commit 15/11/2026; PyPI 5.6.1 (14/11/2026). | Có `asx.py`; **không có HOSE** (đã liệt kê thư mục `calendars/`). Phần lớn bọc lại `exchange_calendars`. | **TRÁNH** (trùng chức năng). |
| `vn-market-calendar` (DataCore-VietNam) | D: HOSE | MIT | PyPI 0.2.0 (5/6/2026), **chỉ 1 release**. | Tự nhận bao phủ HOSE/HNX/UPCOM 2000–2040, có helper T+2. **Dữ liệu ngày nghỉ chưa được đối chiếu** với thông báo của HOSE. | **THAM KHẢO**. Lịch HOSE chính lấy **ngày giao dịch thực tế từ chuỗi giá VN30** (ngày có dữ liệu = ngày giao dịch), rồi đối chiếu với thông báo lịch nghỉ HOSE (vietstock đăng lại hằng năm). |

### 1.8 Tái lập

| Công cụ | Ghi chú | KHUYẾN NGHỊ |
|---|---|---|
| `cookiecutter-data-science` (drivendataorg, MIT; commit 5/11/2026; 10.148 sao) | Cấu trúc `data/{raw,interim,processed}`, `notebooks/`, `reports/`, package nguồn; v2 có lựa chọn công cụ quản lý env [chưa đọc chi tiết v2]. | **THAM KHẢO** cấu trúc, không cần chạy cookiecutter. |
| `uv` | Một file `pyproject.toml` + `uv.lock` cho phép tái lập chính xác. Nhanh, và cả `bayesian-changepoint` lẫn `scoringrules` đều nêu cách dùng với uv. | **DÙNG** `uv` (ưu tiên hơn conda vì không cần gói C ngoài Python; `arch` và SciPy có wheel). |
| `pre-commit` + `ruff` + `pytest` | Hook ruff (lint, format), check-yaml, nbstripout cho notebook. CI GitHub Actions chạy `uv sync --frozen && pytest`. | **DÙNG**. |

---

## 2. Tech stack đề xuất cho MVP

**Python 3.12** (giao điểm của: SciPy 1.18 ≥ 3.12, `scoringrules` ≥ 3.12, `pymc` nếu dùng 3.12–3.14, `arch` ≥ 3.10). Quản lý bằng `uv` với `uv.lock` commit vào repo.

| Lớp | Gói (pin) | Lý do |
|---|---|---|
| Lõi số | `numpy>=2`, `scipy==1.18.*`, `pandas`, `numba` (tùy chọn, `particles` cần) | Mọi tầng (a)(b)(c) viết bằng numpy/scipy để kiểm soát log-weight và forgetting. |
| Tầng (a) | **Tự viết** (numpy); `pybats` chỉ để test đối chiếu trong env phụ | Không gói nào có collapsed exact trên lưới cho mixed model. |
| Tầng (b)(c) | `particles` (pin commit master) **hoặc** tự viết IBIS khoảng 200 dòng, dùng `particles.resampling` | `particles` có ESS, resampling (systematic, SSP, killing), waste-free, collector, chuẩn học thuật. Forgetting và Gibbs move phải tự viết; tham khảo `blackjax` partial posteriors. |
| Spline | `scipy.interpolate.BSpline` + bản port ZOSull tự viết; kiểm tra với R `HRW` | Không có gói Python làm sẵn. |
| Baseline | `arch==9.0.*` (EWMA, GARCH-t, HAR rotated, MCS/SPA/bootstrap); `statsmodels==0.15.*` (OLS-HAC, HAR-TVP); GAS-t tự viết | `arch` bao phủ phần lớn; GAS không có trong Python. |
| Regime | `jumpmodels==0.1.1` (kèm shift 1 ngày); BOCPD Normal–Gamma, Student-t và DSM **tự viết** (port từ `DSM-bocd`); `bayesian-changepoint==1.2.*` chỉ dùng trong test (kéo theo torch, nên đặt ở dependency group `test`) | Cần mật độ dự báo hỗn hợp cho log score/QLIKE; không gói nào trả sẵn. |
| Đánh giá | `scoringrules==0.12.*`; DM, Ledoit–Wolf, PSR/DSR/PBO tự viết | Tránh AGPL (`pypbo`) và gói độc quyền (`mlfinlab`). |
| Dữ liệu | `yfinance==1.8.*` (snapshot), `exchange_calendars==4.13.*`; VN từ CafeF/investing (tải tay) | `vnstock` v6 không có trên PyPI, cần key, license độc quyền. |
| Tái lập | `uv`, `pytest`, `hypothesis` (test bất biến tịnh tiến), `pre-commit`, `ruff`, GitHub Actions | |

**Không đưa JAX vào MVP.** Những gì JAX mang lại (`blackjax`, `dynamax`) đều không trực tiếp giải được bài toán forgetting và gây rủi ro phiên bản (§4). Bài toán có P ≈ 15–20 tham số và T ≈ 3.600–4.500, nên numpy vectorized trên N ≈ 1.000–5.000 particle là đủ nhanh.

---

## 3. Những phần BẮT BUỘC tự viết (và mã gần nhất để tham khảo)

Đường dẫn tương đối là đường dẫn trong repo tương ứng (HEAD ngày 18/11/2026).

1. **Tầng (a): collapsed exact trên lưới $(\log\sigma^2, \log\sigma_u^2)$ cho HAR + spline mixed model có forgetting.** Gồm sufficient statistics chiết khấu $X^\top W X$, $X^\top W y$, $y^\top W y$; tích phân giải tích $(\beta, u)$; predictive Student-t hỗn hợp theo trọng số lưới.
   - Tham khảo: `pybats/pybats/update.py` (`update_dlm`, dòng 65+) và `pybats/pybats/dglm.py` (lớp `dlm`: `delVar`, `loglik` Student-t) cho phần discount; `pydlm/pydlm/base/kalmanFilter.py` (`forwardFilter`, dòng 118–195) cho cập nhật `df`/`noiseVar`.
   - Phần lưới và tích phân giải tích: không có mã sẵn; theo Menictas–Oates–Wand 2025 (Algorithm 3) và BDA3 Ch. 14.
2. **DLM-discount baseline** (West–Harrison: δ cho β, δ_V cho phương sai, predictive t). Khoảng 80 dòng. Đối chiếu số với `pybats` trên một chuỗi nhỏ.
3. **IBIS với stabilized forgetting** (trọng số $p(y_{n+1}\mid\theta)\tilde L_n(\theta)^{\lambda-1}$, prior không chiết khấu, log-density đầy đủ) cùng Gibbs move liên hợp.
   - Gần nhất: `particles/particles/smc_samplers.py`, gồm `StaticModel` (dòng 215–300; override `logpyt` và `loglik`), `IBIS` (dòng 775–797), `FKSMCsampler.time_to_resample` (ESS), `ArrayMCMC`/`MCMCSequence` (dòng 557–716; viết lớp con cho Gibbs).
   - Ví dụ sử dụng: `particles/docs/source/notebooks/SMC_samplers_tutorial.ipynb` (mục IBIS, hồi quy logistic); `particles/papers/wastefreeSMC/variance_estimates_ibis.py`; `particles/papers/binarySMC/boston.py` (hồi quy trên dữ liệu thật).
   - Ý tưởng mask có trọng số: `blackjax/blackjax/smc/partial_posteriors_path.py` (dòng 40–110).
   - **Không có** ví dụ nào cho spline mixed model, cho forgetting, hay cho việc sửa log-weight Algorithm 4. Đây là đóng góp của dự án.
4. **Tầng (c): Student-t qua scale mixture** (biến ẩn $\omega_t \sim \text{Gamma}(\nu/2, \nu/2)$) bên trong IBIS. Vì không có dạng đóng, $\tilde L_n$ được tính trên dữ liệu đã lưu. Tham khảo cấu trúc như mục 3; phân phối dùng `particles/particles/distributions.py`.
5. **O'Sullivan basis (ZOSull) bằng Python.** Tham khảo công thức trong `HRW::ZOSull` (https://rdrr.io/cran/HRW/src/R/ZOSull.r; GPL nên **chỉ đọc**) và Wand & Ormerod (2008). Unit test so với CSV xuất từ R. Knot đặt theo quantile **chỉ từ dữ liệu warm-up** (PROPOSALS §2.9).
6. **BOCPD có xuất mật độ dự báo** $p(r_{t+1}\mid r_{1:t}) = \sum_\ell P(\ell\mid\cdot)\,t_{\nu_\ell}(\cdot)$ cho Normal–Gamma, Student-t và DSM.
   - Gần nhất: `DSM-bocd/bocpd.py` (60 dòng; thêm việc lưu predictive mixture và pruning K) và `DSM-bocd/models.py` (`GaussianUnknownMean`, `DSMGaussian`, `DSMBase.update_params`, dòng 368–525).
   - Oracle cho test: `bayesian_changepoint_detection/bayesian_changepoint_detection/streaming.py` và `online_likelihoods.py` (`StudentT`).
7. **Wrapper jump model online không look-ahead**: refit theo cửa sổ, scaler fit trên train, **shift 1 ngày**. Tham khảo `jump-models/jumpmodels/jump.py` (`dp` dòng 80–130, `predict_proba_online` dòng 544) và `jump-models/examples/nasdaq/example.py`, `feature.py` (features của Shu et al.).
8. **GAS-t / Beta-t-EGARCH (MLE).** Không có gói Python sống. Tham khảo công thức trong Creal–Koopman–Lucas 2013 và Harvey 2013; đối chiếu số với R `betategarch` hoặc `gasmodel`.
9. **Realized GARCH với range** (nếu kịp). Tham khảo R `rugarch` (`realGARCH`) và dữ liệu replication JAE 2012.
10. **DM test** (HAC + hiệu chỉnh HLN), **QLIKE**, **PIT/coverage**. Dùng `statsmodels` OLS `cov_type='HAC'`; kernel và bandwidth có thể lấy từ `arch/arch/covariance/kernel.py`.
11. **Kiểm định chênh lệch Sharpe theo Ledoit–Wolf (2008)**: studentized block bootstrap. Tham khảo R `PeerPerformance` (CRAN) và `github.com/pfnaibert/LW-SR-VAR`; bootstrap dùng `arch.bootstrap.CircularBlockBootstrap`.
12. **PSR/DSR/PBO (CSCV).** Đọc `pypbo/pypbo/pbo.py` (`psr` dòng 451, `dsr` dòng 481, `expected_max` dòng 581, `pbo` dòng 60) để lấy công thức; tự viết lại vì AGPL.
13. **Lịch HOSE và bảng thời gian UTC** (feature time < decision time, tích lũy lợi suất Mỹ qua ngày nghỉ châu Á và Tết). Không có gói đáng tin; `vn-market-calendar` chỉ dùng để đối chiếu.

---

## 4. Rủi ro phụ thuộc

| Rủi ro | Mức | Chi tiết | Giảm thiểu |
|---|---|---|---|
| **JAX** | Cao nếu dùng | JAX 0.12.0.1 (21/10/2026), Python ≥ 3.12. `blackjax` 1.7.1 yêu cầu `jax>=0.9.0`. `dynamax` không pin JAX. `DSM-bocd` cần JAX 0.4.1 + TFP + optax, không tương thích với JAX hiện đại [suy luận từ khoảng cách phiên bản; chưa chạy]. API JAX thay đổi thường xuyên giữa các bản 0.x. | Không dùng JAX trong MVP. Nếu cần `blackjax` thì đặt trong env riêng và pin cả `jax` lẫn `jaxlib`. |
| Gói ngừng bảo trì | Trung bình | `pybats` (mã 10/2021), `pyflux` (2018), `rbocpdms` (archived), `properscoring` (archived), `DSM-bocd` (8/2023), `jumpmodels` (1 release, commit 1/2025). | Chỉ `jumpmodels` là phụ thuộc runtime (pin 0.1.1, mã thuần Python, dễ vendor vì Apache-2.0, giữ NOTICE). Các gói còn lại chỉ tham khảo hoặc port. |
| Thay đổi kết quả do nâng phiên bản | Trung bình | `arch` 9.0 đổi mặc định SPA/StepM và bandwidth HAC. `bayesian-changepoint` đổi tên và đổi API trong 2026. `yfinance` mặc định `auto_adjust=True`. `particles` 0.4 trên PyPI cũ hơn master 3 năm. | `uv.lock` + ghi phiên bản trong PREREG; truyền tham số tường minh, không dựa vào mặc định. |
| License | Trung bình | `pypbo` AGPL-3.0; `HRW` GPL; `mlfinlab` và `vnstock` độc quyền; dữ liệu Yahoo chỉ cho personal use. | Repo MIT: không chép mã GPL/AGPL, chỉ đọc công thức. Không commit dữ liệu. |
| Nguồn dữ liệu VN | Cao | `vnstock` rời PyPI, các bản < gen 6 ngừng chạy từ 10/11/2026, cần key CTCK. | Tải tay CafeF/investing, snapshot kèm checksum (PROPOSALS §2.5). |
| Torch kéo theo | Thấp | `bayesian-changepoint` ≥ 1.1 phụ thuộc `torch>=2.0`. | Chỉ đặt trong dependency group test, hoặc bỏ. |
| Python 3.12 bắt buộc | Thấp | SciPy 1.18, `scoringrules` 0.12, JAX 0.12 đều yêu cầu ≥ 3.12. `particles` khai báo ≥ 3.9 nhưng CI cho 3.12+ [chưa xác minh]. | Chạy test `particles` trong CI ngay tuần 1. |

---

## Nguồn (truy cập 18/11/2026)

- GitHub API và mã nguồn của các repo đã nêu (clone `--depth 1` để đọc): nchopin/particles, blackjax-devs/blackjax, probml/dynamax, lavinei/pybats, wwrechard/pydlm, rlabbe/filterpy, bashtage/arch, frazane/scoringrules, hildensia/bayesian_changepoint_detection, maltamiranomontero/DSM-bocd, Yizhan-Oliver-Shu/jump-models, esvhd/pypbo, thinh-vu/vnstock, gerrymanoim/exchange_calendars, rsheftel/pandas_market_calendars.
- PyPI JSON cho toàn bộ gói trong bảng.
- PyMC docs `pymc.smc.sample_smc`: https://www.pymc.io/projects/docs/en/stable/api/generated/pymc.smc.sample_smc.html
- HRW trên CRAN: https://cran.r-project.org/package=HRW ; mã ZOSull: https://rdrr.io/cran/HRW/src/R/ZOSull.r
- gasmodel (R) paper: https://arxiv.org/abs/2405.05073
- Ledoit–Wolf R code: https://github.com/pfnaibert/LW-SR-VAR ; PeerPerformance (CRAN).
- mlfinlab (trạng thái license, qua kết quả tìm kiếm): https://awesome.ecosyste.ms/projects/github.com%2Fhudson-and-thames%2Fmlfinlab
- vn-market-calendar: https://pypi.org/project/vn-market-calendar/
