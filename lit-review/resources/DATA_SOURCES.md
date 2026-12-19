# Nguồn dữ liệu: realized volatility, intraday, chỉ số volatility, lãi suất phi rủi ro

Bổ sung cho `PROPOSALS.md` §2.5, `review/R4_au_data.md` và `review/R4_vn_data_access.md`.
Mọi link được truy cập ngày **18/11/2026**, trừ khi ghi khác.

Quy ước trạng thái:
- **Đã xác minh**: đã mở trang, tài liệu hoặc file và thấy đúng nội dung được ghi.
- **Một phần**: thấy được một phần, phần còn lại suy ra.
- **Chưa xác minh**: chỉ thấy qua snippet tìm kiếm, nguồn thứ cấp, hoặc không mở được trang.

Trong lúc khảo sát **không tải dữ liệu giá hàng loạt**. Ngoại lệ duy nhất là hai request nhỏ để kiểm tra metadata: (i) metadata Yahoo của `^AXVI` (5 ngày); (ii) phần header của file CSV RBA F1, là lãi suất chứ không phải giá.

---

## 1. Oxford-Man Institute Realized Library (OMI RL)

### 1.1 Trạng thái

- **Đã ngừng từ giữa 2022.** Bài VOLARE (Cipollini et al., arXiv 2602.19732) viết: *"since its discontinuation in mid-2022, no open-access databases providing comparable data coverage or regular updates are available"*. Tài liệu `oxfordman` của gói R `bvhar` cũng ghi thư viện "had been discontinued, so the source could not be listed".
- Domain gốc `realized.oxford-man.ox.ac.uk` **không còn phân giải DNS** (lỗi ENOTFOUND, kiểm tra ngày 18/11/2026). Công cụ của tôi không truy cập được Wayback Machine, nên chưa xác minh được bản lưu trữ của trang tải.

### 1.2 Chuỗi .AORD (All Ordinaries)

- **Có .AORD.** Theo trang dataset của VBLab, AORD có dữ liệu **từ 04/01/2000** trong bản snapshot kết thúc ngày 02/02/2021. Bản cuối cùng của OMI RL kéo tới khoảng 6/2022; Chi–Gao–Wang (arXiv 2410.22706) dùng mẫu tháng 5/2002 – tháng 6/2022 có AORD.
- **Có 12 measure:** `rv5`, `rv5_ss`, `rv10`, `rv10_ss`, `bv`, `bv_ss`, `medrv`, `rk_parzen`, `rk_th2`, `rk_twoscale`, `rsv`, `rsv_ss`. Ngoài ra có `open_price`, `close_price`, `open_time`, `close_time`, `open_to_close`, `nobs`, theo tài liệu `bvhar`.
- **Lưu ý:** AORD là chỉ số All Ordinaries, không phải ASX200. Hai chỉ số tương quan rất cao nhưng không trùng nhau. RV của OMI là **open-to-close**, không gồm phần qua đêm.

### 1.3 Bản sao hoặc mirror

