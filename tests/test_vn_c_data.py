"""VN-C data loader safety (PLAN section 0). Uses synthetic files in a temp dir; the only real files touched are the
two pinned ones, and only to HASH them (never parsed here)."""

import hashlib
import inspect
import json

import numpy as np
import pandas as pd
import pytest

from core import PROJECT_ROOT
from vietnam.method2_bocpd_vs_jump import data_vnc


def _frame(dates, n=None):
    n = len(dates)
    c = 100 * np.exp(np.cumsum(np.random.default_rng(0).standard_normal(n) * 0.01))
    return pd.DataFrame({"date": dates, "close": c, "low": c * 0.99, "high": c * 1.01})


def _write(path, df):
    df.to_csv(path, index=False)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _ok_dates(n=50):
    return list(pd.bdate_range("2020-01-01", periods=n).strftime("%Y-%m-%d"))


def test_loader_accepts_valid_file_with_matching_hash(tmp_path):
    p = tmp_path / "ok.csv"
    sha = _write(p, _frame(_ok_dates()))
    df = data_vnc._load(p, sha)
    assert len(df) == 50 and list(df.columns) == ["close", "low", "high"]
    assert df.index.is_monotonic_increasing and df.index.dtype.kind == "M"
    r = data_vnc.log_returns_pct(df["close"])
    assert len(r) == 49 and r.iloc[0] == pytest.approx(100 * np.log(df.close.iloc[1] / df.close.iloc[0]))
    assert r.index[0] == df.index[1]  # return j is dated by its close


def test_public_loaders_take_no_path_and_no_hash():
    assert len(inspect.signature(data_vnc.load_vn30).parameters) == 0
    assert len(inspect.signature(data_vnc.load_vn_a_forecasts).parameters) == 0


def test_loader_refuses_wrong_hash_before_parsing(tmp_path):
    p = tmp_path / "bad.csv"
    _write(p, _frame(_ok_dates(10)))
    with pytest.raises(ValueError, match="SHA-256"):
        data_vnc._load(p, "0" * 64)
    p.write_bytes(b"not,a,csv\n\x00\xff")  # garbage with a wrong hash must fail on the hash, not on parsing
    with pytest.raises(ValueError, match="SHA-256"):
        data_vnc._load(p, data_vnc.DEV_SHA256)


@pytest.mark.parametrize("mutate,msg", [
    (lambda d: d.assign(date=["2023-12-28", "2023-12-29", "2024-01-02"]), "after 2023-12-31"),
    (lambda d: d.assign(date=["2023-12-28", "2023-12-31", "2024-01-01"]), "after 2023-12-31"),
    (lambda d: d.assign(date=["2024-01-02", "2024-01-03", "2024-01-04"]), "after 2023-12-31"),
    (lambda d: d.assign(date=["2023-12-29", "2023-12-28", "2023-12-27"]), "not sorted"),  # even if descending, refuse
    (lambda d: d.assign(date=["2023-12-27", "2023-12-28", "2023-12-28"]), "duplicate"),
    (lambda d: d.assign(date=["2023-12-27", "garbage", "2023-12-29"]), "NaT"),
    (lambda d: d.assign(date=["2023-12-27", "", "2023-12-29"]), "NaT"),
    (lambda d: d.assign(low=[99.0, 99.0, 150.0]), "low > high"),
    (lambda d: d.assign(close=[100.0, np.nan, 100.0]), "NaN or non-positive"),
    (lambda d: d.assign(close=[100.0, 0.0, 100.0]), "NaN or non-positive"),
    (lambda d: d.assign(low=[-1.0, 99.0, 99.0]), "NaN or non-positive"),
])
def test_loader_guards_even_with_correct_hash(tmp_path, mutate, msg):
    base = pd.DataFrame({"date": ["2023-12-27", "2023-12-28", "2023-12-29"], "close": [100.0, 101.0, 102.0],
                         "low": [99.0, 100.0, 101.0], "high": [101.0, 102.0, 103.0]})
    p = tmp_path / "x.csv"
    sha = _write(p, mutate(base))
    with pytest.raises(ValueError, match=msg):
        data_vnc._load(p, sha)
    good = tmp_path / "good.csv"
    assert data_vnc._load(good, _write(good, base)).shape == (3, 3)


def test_last_allowed_day_itself_is_accepted(tmp_path):
    p = tmp_path / "edge.csv"
    base = pd.DataFrame({"date": ["2023-12-29", "2023-12-31"], "close": [1.0, 1.1], "low": [0.9, 1.0], "high": [1.1, 1.2]})
    assert len(data_vnc._load(p, _write(p, base))) == 2


def _vna(**over):
    d = {"date": ["2023-12-27", "2023-12-28"], "outcome_end": ["2023-12-29", "2023-12-29"], "model": ["x", "x"],
         "logscore": [1.0, 1.0], "y_next": [0.0, 0.0]}
    d.update(over)
    return pd.DataFrame(d)


