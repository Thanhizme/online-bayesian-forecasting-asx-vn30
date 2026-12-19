# Corsi (2009) — HAR; kèm Corsi & Renò (bản WP 2012) — LHAR-CJ

## 1. Corsi (2009) — **chưa đọc toàn văn, cần tải tay**
- **Trích dẫn:** Corsi, F. (2009). A simple approximate long-memory model of realized volatility. *Journal of Financial Econometrics* 7(2), 174–196. SSRN 1365738. Các bản trước lưu hành dưới tên "A Simple Long Memory Model of Realized Volatility" (khoảng 2004).
- **Tình trạng:** không tìm được bản working paper hợp pháp có thể tải. Bản PDF duy nhất tìm thấy là bản của nhà xuất bản đặt trên trang tài liệu môn học của WU Vienna (statmath.wu.ac.at) — **không rõ quyền phân phối, nên không tải**. Hai file "Corsi" trên archive-ouverte UNIGE hóa ra là bài khác (La Vecchia–Corsi–Fusari 2011, "Realizing smiles"), đã xóa.
- **Cần tải tay:** qua UTS Library (OUP) hoặc SSRN 1365738 (cần đăng nhập).
- Nội dung đã biết qua các bài đọc toàn văn khác (không phải từ chính Corsi 2009): HAR là AR có ràng buộc trên trung bình RV 1, 5, 22 ngày (cascade), ước lượng OLS, xấp xỉ long memory mà không phải long memory thực sự (Bekierman–Manner 2018 §1; Buccheri–Corsi 2021 eq. (8), dạng không chồng lấn $RV_{t-1|t-4}$, $RV_{t-5|t-21}$).

## 2. Corsi & Renò — LHAR-CJ (đọc thêm, không có trong danh sách giao)
- **Trích dẫn (bản đọc):** Corsi, F. & Renò, R. (10/1/2012). *Discrete-time volatility forecasting with persistent leverage effect and the link with continuous-time volatility modeling.* Working paper. Theo hiểu biết của tôi, bài đăng ở *Journal of Business & Economic Statistics* 30(3), 2012 — **chưa đối chiếu thư mục**.
- **File:** `papers/round5/corsi_usi_pub6476.pdf` (kho Università della Svizzera italiana).
- **Mức đọc:** lướt §1–3 (mô hình, kết quả in-sample, phần đầu out-of-sample); không đọc phần mô hình thời gian liên tục.
- **Mô hình:** HAR trên log của two-scale RV, cộng **lợi suất âm theo 3 tần suất** $r^-_t, r^{-(5)}_t, r^{-(22)}_t$ (leverage "dị thể") và jump theo 3 tần suất (threshold bipower variation).
- **Kết quả (S&P 500 futures, 28/4/1982–5/2/2009, 6.669 ngày):** lợi suất âm có ý nghĩa ở **cả ngày, tuần và tháng** (leverage bền như chính volatility); lợi suất dương có tác động không đáng kể; jump tác động dương nhưng tắt nhanh; jump gần như không dự báo được (adj. $R^2$ 1,52%). Thêm leverage dị thể là phần cải thiện in-sample lớn nhất; tác giả nói xác nhận out-of-sample ở §3.6 (tôi chưa đọc bảng số).
- **Hệ quả cho AU-A/VN-A:** PROPOSALS đặt $f(z_t)$ là spline trên **một** lợi suất trễ (S&P đêm trước hoặc ASX ngày t). Bằng chứng LHAR gợi ý: (i) leverage nên **bất đối xứng** (chỉ phần âm, hoặc spline bất đối xứng), (ii) có ích khi thêm $r^{-(5)}, r^{-(22)}$ dạng tuyến tính, đặt cạnh spline một chiều. Baseline nên thêm: **LHAR** (log-HAR + 3 lợi suất âm), OLS, cài rất rẻ. Nếu spline của AU-A không thắng LHAR tuyến tính thì phần "semiparametric" của Wand không có giá trị dự báo; đây là một phép thử trung thực cần báo cáo.
