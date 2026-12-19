"""Vietnam: daily VN30 index closes consolidated from three free sources.

No free source is both complete and clean (checked on data up to 2023, see
vietnam/method1_bayes_forgetting/README.md "Dữ liệu"):
- CafeF (cafef.vn, the endpoint behind its "Lịch sử giá" page): VN30 from 2012-02-06;
  misses 19 trading days; open price stale (= previous close) on 63 / 23 / 47 / 48% of
  days in 2018 / 2019 / 2020 / 2021; at least one gross close error (2021-02-01: 1549.81).
- VCI / Vietcap (trading.vietcap.com.vn chart API, the source vnstock uses): VN30 from
  2012-02-06; 60 OHLC rows with high/low inconsistent with open/close; stale opens in
  some years; some dates not in any other source.
- DNSE (services.entrade.com.vn chart API): VN30 only from 2020-05-11; VN-Index from 2012.

Opens are not used (unreliable); returns are close-to-close (trades fill at the closing
auction, ATC); high/low enter only the variance proxy. Rules 1-2 were fixed before any
model was run; rule 3 was added after the first dev run (deviation 1):

1. Calendar: a date is a trading day if at least 2 of {CafeF VN30, VCI VN30, DNSE VN30,
   DNSE VN-Index} have a bar on it.
2. Close: candidates are the VN30 closes of the sources present that day.
   - "consensus": at least two candidates agree within AGREE_TOL (relative); the value
     is the median of the agreeing candidates.
   - "arbitrated": candidates disagree; pick the one whose log return from the previous
     consolidated close is closest to the same-day VN-Index log return (DNSE). VN30 and
     VN-Index move together (daily correlation ~0.95), so a wrong print shows up as a
     return that the broad index did not have.
   - "single": only one VN30 source has the date; its close is used and flagged.
   The status of every day is kept in the output so results can be re-run without the
   disputed days or with a single source.
3. High / low (only for the range proxy; added as deviation 1 after the first dev run,
   see trials.md): median over the sources whose range passes `range_admissible`.

Downloaded content is treated as untrusted data: only JSON numbers and timestamps are
parsed. Caches live in data/raw/vietnam/ (not committed: no redistribution rights).
"""

from __future__ import annotations

import json
import time
import urllib.request
from datetime import date, datetime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from core import PROJECT_ROOT

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "vietnam"
HANOI = ZoneInfo("Asia/Ho_Chi_Minh")
UA = {"User-Agent": "Mozilla/5.0 (research script)"}
AGREE_TOL = 5e-4  # two closes "agree" if they differ by at most 0.05%
RANGE_LIMIT = 0.07  # HOSE daily price limit (+-7%); bounds the index's intraday range
PAUSE_S = 1.0  # be polite: at most one request per second
SAMPLE_START = pd.Timestamp("2012-02-06")  # VN30 official start

# ---------------------------------------------------------------- CafeF
CAFEF_URL = (
    "https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx"
    "?ExchangeType=HOSE&Symbol={sym}&StartDate={start}&EndDate={end}&PageIndex={page}&PageSize=30"
)
CAFEF_FIRST_YEAR = {"VN30INDEX": 2012, "E1VFVN30": 2014}
CAFEF_COLUMNS = {
    "GiaMoCua": "open", "GiaCaoNhat": "high", "GiaThapNhat": "low", "GiaDongCua": "close",
    "GiaDieuChinh": "adj_close", "KhoiLuongKhopLenh": "volume", "GiaTriKhopLenh": "value_bn",
    "KLThoaThuan": "pt_volume", "GtThoaThuan": "pt_value_bn",
}


def _get_json(url: str, body: dict | None = None, headers: dict | None = None):
    data = None if body is None else json.dumps(body).encode()
    h = {**UA, **(headers or {})}
    if body is not None:
        h["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=60) as r:
        return json.loads(r.read())


def download_cafef(sym: str, last_year: int | None = None) -> pd.DataFrame:
    """All years of `sym` from CafeF (30 rows per page), cached as CSV."""
    rows = []
    for y in range(CAFEF_FIRST_YEAR[sym], (last_year or date.today().year) + 1):
        page, got = 1, []
        while True:
            d = _get_json(CAFEF_URL.format(sym=sym, start=f"01/01/{y}", end=f"12/31/{y}", page=page))["Data"]
            batch = d["Data"] or []
            got += batch
            time.sleep(PAUSE_S)
            if not batch or len(got) >= int(d["TotalCount"]):
                break
            page += 1
        print(f"  CafeF {sym} {y}: {len(got)} rows")
        rows += got
    df = pd.DataFrame(rows)
    if (df["Symbol"] != sym).any():
        raise ValueError(f"unexpected symbols in response: {set(df['Symbol'])}")
    df["date"] = pd.to_datetime(df["Ngay"], format="%d/%m/%Y")
    df = df.rename(columns=CAFEF_COLUMNS)[["date", *CAFEF_COLUMNS.values()]]
    df = df.sort_values("date").drop_duplicates("date", keep="last").set_index("date")
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_DIR / f"{sym}.csv")
    return df


