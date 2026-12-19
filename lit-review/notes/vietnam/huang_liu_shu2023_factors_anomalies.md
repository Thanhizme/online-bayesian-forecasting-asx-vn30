# Huang, Liu & Shu (2023) — Factors and anomalies in the Vietnamese stock market

- **Trích dẫn**: Huang, X., Liu, C., & Shu, T. (2023). Factors and anomalies in the Vietnamese stock market. *Pacific-Basin Finance Journal*, 82, 102176. https://doi.org/10.1016/j.pacfin.2023.102176
- **Link** (bản PDF do PBC Tsinghua lưu): https://www.pbcsf.tsinghua.edu.cn/__local/7/F5/A9/E0366D36DF73499C8CBFB66C505_4D50779F_1C1EEF.pdf — file `papers/vietnam/huang_liu_shu_2023_factors_anomalies_vn.pdf`
- **Mức đọc**: kỹ (intro, bối cảnh thể chế, data, kết quả chính, kết luận); lướt bảng phụ lục. Peer review: có — **paper nền tảng nhất về cross-section VN**.

## Câu hỏi
Mô hình nhân tố nào giải thích tốt nhất lợi suất cổ phiếu VN; anomaly nào tồn tại?

## Dữ liệu & giai đoạn
Tất cả cổ phiếu thường HOSE + HNX (loại UPCoM), 7/2007–6/2022, Datastream (return index) + Worldscope; **lợi suất tuần** (thứ Tư–thứ Tư) để tăng power; risk-free = VNIBOR 1 tuần; sở hữu tổ chức/nhà nước từ Vietstock. Số công ty 177 (2007) → 733 (2021).

## Phương pháp
Fama–MacBeth, sort quintile (unconditional & size-neutral), 21 anomaly thuộc 11 nhóm, GRS test; xây VN-3 (MKT, SMB, EP) và VN-4 (+ turnover 12 tháng).

## Kết quả chính (số liệu)
- Phần bù thị trường 9,01%/năm nhưng **không có ý nghĩa thống kê** (volatility cao); SMB 8,64%/năm; value (EP) 5,78%/năm. EP thắng BM và CP.
- 9/21 anomaly có CAPM alpha có ý nghĩa: size, IVOL, illiquidity, turnover, 52-week high, value, profitability. **Momentum (12-2) và investment KHÔNG có ý nghĩa ở VN.**
- VN-4 (thêm factor turnover) giải thích gần hết anomaly; chỉ còn **reversal 1 tuần** (t = −3,06 trong FM) và abnormal turnover 1 tháng sống sót. Reversal chủ yếu từ chân long: quintile thua tuần trước có alpha +0,23%/tuần.
- Turnover tương quan **âm** với vốn hóa (−0,09) → turnover phản ánh đầu cơ cá nhân, gây định giá quá cao và lợi suất thấp sau đó (không phải phần bù thanh khoản: spread cao → return cao, nhưng turnover vẫn có ý nghĩa khi kiểm soát spread).
- Bối cảnh: thị trường do NĐT cá nhân chi phối, **cấm bán khống**, biên độ (HOSE 7%, HNX 10% từ 2013; trước 5%/7%).
- Tổng quan tranh luận momentum ở VN: Vo & Truong (2018) thấy 6/9 tháng có lời (2007–2015); Nguyen (2012) chỉ thấy momentum 1 tuần; Fang et al. (2017) và Hoang & Phan (2019) không thấy.

## Hạn chế
Long-short (không khả thi), không phí giao dịch; tần suất tuần; Datastream cho VN có thể có lỗi giá/điều chỉnh; factor turnover tìm bằng "trial and error" (tác giả tự nói) → rủi ro data mining.

## Liên quan dự án
- **Short-term reversal (1 tuần) và turnover/attention** là tín hiệu cross-section robust nhất ở VN; momentum trung hạn yếu → chiến lược long-only nên dựa trên "mua cổ phiếu thua ngắn hạn, turnover thấp" hơn là momentum 12-2. Nhưng reversal 1 tuần + phí 55 bps khứ hồi + T+2 có thể bị ăn mòn → câu hỏi nghiên cứu: reversal có sống sót sau phí, T+2, và price-limit censoring không? Có phụ thuộc regime không?
- Phần bù thị trường không có ý nghĩa vì vol cao → **market timing theo regime** (long VN30/cash) là hướng tự nhiên.