| Nguồn | Nội dung | Giai đoạn | Phí / quyền | License | Link | Trạng thái |
|---|---|---|---|---|---|---|
| OMI RL (gốc) | ~31 chỉ số, 12 measure, gồm .AORD | 2000 → ~6/2022 | Từng miễn phí; **đã ngừng** | Điều khoản gốc: *"Researchers may use this library freely without restrictions so long as they quote in any work which uses it"* (trích Heber, Lunde, Shephard & Sheppard 2009). Đọc lại qua VBLab, không phải từ trang gốc. | `https://realized.oxford-man.ox.ac.uk/` (đã chết) | Đã xác minh là ngừng (DNS + 2 nguồn thứ cấp) |
| **VBLab** (toolbox VB của Tran, Nguyen et al.), dataset `RealizedLibrary` | 31 chỉ số, gồm **AORD 04/01/2000–02/02/2021**, 12 measure | 2000–02/2021 | Miễn phí | Trang ghi lại đúng điều khoản trích dẫn của OMI ở trên. **Chưa thấy license riêng cho bản sao.** | `https://vbayeslab.github.io/VBLabDocs/datasets` | Đã xác minh danh mục. **Chưa xác minh** file tải về và cách nạp (trang không nêu hàm nạp). |
| Gói R `bvhar`, dataset `oxfordman` | `rv5` và `rk_parzen` dạng wide, có AORD trong danh sách rv | **Chỉ 2012-01-09 → 2015-06-27**, đã nội suy NA | Miễn phí (CRAN) | Trang không nêu license dữ liệu. License gói cần kiểm tra trên CRAN. | `https://search.r-project.org/CRAN/refmans/bvhar/html/oxfordman.html` | Đã xác minh. **Quá ngắn và đã nội suy, không dùng làm target.** |
| Gói R `highfrequency`, `realized_library` | Chỉ .SPX | 2000–06/2019 | Miễn phí | Không nêu | `https://www.rdocumentation.org/packages/highfrequency/versions/0.6.1/topics/realized_library` | Đã xác minh. Không có AORD. |
| Kho dữ liệu ZBW Journal Data Archive (dữ liệu replication của một bài về recurrent conditional heteroskedasticity) | Được cho là bản sao spreadsheet OMI | ? | ? | Snippet nói CC BY 4.0 | `https://journaldata.zbw.eu/dataset/feebbad2-4409-464c-96b6-c3c6ee27e62b/resource/84dd781f-2d97-4f96-8ede-84e7b4b0eda8` | **Chưa xác minh**: trang bị chặn bot (Anubis). Không biết có AORD và có bản đầy đủ hay không. |
| GitHub `MikeZChi/GSPHAR` (code của arXiv 2410.22706, có AORD) | Một file `GSPHAR_github.zip` | ? | Miễn phí | **Không có LICENSE** | `https://github.com/MikeZChi/GSPHAR` | Đã mở repo nhưng **chưa xác minh** zip có dữ liệu không. Không có license nên không nên dựa vào. |
| Kaggle | Không tìm thấy bản OMI nào trong kết quả tìm kiếm | – | – | – | – | Chưa xác minh (không tìm thấy) |

### 1.4 Paper dùng OMI cho Úc

- **Chi, Gao & Wang (2024/2025)**, "Graph Signal Processing for Global Stock Market Realized Volatility Forecasting", arXiv 2410.22706. Gồm 24 chỉ số **có AORD**, tháng 5/2002 – tháng 6/2022, nguồn là OMI RL. Đã xác minh qua bản HTML. Đây là bài đa thị trường, không riêng Úc.
- **Không tìm thấy paper nào chỉ nghiên cứu Úc bằng dữ liệu OMI AORD.** Paper RV riêng cho Úc mà tôi tìm được dùng **LSEG Tick History**:
  - **Robertson-Wall (MODSIM 2025)**, "Evaluating whether the A-VIX improves volatility forecasts in the Australian equity market" (Curtin). Trích nguyên văn: *"5-minute prices of the ASX S&P 200 are obtained from LSEG Tick History"*; open/close và A-VIX lấy từ LSEG Workspace. In-sample từ 10/9/2010, out-of-sample 17/8/2018 → 28/3/2025. Đã xác minh từ PDF `https://mssanz.org.au/modsim2025/files/D06.robertsonwall.pdf`.

---

## 2. Các nguồn RV khác

