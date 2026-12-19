# Nguyen, Sensoy, Vo & von Mettenheim (2021) — Does short-term technical trading exist in the Vietnamese stock market?

- **Trích dẫn**: Nguyen, D. K., Sensoy, A., Vo, D.-T., & von Mettenheim, H.-J. (2021). Does short-term technical trading exist in the Vietnamese stock market? *Borsa İstanbul Review*, 21(1), 23–35. https://doi.org/10.1016/j.bir.2020.05.005 (CC BY-NC-ND)
- **Link**: https://www.econstor.eu/bitstream/10419/340203/1/1789609925.pdf — file `papers/vietnam/bir_2020_technical_trading_vn.pdf`
- **Mức đọc**: abstract, data, phần chi phí, kết quả bảng 4–7 (lướt), kết luận. Peer review: có.

## Câu hỏi
Quy tắc trend-following/momentum rất ngắn hạn (lookback 1–5 ngày) có tạo lợi nhuận điều chỉnh rủi ro sau phí cho cổ phiếu thanh khoản nhất VN?

## Dữ liệu
Giá đóng cửa ngày 27 cổ phiếu thanh khoản nhất thuộc VN30 (lọc ADV ≥ 1 triệu USD) + VN30 Index, 1/7/2013–29/6/2018 (Datastream).

## Phương pháp
"Expert system" dự báo dấu lợi suất ngày kế tiếp từ lợi suất 1–5 ngày trước (moving-average/momentum); phiên bản long-only và long-short; chỉ số đánh giá: risk-return ratio (return năm/vol năm); **phí 25 bps mỗi giao dịch** (spread + hoa hồng).

## Kết quả chính
- Danh mục equal-weight 27 mã (AVG): risk-return ratio **1,20–1,62** (long-only) tùy lookback 1–5 ngày; kết quả đều theo lookback (robust).
- Chỉ số và một số cổ phiếu cho "statistical arbitrage vừa phải" sau phí.
- **Long-short không tốt hơn long-only** một cách robust → mất khả năng short ở VN không quá thiệt trong bối cảnh ngày.
- Thanh khoản giới hạn quy mô: lệnh > 1 triệu USD gây tác động giá đáng kể.

## Hạn chế
- **Survivorship/look-ahead**: chọn mã theo thành phần VN30 và thanh khoản trong mẫu (không nói là point-in-time).
- Không xét ràng buộc **T+2** (lookback 1 ngày, nắm giữ 1 ngày là không khả thi với cổ phiếu cơ sở! mua hôm nay chỉ bán được chiều T+2) — điểm quan trọng mà paper bỏ qua. Áp dụng được cho VN30F (T+0) nhưng không cho cổ phiếu.
- Không có kiểm định data-snooping (White RC/Hansen SPA); giai đoạn chủ yếu thị trường tăng 2013–2018.

## Liên quan dự án
- Giả định phí 25 bps/chiều là mốc tham chiếu học thuật cho VN (ta đề xuất 55 bps khứ hồi base — tương thích).
- Bài học: mọi chiến lược ngắn hạn phải mô hình **T+2 settlement** (holding ≥ 2 phiên) → khác biệt cốt lõi giữa backtest "chuẩn quốc tế" và VN. Đây là gap có thể nêu trong báo cáo.
- Baseline gợi ý: time-series momentum ngắn hạn trên VN30 Index/VN30F (thực thi được bằng VN30F, T+0, short được).
