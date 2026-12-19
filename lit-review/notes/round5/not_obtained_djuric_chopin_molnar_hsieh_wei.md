# Các paper chưa đọc được toàn văn ở vòng 5 (cần tải tay)

Không bịa nội dung. Phần dưới chỉ ghi những gì xác minh được và lý do chưa có toàn văn.

## Djurić, Kotecha, Esteve & Perret (2002)
- **Trích dẫn:** Djurić, P. M., Kotecha, J. H., Esteve, F. & Perret, E. (2002). Sequential parameter estimation of time-varying non-Gaussian autoregressive processes. *EURASIP Journal on Applied Signal Processing* 2002(8), 865–875. DOI 10.1155/S1110865702205089.
- **Mức đọc:** chỉ **abstract** (trang bài trên Springer Nature Link). Bài là **open access**, nhưng PDF bị chặn bởi bước chuyển hướng cookie/đăng nhập của Springer khi tải tự động.
- **Abstract xác nhận:** particle filter (sequential importance sampling) cho tham số AR thay đổi theo thời gian khi **không biết dạng hàm của sự thay đổi**; dùng **forgetting factor** để "recent measurements affect current estimates more than older measurements"; thí nghiệm với tham số đổi **đột ngột** tại thời điểm không biết, nhiễu là **mixture Gauss hoặc Laplace**.
- **Cần tải tay:** mở DOI trong trình duyệt (open access). Ưu tiên cao vì đây là tiền lệ "SMC + forgetting cho hồi quy/AR non-Gaussian", gần tầng (c) của AU-A (Student-t). Cần xác định họ áp forgetting lên **trọng số/likelihood quá khứ** (gần power posterior) hay lên **phân phối dự báo tham số** (gần Özkan).

## Chopin (2002) — IBIS
- **Trích dẫn:** Chopin, N. (2002). A sequential particle filter method for static models. *Biometrika* 89(3), 539–551. DOI 10.1093/biomet/89.3.539.
- **Tình trạng:** không có bản mở hợp pháp truy cập được. Bản CREST WP 2000-45 (crest.science) chỉ trả trang giữ chỗ (kể cả qua Wayback). Bản PDF trên một trang GitHub ghi chú môn học **không dùng** vì không rõ quyền.
- **Cần tải tay:** UTS Library (OUP Biometrika). Nội dung IBIS đã được tóm tắt gián tiếp trong các note `notes/online_bayes/chopin_jacob_papaspiliopoulos_2013_smc2.md` và `notes/wand/menictas-oates-wand-2025-online-smc.md`.

## Molnár (2012)
- **Trích dẫn:** Molnár, P. (2012). Properties of range-based volatility estimators. *International Review of Financial Analysis* 23, 20–29. DOI 10.1016/j.irfa.2011.06.012.
- **Tình trạng:** bản accepted có trên NHH Brage (openaccess.nhh.no/nhh-xmlui/handle/11250/276851) nhưng máy không phân giải được tên miền; các bản trên core.ac.uk (30793839; luận án 249942415) trả HTML; link Econophysics 2010 (Sinica) trả 404.
- **Cần tải tay** từ NHH Brage. Những gì R3 đã ghi (GK tốt nhất trong nhóm được xét; estimator range vẫn nhiễu; căn bậc hai làm SD chệch) **vẫn chỉ ở mức abstract**.

## Hsieh & Yang (2009)
- **Trích dẫn:** Hsieh, P.-H. & Yang, J. J. (2009). A censored stochastic volatility approach to the estimation of price limit moves. *Journal of Empirical Finance* 16(2), 337–351.
- **Tình trạng:** không tìm thấy bản mở (chỉ có bản ghi thư mục trên IDEAS/EconBiz/Oregon State). **Cần tải tay** qua UTS Library (ScienceDirect).

## Wei (2002)
- **Trích dẫn:** Wei, S. X. (2002). A censored-GARCH model of asset returns with price limits. *Journal of Empirical Finance* 9(2), 197–223.
- **Bản WP:** CORE Discussion Paper **9815** (Université catholique de Louvain, 1998), liệt kê trên `sites.uclouvain.be/core/publications/coredp/coredp1998.html`, file nằm trên `alfresco.uclouvain.be`, nhưng máy không phân giải được tên miền này. **Cần tải tay** (bản DP là open access hợp pháp). Theo IDEAS: ứng dụng là futures tín phiếu kho bạc Mỹ trong giai đoạn biến động cao và nhiều phiên chạm biên, suy luận Bayes.
- Gợi ý thêm: luận án "Three Essays on Financial Modelling with Price Limits" (UWaterloo, có trên kho UWSpace) có thể có phần tổng quan về Hsieh–Yang và Wei; chưa đọc.