| Nguồn | Nội dung | Giai đoạn | Phí / quyền | License | Link | Trạng thái |
|---|---|---|---|---|---|---|
| **VOLARE** (Univ. Messina; Cipollini, Gallo, Otranto et al.) | RV, range, BV, semivariance, RQ, realized kernel, covariance. Kèm HAR/MEM chạy online. | Cổ phiếu từ 2015-01-02; FX và futures từ 09/2009 | Bài viết gọi là "openly accessible" | Chưa nêu license dữ liệu. Dữ liệu thô lấy từ Kibot. | `https://volare.unime.it`, arXiv `https://arxiv.org/abs/2602.19732` | Một phần. Trang là JS nên không đọc được danh mục. Bài viết **không nhắc tới chỉ số hay tài sản Úc**: phạm vi là cổ phiếu Mỹ, FX và futures. Có thể có futures AUD/USD, chưa xác minh. |
| **Risk Lab** (Dacheng Xiu, Chicago Booth) | RV hằng năm hóa theo ngày (QMLE MA(q)) và RV 5 hoặc 15 phút cho cổ phiếu và ETF Mỹ, futures | Cập nhật tới 10/2026 | Miễn phí, có nút tải | *"for research purposes only and should not be used for investment or other commercial purposes"* | `https://dachxiu.chicagobooth.edu/` | Đã xác minh. **Không có chỉ số cổ phiếu Úc**: về Úc chỉ có futures AUD. Dùng được cho SPY, tức feature từ Mỹ. |
| **Andrew Patton (Duke)**, trang code | Dữ liệu replication: Bollerslev–Patton–Quaedvlieg (HARQ) "all data and Matlab code", Patton (2011) | Theo từng bài | Miễn phí | Không nêu | `https://public.econ.duke.edu/~ap172/code.html` | Đã xác minh danh mục. Dữ liệu chủ yếu là Mỹ (S&P 500, cổ phiếu Mỹ). Không thấy Úc. |
| Bollerslev (Duke) | Không tìm thấy trang dữ liệu RV công khai riêng | – | – | – | – | Chưa xác minh (không tìm thấy) |
| **WRDS / TAQ** | TAQ chỉ là thị trường Mỹ, **không có ASX** | – | Trường phải thuê bao. Tài khoản cá nhân thường dành cho giảng viên, PhD, Master full-time (theo libguide của các trường khác). | Hợp đồng WRDS, chỉ phi thương mại | Bản đồ subscriber: `https://wrds-www.wharton.upenn.edu/users/subscriber-map/` | **Chưa xác minh UTS có WRDS hay không** (không tìm thấy trang UTS; R2/R4 cũng không thấy). Kể cả UTS có, TAQ không giúp gì cho ASX. |
| **SIRCA → LSEG (Refinitiv/TRTH) Tick History** | Tick và intraday toàn cầu, gồm chỉ số ASX (.AXJO) và ETF STW/IOZ. Truy cập qua web GUI hoặc REST API. | Từ khoảng 1996 (theo mô tả sản phẩm LSEG, chưa xác minh với ASX) | Có phí nhưng do trường trả qua SIRCA. **Phải xin quyền.** | Hợp đồng SIRCA/LSEG, chỉ dùng cho học thuật, **không phân phối lại** | Thông báo SIRCA (2011): `https://www.sirca.org.au/?p=533`. Danh sách thành viên: `https://www.sirca.org.au/about-sirca/members/`. LSEG: `https://www.lseg.com/en/data-analytics/market-data/data-feeds/tick-history` | Một phần. **Đã xác minh UTS nằm trong 14 trường thuê bao.** Đã xác minh SIRCA từng cấp TRTH cho thành viên học thuật ở AU/NZ (thông báo 2011). **Chưa xác minh** UTS hiện có gói TRTH không và sinh viên Honours có được tài khoản không. |
| **SIRCA: ASX ITCH raw data, ASX Broker Trades** | ITCH thô dạng CSV (trong bộ Price); course-of-sales T+3 từ 1/2017. Truy cập qua SIRCA Gateway. | ITCH: chưa rõ; Broker Trades từ 1/2017 | Qua thuê bao của trường; đăng ký Gateway qua trang contact | Hợp đồng SIRCA | `https://www.sirca.org.au/` (tin tức tới 2019), đăng ký: `https://www.sirca.org.au/about-sirca/contact/` | Một phần. Trang tin cũ (≤2019), nên sản phẩm hiện tại chưa xác minh. |