# ---------------------------------------------------------------- VCI and DNSE
VCI_URL = "https://trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart"
VCI_HEADERS = {"Referer": "https://trading.vietcap.com.vn/", "Origin": "https://trading.vietcap.com.vn"}
DNSE_URL = "https://services.entrade.com.vn/chart-api/v2/ohlcs/index?symbol={sym}&resolution=1D&from={f}&to={t}"


def _bars(d: dict) -> pd.DataFrame:
    """t/o/h/l/c/v arrays -> DataFrame indexed by Hanoi trading date."""
    idx = (pd.to_datetime(pd.Series(d["t"]).astype("int64"), unit="s").dt.tz_localize("UTC")
           .dt.tz_convert(HANOI).dt.normalize().dt.tz_localize(None))
    df = pd.DataFrame({k: np.asarray(d[s], float) for k, s in
                       [("open", "o"), ("high", "h"), ("low", "l"), ("close", "c"), ("volume", "v")]})
    df.index = pd.DatetimeIndex(idx, name="date")
    return df.sort_index().loc[lambda x: ~x.index.duplicated(keep="last")]


def download_vci(sym: str = "VN30") -> pd.DataFrame:
    to = int(datetime.now(HANOI).timestamp())
    d = _get_json(VCI_URL, {"timeFrame": "ONE_DAY", "symbols": [sym], "to": to, "countBack": 6000}, VCI_HEADERS)[0]
    if d.get("symbol") not in (sym, None):
        raise ValueError(f"unexpected symbol {d.get('symbol')}")
    df = _bars(d)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_DIR / f"{sym}_vci.csv")
    return df


def download_dnse(sym: str) -> pd.DataFrame:
    f = int(datetime(2011, 1, 1, tzinfo=HANOI).timestamp())
    t = int(datetime.now(HANOI).timestamp())
    df = _bars(_get_json(DNSE_URL.format(sym=sym, f=f, t=t)))
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_DIR / f"{sym}_dnse.csv")
    return df


# ---------------------------------------------------------------- loading
SOURCES = {  # name -> (cache file, downloader)
    "cafef": ("VN30INDEX.csv", lambda: download_cafef("VN30INDEX")),
    "vci": ("VN30_vci.csv", lambda: download_vci("VN30")),
    "dnse": ("VN30_dnse.csv", lambda: download_dnse("VN30")),
    "vni": ("VNINDEX_dnse.csv", lambda: download_dnse("VNINDEX")),
}


def load_source(name: str, refresh: bool = False) -> pd.DataFrame:
    fname, dl = SOURCES[name]
    path = RAW_DIR / fname
    if refresh or not path.exists():
        dl()
    return pd.read_csv(path, index_col="date", parse_dates=["date"]).sort_index()


def source_dates(name: str) -> pd.DatetimeIndex:
    """Dates present in a cached source; reads the date column only (no prices)."""
    return pd.DatetimeIndex(pd.read_csv(RAW_DIR / SOURCES[name][0], usecols=["date"], parse_dates=["date"])["date"])


def last_complete_day(now: datetime | None = None) -> pd.Timestamp:
    """Last Hanoi date whose daily bar is final (HOSE closing auction ends 14:45)."""
    now = (now or datetime.now(HANOI)).astimezone(HANOI)
    today = pd.Timestamp(now.date())
    return today if now.hour * 60 + now.minute >= 15 * 60 + 30 else today - pd.Timedelta(days=1)


