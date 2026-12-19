# Danh sách đọc: quant và tài chính định lượng

Soạn 2026-11-26 cho dự án này và các dự án quant cá nhân sau này. Chia theo chủ đề; mỗi bài có một dòng "đọc để làm gì".

**Lưu ý:**
- Danh sách viết từ trí nhớ của trợ lý AI, **chưa đối chiếu từng trích dẫn**. Trước khi trích trong báo cáo, kiểm tra lại tác giả, năm, tạp chí trên Google Scholar hoặc trang tạp chí.
- Bài có ★ là nên đọc trước. Bài đánh dấu [đã có] đã có ghi chú trong `lit-review/notes/`.
- Tải PDF qua thư viện UTS (đăng nhập bằng tài khoản trường) hoặc bản working paper miễn phí (SSRN, NBER, arXiv, trang tác giả).

## 1. Sách nền tảng

| | Sách | Đọc để làm gì |
|---|---|---|
| ★ | Tsay, R. S. *Analysis of Financial Time Series* (3rd ed., Wiley, 2010) | Chuỗi thời gian tài chính, GARCH, kiểm định |
| ★ | Gelman, A. et al. *Bayesian Data Analysis* (3rd ed., CRC, 2013) | Nền Bayes (chương 1–5 trước) |
| ★ | Chopin, N. & Papaspiliopoulos, O. *An Introduction to Sequential Monte Carlo* (Springer, 2020) | SMC, particle filter, đi kèm thư viện `particles` |
| | Särkkä, S. *Bayesian Filtering and Smoothing* (Cambridge, 2013) | Kalman, lọc phi tuyến |
| | West, M. & Harrison, J. *Bayesian Forecasting and Dynamic Models* (2nd ed., Springer, 1997) | DLM, discount factor |
| | Campbell, J. Y., Lo, A. W. & MacKinlay, A. C. *The Econometrics of Financial Markets* (Princeton, 1997) | Kinh tế lượng tài chính kinh điển |
| | Cochrane, J. H. *Asset Pricing* (revised ed., Princeton, 2005) | Lý thuyết định giá tài sản |
| | López de Prado, M. *Advances in Financial Machine Learning* (Wiley, 2018) | Backtest, chống overfitting, purged CV |

## 2. Yếu tố (factors) và lợi suất cổ phiếu

| | Bài | Đọc để làm gì |
|---|---|---|
| ★ | Fama, E. F. & French, K. R. (1993). Common risk factors in the returns on stocks and bonds. *Journal of Financial Economics* 33, 3–56 | Mô hình 3 yếu tố: cách dựng danh mục |
| | Fama & French (1992). The cross-section of expected stock returns. *Journal of Finance* 47, 427–465 | Quy mô, book-to-market |
| ★ | Fama & French (2015). A five-factor asset pricing model. *Journal of Financial Economics* 116, 1–22 | Thêm profitability, investment |
| ★ | Jegadeesh, N. & Titman, S. (1993). Returns to buying winners and selling losers. *Journal of Finance* 48, 65–91 | Momentum |
| | Carhart, M. M. (1997). On persistence in mutual fund performance. *Journal of Finance* 52, 57–82 | Yếu tố momentum (4 yếu tố) |
| | Novy-Marx, R. (2013). The other side of value: The gross profitability premium. *Journal of Financial Economics* 108, 1–28 | Profitability |
| ★ | Asness, C., Moskowitz, T. & Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68, 929–985 | Value và momentum trên nhiều thị trường |
| | Frazzini, A. & Pedersen, L. H. (2014). Betting against beta. *Journal of Financial Economics* 111, 1–25 | Low beta |
| | Ang, A., Hodrick, R., Xing, Y. & Zhang, X. (2006). The cross-section of volatility and expected returns. *Journal of Finance* 61, 259–299 | Biến động đặc thù |
| ★ | Amihud, Y. (2002). Illiquidity and stock returns. *Journal of Financial Markets* 5, 31–56 | Thước đo thanh khoản dễ tính, rất hợp với VN |
| | Pástor, Ľ. & Stambaugh, R. F. (2003). Liquidity risk and expected stock returns. *Journal of Political Economy* 111, 642–685 | Rủi ro thanh khoản |
| | Hou, K., Xue, C. & Zhang, L. (2015). Digesting anomalies: An investment approach. *Review of Financial Studies* 28, 650–705 | Mô hình q-factor |
| | Daniel, K. & Moskowitz, T. (2016). Momentum crashes. *Journal of Financial Economics* 122, 221–247 [đã có] | Khi nào momentum sụp |
| | Moskowitz, T., Ooi, Y. H. & Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104, 228–250 [đã có] | Trend-following |