@pytest.mark.parametrize("over,msg", [
    ({"outcome_end": ["2023-12-29", "2024-01-02"]}, "after 2023-12-31"),
    ({"date": ["2023-12-27", "2024-01-02"]}, "after 2023-12-31"),
    ({"outcome_end": ["2023-12-29", "oops"]}, "NaT"),
    ({"date": ["2023-12-27", "oops"]}, "NaT"),
])
def test_vn_a_guards(tmp_path, over, msg):
    p = tmp_path / "a.csv"
    sha = _write(p, _vna(**over))
    with pytest.raises(ValueError, match=msg):
        data_vnc._load_vn_a(p, sha)
    with pytest.raises(ValueError, match="SHA-256"):
        data_vnc._load_vn_a(p, "0" * 64)


def test_vn_a_loader_accepts_good_table(tmp_path):
    p = tmp_path / "a.csv"
    sha = _write(p, _vna())
    out = data_vnc._load_vn_a(p, sha)
    assert out.date.dtype.kind == "M" and out.outcome_end.dtype.kind == "M" and len(out) == 2


def test_results_reader_guards(tmp_path):
    ok = pd.DataFrame({"date": ["2020-01-02", "2020-01-03"], "x": [1, 2]})
    p = tmp_path / "r.csv"
    ok.to_csv(p, index=False)
    assert len(data_vnc._read_results(p)) == 2
    for bad, msg in ((ok.assign(date=["2020-01-02", "2024-01-03"]), "after 2023-12-31"),
                     (ok.assign(date=["2020-01-02", "zzz"]), "NaT"),
                     (ok.assign(date=["2020-01-02", "2020-01-02"]), "duplicate")):
        bad.to_csv(p, index=False)
        with pytest.raises(ValueError, match=msg):
            data_vnc._read_results(p)
    long = pd.DataFrame({"date": ["2020-01-02"] * 2, "model": ["a", "b"], "outcome_end": ["2020-01-06"] * 2})
    long.to_csv(p, index=False)
    assert len(data_vnc._read_results(p, ("date", "outcome_end"), ("date", "model"))) == 2
    long.assign(outcome_end=["2020-01-06", "2024-01-06"]).to_csv(p, index=False)
    with pytest.raises(ValueError, match="after 2023-12-31"):
        data_vnc._read_results(p, ("date", "outcome_end"), ("date", "model"))
    with pytest.raises(ValueError):
        data_vnc.read_results("../forecasts_daily.csv")  # file names only


def test_pinned_hashes_match_the_real_files_and_the_vn_a_lock():
    """Hash only (bytes are not parsed): the pinned dev file, and the frozen VN-A table against holdout_plan.json."""
    assert data_vnc.DEV_SHA256 == "69c631edb5b169b5ba85e97a029d1ea8b940975dd418eebdb0dbbd9644306e8a"
    assert hashlib.sha256(data_vnc.DEV_FILE.read_bytes()).hexdigest() == data_vnc.DEV_SHA256
    assert hashlib.sha256(data_vnc.VN_A_FILE.read_bytes()).hexdigest() == data_vnc.VN_A_SHA256
    plan = json.loads((PROJECT_ROOT / "vietnam" / "method1_bayes_forgetting" / "holdout_plan.json").read_text(encoding="utf-8"))
    locked = plan["data_sha256"]["vietnam/method1_bayes_forgetting/results/vn_a_forecasts_dev_daily.csv"]
    assert data_vnc.VN_A_SHA256 == locked
    assert str(data_vnc.DEV_FILE).replace("\\", "/").endswith("data/vn_c_dev/vn30_to_2023.csv")
    assert str(data_vnc.VN_A_FILE).replace("\\", "/").endswith("data/frozen_vn_a/vn_a_forecasts_dev_daily.csv")
    assert data_vnc.LAST_ALLOWED == pd.Timestamp("2023-12-31")


def test_log_returns_units_and_dropna():
    close = pd.Series([100.0, 110.0, 99.0], index=pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-03"]))
    r = data_vnc.log_returns_pct(close)
    np.testing.assert_allclose(r.to_numpy(), [100 * np.log(1.1), 100 * np.log(0.9)])


def test_read_results_requires_strictly_increasing_dates_within_each_group(tmp_path):
    p = tmp_path / "f.csv"
    ok = "date,model,x\n2020-01-02,a,1\n2020-01-03,a,2\n2020-01-02,b,3\n2020-01-03,b,4\n"
    p.write_text(ok, encoding="utf-8")
    assert len(data_vnc._read_results(p, ("date",), ("date", "model"))) == 4  # sorted within each model: fine
    p.write_text("date,model,x\n2020-01-03,a,1\n2020-01-02,a,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="strictly increasing"):
        data_vnc._read_results(p, ("date",), ("date", "model"))
    p.write_text("date,x\n2020-01-03,1\n2020-01-02,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="strictly increasing"):
        data_vnc._read_results(p)  # whole file is one group
    p.write_text("date,model,r,x\n2020-01-03,a,1,1\n2020-01-02,a,2,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="strictly increasing"):
        data_vnc._read_results(p, ("date",), ("model", "r"), sorted_within=("model",))
    assert len(data_vnc._read_results(p, ("date",), ("model", "r"), sorted_within=("r",))) == 2  # groups of one row