def consolidate(src: dict[str, pd.DataFrame], last_day: pd.Timestamp | None = None) -> pd.DataFrame:
    """Apply the rules in the module docstring. Returns columns:
    close, low, high (medians over sources), status (consensus / arbitrated / single),
    n_sources, and one column per source with its VN30 close (NaN where absent)."""
    vn30 = {k: src[k]["close"] for k in ("cafef", "vci", "dnse") if k in src}
    vni = src["vni"]["close"]
    presence = pd.DataFrame({**{k: s.notna() for k, s in vn30.items()}, "vni": vni.notna()}).fillna(False)
    days = presence.index[presence.sum(axis=1) >= 2]
    days = days[days >= SAMPLE_START]
    if last_day is not None:
        days = days[days <= last_day]

    table = pd.DataFrame(vn30).reindex(days)
    vni_ret = np.log(vni).diff().reindex(days)  # same-day VN-Index return (DNSE)
    out_close, status = [], []
    prev = np.nan
    for d, row in table.iterrows():
        cand = row.dropna()
        if cand.empty:  # date backed only by VN-Index + one other non-VN30 source: impossible here
            raise ValueError(f"{d.date()}: trading day with no VN30 close")
        vals = cand.to_numpy()
        agree = [v for v in vals if (np.abs(vals / v - 1.0) <= AGREE_TOL).sum() >= 2]
        if len(cand) == 1:
            c, st = vals[0], "single"
        elif agree:
            c, st = float(np.median(agree)), "consensus"
        else:
            r = vni_ret.get(d, np.nan)
            if np.isfinite(prev) and np.isfinite(r):
                c = float(vals[np.argmin(np.abs(np.log(vals / prev) - r))])
            else:  # no arbiter: fall back to VCI (most complete calendar)
                c = float(cand.get("vci", vals[0]))
            st = "arbitrated"
        out_close.append(c)
        status.append(st)
        prev = c
    out = table.add_prefix("close_")
    # high / low (used only for the range proxy, which also widens the range to contain
    # both closes; see core.features.true_range_gk). Deviation 1 (see trials.md): a source's
    # high/low is used only if it is admissible (range_admissible); median over admissible
    # sources; if none, NaN -> the proxy falls back to the range of the two closes.
    close_s = pd.Series(out_close, index=days)
    prev_s = close_s.shift(1)
    ok = {k: range_admissible(src[k].reindex(days), close_s, prev_s) for k in vn30}
    for col in ("high", "low"):
        vals = pd.DataFrame({k: src[k][col].reindex(days).where(ok[k]) for k in vn30})
        out.insert(0, col, vals.median(axis=1).to_numpy())
    out.insert(0, "close", out_close)
    out.insert(3, "status", status)
    out.insert(4, "n_sources", table.notna().sum(axis=1).to_numpy())
    out["n_range_sources"] = pd.DataFrame(ok).sum(axis=1).to_numpy()
    # largest disagreement between admissible sources on the (log) high or low; used only by
    # the pre-specified sensitivity analysis, never by a model (0 if fewer than 2 sources)
    spread = [np.log(pd.DataFrame({k: src[k][col].reindex(days).where(ok[k]) for k in vn30})) for col in ("high", "low")]
    out["range_spread"] = np.maximum(*[(x.max(axis=1) - x.min(axis=1)).fillna(0.0).to_numpy() for x in spread])
    return out


def range_admissible(s: pd.DataFrame, close: pd.Series, prev_close: pd.Series) -> pd.Series:
    """True where one source's high/low can be trusted on that day:
    (a) low <= own close <= high and low > 0;
    (b) own close agrees with the consolidated close within AGREE_TOL (same print);
    (c) high and low within +-RANGE_LIMIT of the previous consolidated close: HOSE caps every
        stock at +-7% of its reference price, so a cap-weighted index cannot leave that band.
    Added after the dev run found two gross high/low errors passing through the median
    (2019-07-09 CafeF low 86.32; 2021-02-01 CafeF 1549.81); see trials.md, deviation 1."""
    h, l, c = s["high"], s["low"], s["close"]
    a = (l > 0) & (l <= c) & (c <= h)
    b = (c / close - 1.0).abs() <= AGREE_TOL
    band = (h <= prev_close * (1 + RANGE_LIMIT)) & (l >= prev_close * (1 - RANGE_LIMIT))
    return (a & b & (band | prev_close.isna())).fillna(False)


def load_vn30(refresh: bool = False, last_day: pd.Timestamp | None = None) -> pd.DataFrame:
    last = last_day if last_day is not None else last_complete_day()
    src = {k: load_source(k, refresh).loc[:last] for k in SOURCES}  # cut BEFORE consolidating
    return consolidate(src, last)
