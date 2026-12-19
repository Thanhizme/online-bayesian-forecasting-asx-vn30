import numpy as np
import pandas as pd

from australia import data
from core import features


def test_garman_klass_known_value():
    # ln(H/L) = ln(1.1), ln(C/O) = 0  ->  0.5 * ln(1.1)^2
    assert np.isclose(features.garman_klass(100, 110, 100, 100), 0.5 * np.log(1.1) ** 2)
    # never negative, even when close sits at the high/low
    assert features.garman_klass(100, 110, 100, 110) >= 0


def test_open_to_open_return_adds_dividend_on_ex_date(prices):
    f = features.build(prices)
    i = 299  # dividend sits on row 300 (ex-date): earned by holding open_299 -> open_300
    o = prices["open"].to_numpy()
    assert np.isclose(f["y"].iloc[i], np.log((o[i + 1] + 1.0) / o[i]))
    assert np.isclose(f["y"].iloc[i + 1], np.log(o[i + 2] / o[i + 1]))


def test_regressor_timing(prices):
    f = features.build(prices)
    x = f["x"].to_numpy()
    t = 100
    assert np.isclose(f["d"].iloc[t], x[t - 1])
    assert np.isclose(f["w"].iloc[t], x[t - 5 : t - 1].mean())  # x_{t-5..t-2}
    assert np.isclose(f["m"].iloc[t], x[t - 21 : t - 5].mean())  # x_{t-21..t-6}
    assert np.isclose(f["x_next"].iloc[t], x[t + 1])
    assert np.isclose(f["y_next"].iloc[t], f["y"].iloc[t + 1])


def test_clean_drops_stub_incomplete_and_early_rows(prices):
    raw = prices.copy()
    raw.loc[pd.Timestamp("2013-06-28")] = [50, 50, 50, 50, 1e5, 0]  # before sample start
    raw = raw.sort_index()
    stub_day = raw.index[10]
    raw.loc[stub_day, ["open", "high", "low", "close", "volume"]] = [50, 50, 50, 50, 0]
    last = raw.index[-3]
    out, rep = data.clean(raw.sort_index(), last_day=last, reference_dividends=False)
    assert out.index.min() >= pd.Timestamp(data.SAMPLE_START)
    assert out.index.max() == last and rep.dropped_incomplete == 2
    assert stub_day.strftime("%Y-%m-%d") in rep.dropped_holiday_stubs
    assert stub_day not in out.index


def test_clean_removes_duplicate_dividend(prices):
    raw = prices.copy()
    raw.iloc[302, raw.columns.get_loc("dividend")] = 1.0  # repeats the row-300 dividend 2 days later
    out, rep = data.clean(raw, reference_dividends=False)
    assert rep.dropped_duplicate_dividends == [raw.index[302].strftime("%Y-%m-%d")]
    assert out["dividend"].iloc[302] == 0.0 and out["dividend"].iloc[300] == 1.0
    assert out["dividend"].iloc[600] == 1.0  # a later, genuine dividend is kept


def test_reference_dividends_replace_yahoo_inside_coverage(tmp_path):
    idx = pd.bdate_range("2016-09-26", "2016-10-07")
    px = pd.DataFrame({"open": 50.0, "high": 51.0, "low": 49.0, "close": 50.0, "volume": 1e5, "dividend": 0.0}, index=idx)
    px.loc["2016-09-30", "dividend"] = 0.695911  # Yahoo: one day late
    ref = tmp_path / "ref.csv"
    ref.write_text("ex_date,amount\n2016-09-29,0.695911\n")
    rep = data.CleanReport()
    out = data.apply_reference_dividends(px, rep, path=ref, coverage=[("2016-09-01", "2016-12-31")])
    assert out.loc["2016-09-29", "dividend"] == 0.695911 and out.loc["2016-09-30", "dividend"] == 0.0
    assert {d["date"] for d in rep.dividend_overrides} == {"2016-09-29", "2016-09-30"}


def test_load_datanalysis_drops_holiday_blank_rows(tmp_path):
    f = tmp_path / "da.csv"
    f.write_text(
        "ASX Code,Company Name,Date,Open,High,Low,Close,Volume,Market Capitalisation($m),Shares on Issue\n"
        "STW,X,15/06/2021,68.3,68.5,68.0,68.4,1000,1,1\n"
        "STW,X,14/06/2021,,,,68.270,,1,1\n"
        "STW,X,11/06/2021,68.220,68.450,67.920,68.270,73132,1,1\n"
    )
    bars, blanks = data.load_datanalysis(f)
    assert blanks == ["2021-06-14"]
    assert list(bars.index.strftime("%Y-%m-%d")) == ["2021-06-11", "2021-06-15"]  # sorted ascending
    assert bars.loc["2021-06-11", "close"] == 68.27