## 3. Thị trường mới nổi và cận biên (gần với Việt Nam)

| | Bài | Đọc để làm gì |
|---|---|---|
| ★ | Rouwenhorst, K. G. (1999). Local return factors and turnover in emerging stock markets. *Journal of Finance* 54, 1439–1464 | Các yếu tố có tồn tại ở thị trường mới nổi không |
| | Bekaert, G. & Harvey, C. R. (1995). Time-varying world market integration. *Journal of Finance* 50, 403–444 | Hội nhập thị trường |
| | Griffin, J. M., Kelly, P. J. & Nardari, F. (2010). Do market efficiency measures yield correct inferences? *Review of Financial Studies* 23, 3225–3277 | Đo hiệu quả thị trường mới nổi |
| | Hou, K., Karolyi, G. A. & Kho, B.-C. (2011). What factors drive global stock returns? *Review of Financial Studies* 24, 2527–2574 | Yếu tố toàn cầu |
| ★ | Kim, K. A. & Rhee, S. G. (1997). Price limit performance: Evidence from the Tokyo Stock Exchange. *Journal of Finance* 52, 885–901 | Biên độ giá: liên quan trực tiếp đến VN-B |
| | Các bài về VN đã có trong `lit-review/topics/vietnam_market.md` | Biên độ, T+2, phí, nhà đầu tư cá nhân |

## 4. Dự báo lợi suất và nguy cơ data snooping

| | Bài | Đọc để làm gì |
|---|---|---|
| ★ | Welch, I. & Goyal, A. (2008). A comprehensive look at the empirical performance of equity premium prediction. *Review of Financial Studies* 21, 1455–1508 [đã có] | Dự báo lợi suất ngoài mẫu rất khó |
| | Campbell, J. Y. & Thompson, S. B. (2008). Predicting excess stock returns out of sample. *Review of Financial Studies* 21, 1509–1531 [đã có] | Ràng buộc giúp dự báo |
| | Rapach, D., Strauss, J. & Zhou, G. (2010). Out-of-sample equity premium prediction: Combination forecasts. *Review of Financial Studies* 23, 821–862 | Kết hợp dự báo |
| ★ | Harvey, C. R., Liu, Y. & Zhu, H. (2016). … and the cross-section of expected returns. *Review of Financial Studies* 29, 5–68 [đã có] | Ngưỡng t ≥ 3 khi thử nhiều |
| ★ | McLean, R. D. & Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance* 71, 5–32 | Anomaly yếu đi sau khi công bố |
| | Hou, K., Xue, C. & Zhang, L. (2020). Replicating anomalies. *Review of Financial Studies* 33, 2019–2133 | Đa số anomaly không lặp lại được |
| | Novy-Marx, R. & Velikov, M. (2016). A taxonomy of anomalies and their trading costs. *Review of Financial Studies* 29, 104–147 | Anomaly sau phí |

## 5. Biến động (volatility)

| | Bài | Đọc để làm gì |
|---|---|---|
| ★ | Engle, R. F. (1982). Autoregressive conditional heteroscedasticity… *Econometrica* 50, 987–1007 | ARCH |
| ★ | Bollerslev, T. (1986). Generalized autoregressive conditional heteroskedasticity. *Journal of Econometrics* 31, 307–327 | GARCH |
| | Nelson, D. B. (1991). Conditional heteroskedasticity in asset returns: A new approach. *Econometrica* 59, 347–370 | EGARCH |
| | Glosten, L., Jagannathan, R. & Runkle, D. (1993). On the relation between the expected value and the volatility of the nominal excess return on stocks. *Journal of Finance* 48, 1779–1801 | GJR, hiệu ứng đòn bẩy |
| ★ | Andersen, T., Bollerslev, T., Diebold, F. & Labys, P. (2003). Modeling and forecasting realized volatility. *Econometrica* 71, 579–625 | Realized volatility |
| ★ | Corsi, F. (2009). A simple approximate long-memory model of realized volatility. *Journal of Financial Econometrics* 7, 174–196 | HAR (nền của AU-A, VN-A) |
| | Hansen, P. R. & Lunde, A. (2005). A forecast comparison of volatility models: does anything beat a GARCH(1,1)? *Journal of Applied Econometrics* 20, 873–889 | So sánh mô hình biến động |
| ★ | Patton, A. J. (2011). Volatility forecast comparison using imperfect volatility proxies. *Journal of Econometrics* 160, 246–256 [đã có] | QLIKE |
| | Parkinson, M. (1980). The extreme value method for estimating the variance of the rate of return. *Journal of Business* 53, 61–65 | Biến động từ giá cao/thấp |
| | Garman, M. B. & Klass, M. J. (1980). On the estimation of security price volatilities from historical data. *Journal of Business* 53, 67–78 | Proxy Garman–Klass |
| | Yang, D. & Zhang, Q. (2000). Drift-independent volatility estimation based on high, low, open, and close prices. *Journal of Business* 73, 477–491 | Proxy Yang–Zhang |
| | Hansen, P. R., Huang, Z. & Shek, H. (2012). Realized GARCH. *Journal of Applied Econometrics* 27, 877–906 | GARCH kết hợp realized measure |
| ★ | Moreira, A. & Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72, 1611–1644 [đã có] | Vol-targeting |