**Quy trình xin quyền SIRCA dự kiến** (gộp thông tin đã xác minh với những gì R4 đã ghi):
1. Gửi câu hỏi qua *Ask a Librarian* của UTS Library (`https://www.lib.uts.edu.au/`), nhờ chuyển cho liaison librarian Business/Finance. Hỏi: UTS có gói **LSEG Tick History** qua SIRCA không, có **SIRCA Gateway** (ASX ITCH/Price) không, và sinh viên Honours có được cấp tài khoản không.
2. Nhờ supervisor Honours, hoặc giảng viên Finance hay QFRC, bảo lãnh. Thông báo SIRCA cho thấy quyền gắn với "academic members"; điều kiện cụ thể cho sinh viên **chưa xác minh**.
3. Nếu được cấp: chỉ cần **bar 5 phút** của `.AXJO` (hoặc STW.AX) từ 2009 trở đi. Đây là một request intraday-summary, nhẹ hơn nhiều so với tick. Tự tính `rv5`, `bv`, `rk` bằng code của mình. Không commit dữ liệu.

---

## 3. Intraday Việt Nam

| Nguồn | Nội dung | Giai đoạn | Phí / quyền | License | Link | Trạng thái |
|---|---|---|---|---|---|---|
| **vnstock v6** (`Quote.intraday`, `ohlcv` interval `1m/5m`) | Khớp lệnh (tick) và nến phút cho cổ phiếu và chỉ số | Theo snippet trên trang docs: nến phút **tối đa khoảng 3 năm**; `intraday()` chỉ lấy **phiên gần nhất** | Theo R4: v6 **cần key gắn với tài khoản CTCK** (DNSE/SSI/TCBS/FHSC), không còn chế độ guest | Giấy phép vnstock từ 30/11/2026; dữ liệu thuộc CTCK | `https://vnstocks.com/docs/vnstock-data/du-lieu-giao-dich` | **Chưa xác minh**: trang render bằng JS nên không đọc được. Con số 3 năm chỉ thấy trong snippet. Chưa xác minh có phút cho **VN30** (ví dụ trong docs chỉ có VNINDEX). |
| API của CTCK (DNSE, SSI FastConnect, TCBS...) | Nến phút và tick qua tài khoản | Thường ngắn (vài tháng đến vài năm) | Miễn phí nếu có tài khoản. SSI phải đăng ký tại quầy và cần IP cố định (R4). | ToS từng CTCK, thường cấm phân phối lại | Xem `review/R4_vn_data_access.md` | Chưa xác minh độ dài lịch sử phút |
| **FiinGroup / FiinPro / FiinQuant** | Intraday 1 phút cho VN-Index (đã có paper dùng); FiinQuant có các khung 1', 5', 15', 1h | Bài dưới đây dùng 02/2022–02/2025 | **Trả phí** | Thương mại | `https://docs.fiinquant.vn/tai-lieu-ki-thuat/danh-sach-du-lieu-hien-co` | Một phần (danh mục FiinQuant chỉ thấy qua snippet) |
| LSEG Tick History qua SIRCA | Có thể có HOSE (.VNI, VN30) | ? | Như mục 2 | Như mục 2 | – | **Chưa xác minh** có HOSE không |

**Paper về RV hoặc intraday ở VN:**
- **Tran Manh Ha & Tran Ngoc Mai (2025)**, "High-frequency dynamics of the Vietnam stock market", *VNU Journal of Economics and Business* 5(2), 51–59, DOI 10.57110/jebvn.v3i1.395 (lấy từ link trong PDF; "v3i1" không khớp với Vol. 5 No. 2, cần kiểm tra lại). Dùng 160.677 quan sát **1 phút** của VN-Index, 02/2022–02/2025, khoảng 235 quan sát mỗi ngày. Chú thích 2 ghi nguyên văn: *"The dataset is provided by FiinGroup."* Bài nhắc tới RV như một khái niệm và phân tích mẫu hình volatility trong ngày (dạng chữ U biến thể), nhưng **không dựng chuỗi RV ngày để dự báo**. Đã xác minh từ PDF `https://jeb.ueb.edu.vn/index.php/jeb/article/download/395/295/2162`.
- **Không tìm thấy paper nào dùng HAR hoặc RV 5 phút cho VN30 hay VN-Index.** Một bài GARCH-MIDAS bằng tiếng Việt (NEU, 2021) dùng biến vĩ mô tần suất thấp, không phải RV intraday.
- **Kết luận:** dữ liệu phút VN **không có miễn phí với lịch sử đủ dài** (≥ 10 năm) để làm target RV cho VN-A. Nguồn học thuật duy nhất đã thấy là FiinGroup (trả phí).

