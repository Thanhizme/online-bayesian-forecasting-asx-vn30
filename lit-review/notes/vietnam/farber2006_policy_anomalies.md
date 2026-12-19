# Farber, Nguyen & Vuong (2006) — Policy impacts on Vietnam stock markets: a case of anomalies and disequilibria 2000–2006

- **Trích dẫn**: Farber, A., Nguyen, V. N., & Vuong, Q.-H. (2006). *Policy impacts on Vietnam stock markets: a case of anomalies and disequilibria 2000–2006*. Working Paper CEB (Université Libre de Bruxelles), RePEc; SSRN 1442382.
- **Link**: https://dipot.ulb.ac.be/dspace/bitstream/2013/14581/1/rou-0199.pdf — file `papers/vietnam/farber_nguyen_vuong_2006_policy_anomalies_vn.pdf`
- **Mức đọc**: abstract, kết luận, phần limit-hits và herding (lướt phần GARCH chi tiết).

## Câu hỏi
Các thay đổi chính sách (biên độ, phiên, quy chế) ảnh hưởng thế nào tới phân phối lợi suất và rủi ro ở HSTC thời kỳ đầu?

## Dữ liệu
HSTC (HOSE) 7/2000–2006, chỉ số và cổ phiếu riêng lẻ (REE, SAM…).

## Phương pháp
Thống kê mô tả về cụm chạm biên (limit-hit clusters, chuỗi chạm biên liên tiếp), kiểm định herding kiểu Christie–Huang, ARMA-GARCH với dummy chính sách trong phương trình phương sai.

## Kết quả chính
1. Lợi suất có **cụm dày ở biên trần/sàn**, chuỗi chạm biên liên tiếp; với các nhóm nhỏ (<80 phiên), số lần "cùng chạm biên" 6–30 lần (7,7%–38,5% số phiên).
2. Herding mạnh về phía lợi suất thị trường cực dương.
3. ARMA-GARCH bắt được tự tương quan và đuôi dày ở giai đoạn ổn định; **dummy chính sách tác động lên phương sai có điều kiện** → thay đổi luật = thay đổi regime volatility.
4. Kết luận: price limit "ngày càng không phù hợp", cản thị trường về cân bằng; khuyến nghị nới.

## Hạn chế
Working paper, mẫu cực nhỏ, giai đoạn thị trường sơ khai; phương pháp herding đơn giản.

## Liên quan dự án
- Ủng hộ ý: **thay đổi quy chế (biên độ 5→7%, T+3→T+2, KRX) là break cấu trúc biết trước** → dùng làm "known change points" để đánh giá detector online (detector tốt phải phát hiện thay đổi volatility quanh các mốc này hoặc model phải cho phép tham số nhảy).
- Phân phối lợi suất VN có khối xác suất tại biên → likelihood Gaussian/Student-t thuần là sai đặc tả.