## 6. Đánh giá dự báo và backtest trung thực

| | Bài | Đọc để làm gì |
|---|---|---|
| ★ | Diebold, F. X. & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics* 13, 253–263 | Kiểm định DM |
| | Harvey, D., Leybourne, S. & Newbold, P. (1997). Testing the equality of prediction mean squared errors. *International Journal of Forecasting* 13, 281–291 | Hiệu chỉnh mẫu nhỏ HLN |
| | Giacomini, R. & White, H. (2006). Tests of conditional predictive ability. *Econometrica* 74, 1545–1578 [đã có] | Kiểm định có điều kiện |
| ★ | Hansen, P. R., Lunde, A. & Nason, J. M. (2011). The model confidence set. *Econometrica* 79, 453–497 | MCS |
| | White, H. (2000). A reality check for data snooping. *Econometrica* 68, 1097–1126 [đã có] | Thử nhiều chiến lược |
| | Hansen, P. R. (2005). A test for superior predictive ability. *Journal of Business & Economic Statistics* 23, 365–380 [đã có] | SPA |
| | Romano, J. P. & Wolf, M. (2005). Stepwise multiple testing as formalized data snooping. *Econometrica* 73, 1237–1282 [đã có] | StepM |
| ★ | Ledoit, O. & Wolf, M. (2008). Robust performance hypothesis testing with the Sharpe ratio. *Journal of Empirical Finance* 15, 850–859 | So Sharpe hai chiến lược |
| | Lo, A. W. (2002). The statistics of Sharpe ratios. *Financial Analysts Journal* 58(4), 36–52 | Sai số của Sharpe |
| ★ | Bailey, D. H. & López de Prado, M. (2014). The deflated Sharpe ratio. *Journal of Portfolio Management* 40(5), 94–107 [đã có] | Sharpe sau khi tính số lần thử |
| | Bailey, D. H., Borwein, J., López de Prado, M. & Zhu, Q. J. (2017). The probability of backtest overfitting. *Journal of Computational Finance* 20(4), 39–69 [đã có] | PBO |
| | Politis, D. N. & Romano, J. P. (1994). The stationary bootstrap. *Journal of the American Statistical Association* 89, 1303–1313 | Bootstrap theo khối |
| ★ | Gneiting, T. & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association* 102, 359–378 | Log score, CRPS |

## 7. Bayes, mô hình trạng thái, SMC, điểm đổi chế độ

