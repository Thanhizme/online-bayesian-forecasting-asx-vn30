# Việt Nam, phương pháp 1 (VN-A): lặp lại AU-A trên VN30

**Trạng thái:** đã đăng ký trước (tag `pre-dev-vn-a`). Dev xong, có thay đổi so với đăng ký, chính là lọc giá cao/thấp sau khi phát hiện lỗi dữ liệu (danh sách đầy đủ và các đính chính về quy trình: [trials.md](trials.md)). Holdout ≥ 2024 vẫn khóa, nhưng không hoàn toàn mù: kết quả Úc cùng giai đoạn đã biết. Phân tích và phản biện do trợ lý AI thực hiện dưới sự chỉ đạo của Thanh.

**Kết quả dev, tóm tắt** (sau sửa lỗi, nên không còn hoàn toàn là "đăng ký trước"; bảng lần đầu ở `results/pre_deviation1/`):
- Có ý nghĩa: hiệu chỉnh có lợi (C3, chủ yếu là sửa thang đo proxy); BEST tốt hơn EWMA (C5 +0,057, còn +0,0115 nếu EWMA có đuôi Student-t).
- Không bác bỏ: forgetting sau hiệu chỉnh (C1), tín hiệu Mỹ (C2), GARCH-t (C4), t so với Normal (C6). Không bác bỏ không có nghĩa là bằng nhau.
- Lần đầu, một giá thấp sai (09/07/2019) làm C1 có ý nghĩa và đảo dấu C3; 5/6 kết luận đổi sau khi sửa (C1, C2, C3, C4, C6).
- Giao dịch (R3, 55 bps): không khác mua-giữ rõ ràng. Với ngày bắt đầu chính, không mô hình nào có Sharpe cao hơn; ở 2/5 ngày bắt đầu, BEST cao hơn.

VN-A dùng **cùng phương pháp và cùng code `core/`** với [Úc, phương pháp 1](../../australia/method1_bayes_forgetting/README.md). Thiết kế được chốt **trước khi** chạy mô hình nào trên dữ liệu dev của VN. Vì vậy kết quả dev là một phép thử lặp lại có đăng ký trước cho các phát hiện của AU-A, chứ không phải một cuộc dò tìm thiết kế, **trừ bộ lọc giá cao/thấp (sai lệch 1)**. Bản đăng ký đầy đủ: [trials.md](trials.md).

## Khác AU-A ở đâu (và vì sao)

| | AU-A (STW) | VN-A (VN30) | Lý do |
|---|---|---|---|
| Khớp lệnh | giá mở cửa (OSPA) | giá đóng cửa (ATC) | thực tế giao dịch ETF ở VN |
| Lợi suất | mở cửa → mở cửa, có cổ tức | đóng cửa → đóng cửa, chỉ số | như trên |
| Proxy | Garman–Klass + bình phương qua đêm | Garman–Klass trên "khoảng giá thật" | giá mở cửa của chỉ số VN không tin được |
| Biến | const, g, d, w, m (+US, +A-VIX) | const, d, w, m (+US) | không có phần trong ngày biết trước ATC; VN không có chỉ số biến động |
| Dữ liệu | DatAnalysis (có bản quyền) | ghép CafeF + VCI + DNSE | không có nguồn miễn phí sạch (xem dưới) |
| Phí | 20/40/80 bps | 30/55/110 bps | phí và thuế VN |
| Tiền mặt | lãi suất RBA | 0 | không có chuỗi lãi suất hằng ngày |

## Dữ liệu (đọc kỹ: đây là giới hạn chính)

Không có nguồn miễn phí nào vừa đủ vừa sạch. Bảng dưới chỉ xét đến 2023:
- **CafeF:** thiếu 19 ngày; giá mở cửa bị điền bằng giá đóng cửa hôm trước ở 63%, 23%, 47% và 48% số ngày trong 2018, 2019, 2020 và 2021; có ngày sai hẳn (01/02/2021 ghi 1.549,81 thay vì khoảng 1.030).
- **VCI (Vietcap):** 60 dòng giá cao nhất/thấp nhất mâu thuẫn với giá mở/đóng cửa.
- **DNSE:** VN30 chỉ có từ 05/2020.

[vietnam/data.py](../data.py) ghép 3 nguồn theo quy tắc cố định:
- một ngày là ngày giao dịch nếu có ít nhất 2 nguồn;
- giá đóng cửa theo đồng thuận, nếu các nguồn lệch thì chọn giá có lợi suất gần lợi suất VN-Index cùng ngày nhất.

Đến 2023 có 2.975 ngày: 98,6% đồng thuận, 20 ngày phân xử, 22 ngày chỉ một nguồn. Vẫn còn lỗi nhỏ đã biết, cố ý không sửa thêm (xem trials.md). Kết quả được kiểm tra lại với riêng VCI và chỉ trên những ngày đồng thuận; bản chỉ CafeF không dùng làm bằng chứng (có giá đóng cửa sai). LSEG (nếu UTS cấp) chỉ dùng cho phân tích bổ sung, không thay nguồn chính. Kế hoạch mở holdout, không trước 20/12/2026: mục "Kế hoạch holdout" trong [trials.md](trials.md).

## Chạy

**Không chạy lại `run.py` dev trước khi mở holdout:** nó ghi đè file dự báo đã chốt hash (bản sao ở `data/frozen_vn_a/`).

```
python vietnam/method1_bayes_forgetting/run.py                  # dev, dữ liệu ghép (khoảng 3–5 giờ theo nhật ký, vì SMC)
python vietnam/method1_bayes_forgetting/run.py --source vci --no-smc     # độ vững: chỉ VCI
python vietnam/method1_bayes_forgetting/run.py --source cafef --no-smc   # độ vững: chỉ CafeF
python vietnam/method1_bayes_forgetting/significance.py         # các phép so sánh C1–C6, MCS, giao dịch
```
