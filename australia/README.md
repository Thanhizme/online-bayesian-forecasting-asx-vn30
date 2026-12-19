# Úc

Dữ liệu chung: [data.py](data.py) (STW: DatAnalysis là nguồn chính, Yahoo dự phòng; mẫu từ 01/07/2013; warm-up đến 30/06/2015, dev 07/2015–12/2023, holdout từ 01/2024). Lãi suất: [rates.py](rates.py); A-VIX: [au_vix.py](au_vix.py); tín hiệu Mỹ: [us_signal.py](us_signal.py).

| Thư mục | Phương pháp | Trạng thái |
|---|---|---|
| [method1_bayes_forgetting](method1_bayes_forgetting/README.md) | AU-A: dự báo volatility Bayes có forgetting, volatility targeting | Xong; holdout đã mở một lần (21/11/2026) |
| [method2_overnight_beta](method2_overnight_beta/README.md) | AU-B: beta qua đêm theo S&P 500 | Chưa làm |
| [method3_asx20_panel](method3_asx20_panel/README.md) | AU-C: beta Bayes phân tầng cho 20 cổ phiếu lớn ASX | Kế hoạch bản 2 (nháp, [PLAN.md](method3_asx20_panel/PLAN.md)); chờ dữ liệu LSEG; [nhật ký](method3_asx20_panel/trials.md) |