---

## 4. Chỉ số volatility

| Nguồn | Nội dung | Giai đoạn | Phí / quyền | License | Link | Trạng thái |
|---|---|---|---|---|---|---|
| **S&P/ASX 200 VIX (A-VIX)**, mã ASX **XVI** | Implied vol 30 ngày từ quyền chọn XJO | Yahoo `firstTradeDate` = **02/01/2008** (AEST). Phần đầu có thể là backfill; ngày ra mắt chính thức chưa xác minh. | Miễn phí qua Yahoo | Yahoo ToS (dùng cá nhân, không phân phối lại). Dữ liệu chỉ số thuộc S&P DJI. | Yahoo: **`^AXVI`** (`https://au.finance.yahoo.com/quote/%5EAXVI/history`). Mã vendor: Refinitiv `.AXVI`, Bloomberg `AS51VIX Index`, IRESS `XVI` (`https://www.asx.com.au/investors/learn-about-our-investment-solutions/indices/types/s-p-asx-200-vix-index`) | **Đã xác minh**: Yahoo meta trả `longName = "S&P/ASX 200 VIX INDEX [XVI]"`, sàn ASX, AUD, giá 12,746 (18/11/2026). `VI.AX` trên Yahoo không có dữ liệu (theo snippet). |
| investing.com, "S&P/ASX 200 VIX (AXVI)" | Bảng lịch sử | ? | Miễn phí, cần đăng nhập để tải | ToS cấm phân phối lại | `https://www.investing.com/indices/s-p-asx-200-vix-historical-data` | Chưa xác minh |
| VN: chỉ số volatility | **Không tìm thấy** chỉ số kiểu VIX cho HOSE hay VN30 | – | – | – | – | Chưa xác minh (không tìm thấy). Suy luận: VN chưa có quyền chọn chỉ số niêm yết (phái sinh hiện có là VN30F và futures trái phiếu; chứng quyền có bảo đảm là trên cổ phiếu riêng lẻ), nên không có cơ sở để tính implied vol của chỉ số. |

---

## 5. Lãi suất phi rủi ro ngày