| | Bài | Đọc để làm gì |
|---|---|---|
| ★ | Hamilton, J. D. (1989). A new approach to the economic analysis of nonstationary time series and the business cycle. *Econometrica* 57, 357–384 | Markov switching |
| ★ | Kim, S., Shephard, N. & Chib, S. (1998). Stochastic volatility: likelihood inference and comparison with ARCH models. *Review of Economic Studies* 65, 361–393 | SV (nền cho VN-B) |
| | Jacquier, E., Polson, N. & Rossi, P. (1994). Bayesian analysis of stochastic volatility models. *Journal of Business & Economic Statistics* 12, 371–389 | SV Bayes bằng MCMC |
| ★ | Gordon, N., Salmond, D. & Smith, A. (1993). Novel approach to nonlinear/non-Gaussian Bayesian state estimation. *IEE Proceedings F* 140, 107–113 | Particle filter đầu tiên |
| ★ | Doucet, A. & Johansen, A. M. (2011). A tutorial on particle filtering and smoothing: Fifteen years later. In *Oxford Handbook of Nonlinear Filtering* | Bài hướng dẫn SMC |
| | Chopin, N. (2002). A sequential particle filter method for static models. *Biometrika* 89, 539–551 | IBIS (dùng trong AU-A) |
| | Del Moral, P., Doucet, A. & Jasra, A. (2006). Sequential Monte Carlo samplers. *JRSS B* 68, 411–436 | SMC sampler |
| | Andrieu, C., Doucet, A. & Holenstein, R. (2010). Particle Markov chain Monte Carlo methods. *JRSS B* 72, 269–342 | PMMH |
| | Chopin, N., Jacob, P. & Papaspiliopoulos, O. (2013). SMC². *JRSS B* 75, 397–426 | Học tham số online |
| ★ | Adams, R. P. & MacKay, D. J. C. (2007). Bayesian online changepoint detection. arXiv:0710.3742 [đã có] | BOCPD (VN-C) |
| | Fearnhead, P. & Liu, Z. (2007). On-line inference for multiple changepoint problems. *JRSS B* 69, 589–605 | Điểm đổi online |
| | Knoblauch, J. & Damoulas, T. (2018). Spatio-temporal Bayesian on-line changepoint detection with model selection. *ICML* [đã có] | BOCPD bền vững |
| ★ | Raftery, A. E., Kárný, M. & Ettler, P. (2010). Online prediction under model uncertainty via dynamic model averaging. *Technometrics* 52, 52–66 | Forgetting, DMA |
| | Koop, G. & Korobilis, D. (2012). Forecasting inflation using dynamic model averaging. *International Economic Review* 53, 867–886 | DMA trong kinh tế |
| | Johannes, M., Korteweg, A. & Polson, N. (2014). Sequential learning, predictability, and optimal portfolio returns. *Journal of Finance* 69, 611–644 [đã có] | Học Bayes tuần tự trong danh mục |
| | Nystrup, P., Lindström, E. & Madsen, H. (2020). Learning hidden Markov models with persistent states by penalizing jumps. *Expert Systems with Applications* 150, 113307 [đã có] | Jump model |
| | Shu, Y., Yu, C. & Mulvey, J. M. (2024). Downside risk reduction using regime-switching signals: a statistical jump model approach. *Journal of Asset Management* 25, 493–507 [đã có] | Jump model trong giao dịch (VN-C) |
| | Menictas, M., Oates, C. & Wand, M. P. (2025). Online semiparametric regression via sequential Monte Carlo [đã có] | Bài gốc của dự án |

## 8. Chi phí giao dịch và vi cấu trúc

| | Bài | Đọc để làm gì |
|---|---|---|
| | Roll, R. (1984). A simple implicit measure of the effective bid-ask spread. *Journal of Finance* 39, 1127–1139 | Ước lượng spread từ giá |
| ★ | Corwin, S. A. & Schultz, P. (2012). A simple way to estimate bid-ask spreads from daily high and low prices. *Journal of Finance* 67, 719–760 [đã có] | Spread từ giá cao/thấp ngày |

## 9. Học máy trong định giá tài sản

| | Bài | Đọc để làm gì |
|---|---|---|
| ★ | Gu, S., Kelly, B. & Xiu, D. (2020). Empirical asset pricing via machine learning. *Review of Financial Studies* 33, 2223–2273 | So sánh mô hình ML cho lợi suất |
| | Kelly, B., Pruitt, S. & Su, Y. (2019). Characteristics are covariances: A unified model of risk and return. *Journal of Financial Economics* 134, 501–524 | IPCA |

## Thứ tự đọc gợi ý
1. Nền: Tsay, BDA3 (chương 1–5), Diebold–Mariano, Gneiting–Raftery.
2. Dự án hiện tại: Corsi, Patton, Adams–MacKay, Raftery et al., Moreira–Muir, Ledoit–Wolf, Harvey–Liu–Zhu.
3. Dự án quant sau này (cần dữ liệu FiinPro): Fama–French 1993 và 2015, Jegadeesh–Titman, Amihud, Rouwenhorst, McLean–Pontiff, Kim–Rhee, Gu–Kelly–Xiu.