| Nguồn | Nội dung | Giai đoạn | Phí / quyền | License | Link | Trạng thái |
|---|---|---|---|---|---|---|
| **RBA F1 (ngày)** | Cash Rate Target, Interbank Overnight Cash Rate, **Cash Rate Total Return Index** (04/01/2011 = 100), EOD BABs/NCDs 1/3/6 tháng (nguồn ASX), OIS 1/3/6 tháng (nguồn FENICS), Treasury Note 1/3/6 tháng | **04/01/2011 → nay** (dòng mới nhất 17/11/2026) | Miễn phí, không cần key | Cash rate: theo §4 điều khoản RBA. "Financial Data" khác: **không** thuộc CC BY 4.0, điều chỉnh bởi §5. Cột BAB (ASX) và OIS (FENICS) là dữ liệu bên thứ ba, có điều khoản riêng. | CSV: `https://www.rba.gov.au/statistics/tables/csv/f1-data.csv`, XLSX: `.../xls/f01d.xlsx`. Điều khoản: `https://www.rba.gov.au/copyright/` | **Đã xác minh** (đọc header CSV và trang copyright) |
| RBA F1 lịch sử (ngày) | Như trên | **1976 → 31/12/2010** | Miễn phí | Như trên | `https://www.rba.gov.au/statistics/tables/xls-hist/f01dhist.xls` (HTTP 200, khoảng 1,4 MB) | Đã xác minh link tồn tại; chưa mở nội dung |
| RBA F1.1 (tháng) | Như trên, theo tháng | Dài | Miễn phí | Như trên | `https://www.rba.gov.au/statistics/tables/csv/f1.1-data.csv` | Đã xác minh link trên trang danh mục |
| BBSW gốc (ASX) | BBSW chính thức | – | Có phí hoặc cần license từ ASX | ASX | – | Không cần: dùng cột BAB 1M/3M trong F1 |
| **NHNN, báo cáo tuần "Diễn biến thị trường ngoại tệ và liên ngân hàng"** | Lãi suất bình quân liên ngân hàng VND/USD: qua đêm, 1T, 2T, 1Th, 3Th, 6Th, 9Th. Số liệu **theo ngày giao dịch trong tuần**, công bố mỗi tuần một lần dạng PDF. | Các bản thấy được từ 2025–2026; lịch sử xa hơn chưa xác minh | Miễn phí | Thông tin công khai của NHNN | Ví dụ: `https://www.sbv.gov.vn/documents/20117/10565276/20-24.7.2026.pdf.pdf/253a8b23-ca62-1d01-460c-d659012fa371`. Lịch phổ biến thông tin 2026: `https://www.sbv.gov.vn/documents/20117/4181165/Lich_pho_bien_thong_tin_thong_ke_2026_gui_VP-4DA2_c664e5d7%20(7).pdf.pdf/1f6b7cf3-8723-928d-4fba-a4410ebb505f` | Một phần: xác minh qua snippet và URL. Không có file CSV lịch sử, phải gom PDF. |
| HNX, đấu thầu TPCP / tín phiếu kho bạc | Lãi suất trúng thầu theo kỳ hạn | Theo phiên đấu thầu (không theo ngày) | Miễn phí | Công khai | `https://hnx.vn` | Chưa xác minh trang cụ thể |
| CEIC, "Vietnam Government Bond Yield Spot" 1Y (nguồn HNX) | Ngày | 03/2013–12/2018 (theo snippet) | Trả phí | Thương mại | `https://ceicdata.com/en/vietnam/goverment-bond-yield-spot` | Chưa xác minh |
| VBMA, báo cáo tháng; ADB AsianBondsOnline | Đường cong lợi suất và tóm tắt thị trường | Tháng | Miễn phí | Công khai | `https://vbma.org.vn`, `https://asianbondsonline.adb.org/vietnam/` | Chưa xác minh chi tiết |
| TradingView `TVC:VN01Y`, investing.com | Lợi suất TPCP 1 năm, ngày | ? | Miễn phí để xem | ToS cấm scrape hoặc phân phối lại | `https://www.tradingview.com/symbols/TVC-VN01Y/` | Chưa xác minh |

**Gợi ý thực dụng.**
- Úc: dùng **Cash Rate Total Return Index** trong F1 (từ 2011) làm tài sản phi rủi ro; nối với cash rate hoặc BAB 1M trong `f01dhist.xls` cho giai đoạn trước 2011.
- VN: rf có ảnh hưởng rất nhỏ tới kết quả volatility. Đủ dùng lãi suất qua đêm hoặc 1 tháng liên ngân hàng **theo tuần** (forward-fill), hoặc lợi suất TPCP 1 năm theo tháng. Ghi lại đây là giả định.

---

## 6. Khuyến nghị

### 6.1 Sửa §2.5 của PROPOSALS (Dữ liệu)

Đề xuất thêm một gạch **[R5] Proxy volatility và dữ liệu phụ**:

1. **Target chính vẫn là proxy từ OHLC** (Garman–Klass/Yang–Zhang + phần qua đêm, từ STW). Lý do: đây là nguồn duy nhất **miễn phí, liên tục tới 2026, và giống nhau cho cả AU và VN**. Như vậy so sánh AU-A với VN-A là công bằng.
2. **Thêm kiểm định độ chính xác của proxy (Úc)** bằng **OMI RL .AORD, giai đoạn 2009–2021 hoặc 2022**, qua bản sao VBLab (tới 02/2021) hoặc bản đầy đủ nếu tìm được nguồn hợp lệ:
   - (a) Tính tương quan và hồi quy Mincer–Zarnowitz giữa log(GK + overnight) của STW và log(rv5 hoặc rk_parzen + overnight²) của AORD.
   - (b) **Chạy lại bảng xếp hạng mô hình** (QLIKE, MCS) với target là RV. Nếu xếp hạng không đổi, kết luận chống được phê bình "proxy nhiễu" (Patton 2011: QLIKE cho xếp hạng nhất quán với proxy không chệch, nhưng proxy nhiễu hơn làm giảm power).
   - Ghi rõ các khác biệt: AORD ≠ ASX200 ≠ STW; RV của OMI là open-to-close; giai đoạn sau 2021/2022 không có RV.
3. **Nếu UTS cấp được LSEG Tick History qua SIRCA:** lấy bar 5 phút `.AXJO`/STW từ 2009 trở đi để có RV liên tục **tới 2026**, phủ cả pseudo-holdout. Đây là cách duy nhất để có RV thật cho giai đoạn đánh giá chính. Gửi câu hỏi cho thư viện ngay tuần 1; không đặt MVP phụ thuộc vào kết quả.
4. **Covariate mới cho Úc:** `^AXVI` (Yahoo, từ 2008) để làm feature HAR-X hoặc trong phần robustness. Robertson-Wall (2025) là tài liệu so sánh trực tiếp. Lưu ý timing: dùng giá đóng cửa A-VIX ngày t để dự báo cho t+1.
5. **VN:** ghi rõ **không có RV miễn phí**, cũng **không có chỉ số implied vol**. VN-A giữ proxy OHLC. Nhắc FiinGroup (Tran & Tran 2025) như nguồn trả phí, đưa vào mục giới hạn.
6. **rf:** Úc dùng RBA F1 (CR total return index, BAB 1M); VN dùng lãi suất liên ngân hàng tuần của NHNN, forward-fill. Ghi các giả định này vào log.

### 6.2 Có nên đổi target của AU-A sang RV thật không?

**Khuyến nghị: không đổi target chính. Dùng RV làm phép kiểm tra robustness hoặc validation.** Lý do:
- **OMI đã ngừng.** Với AORD, RV chỉ có tới 02/2021 (VBLab) hoặc ~6/2022, nên **không phủ pseudo-holdout 2024–2026**. Nếu đổi target, phải bỏ hoặc cắt giai đoạn đánh giá chính.
- **Index không khớp.** RV của AORD không phải volatility của tài sản giao dịch (STW, open-to-open). Mục tiêu "lợi suất giao dịch được" trong PROPOSALS sẽ bị phá vỡ.
- **AU và VN sẽ lệch nhau.** VN không có RV. Nếu chỉ đổi target ở AU, thiết kế "cùng phương pháp, cùng code" của AU-A/VN-A mất tính so sánh.
- **Nguồn bản sao chưa rõ license.** Điều khoản gốc của OMI cho dùng tự do nếu trích dẫn, nhưng bản sao VBLab và ZBW chưa rõ quyền phân phối lại. Không commit dữ liệu là đủ an toàn.
- **Ngoại lệ:** nếu SIRCA/LSEG Tick History được cấp **trước tuần 3**, nên chuyển **target phụ của AU-A** sang RV5 + overnight² tính từ bar 5 phút STW/.AXJO, giai đoạn 2009–2026, và báo cáo song song với target OHLC. Khi đó AU-A có target "chuẩn vàng" cho cả pseudo-holdout, còn VN-A vẫn dùng OHLC. Chênh lệch giữa hai target trên dữ liệu Úc trở thành một kết quả nghiên cứu: ước lượng được sai số do proxy gây ra cho VN.
