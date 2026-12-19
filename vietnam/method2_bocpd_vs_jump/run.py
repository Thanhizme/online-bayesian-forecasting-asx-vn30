"""VN-C real-data run (dev only, <= 2023): density forecasts of y_{t+2}, scores and long/cash signals.

Design: PLAN.md (locked; section 8 overrides 3-6). A real-data run is always logged in trials.jsonl: a 'start' record
(PLAN hash verified, SHA-256 of every method .py) before any work and an 'end' record before anything is printed.

Usage (from the project root):  python vietnam/method2_bocpd_vs_jump/run.py --reason "<why this run>"
Outputs in results/: forecasts_daily.csv, signals_daily.csv, density_summary.csv, diagnostics.json, jm_cv_lambda.csv,
jm_refit_diagnosis.csv.
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from core import evaluate, features  # noqa: E402
from vietnam.method2_bocpd_vs_jump import baselines, bocpd, data_vnc, hmm, jump, provenance, signals  # noqa: E402

RESULTS = HERE / "results"
TRIAL = "vnc_dev_run"
H_MAIN, H_ALT = 1 / 250, (1 / 125, 1 / 500)
GRID_MAIN, GRID_ALT = 300, 600
DEV_START = pd.Timestamp("2015-01-01")
ECON_START = pd.Timestamp("2017-01-01")
REF_START_DATE = pd.Timestamp("2013-01-01")
SIGMA_STAR_END = pd.Timestamp("2014-12-31")
LOG100 = np.log(100.0)
LAST_OUTCOME = pd.Timestamp("2024-01-01")  # outcome_end must be strictly before this


def build_forecasts(dates, y, c, hi, lo, score, var, first_dec: int) -> pd.DataFrame:
    """Pure. Long table of forecasts made at decision days t = first_dec .. M-3 for y_{t+2}.

    dates[j], y[j] (percent): the j-th return; row j+1 of the price arrays c/hi/lo is the day of return j.
    score[name][t], var[name][t] (percent units): log density / variance of y_{t+2} forecast at t (length M-2).
    Output: var in decimal^2, logscore in log-return units (+log 100), y_next = y_{t+2}/100,
    proxy_next = true-range GK of the holding day (PLAN 8.16): C_{t+1}, H_{t+2}, L_{t+2}, C_{t+2}
    = rows t+2, t+3, t+3, t+3."""
    M = len(y)
    t_idx = np.arange(first_dec, M - 2)
    proxy = features.true_range_gk(c[t_idx + 2], hi[t_idx + 3], lo[t_idx + 3], c[t_idx + 3])
    rows = []
    for name in score:
        rows.append(pd.DataFrame({"date": dates[t_idx], "outcome_end": dates[t_idx + 2], "model": name,
                                  "var": var[name][t_idx] / 1e4, "logscore": score[name][t_idx] + LOG100,
                                  "y_next": y[t_idx + 2] / 100.0, "proxy_next": proxy}))
    fc = pd.concat(rows, ignore_index=True)
    if not (fc["outcome_end"].max() < LAST_OUTCOME and fc["date"].min() >= DEV_START):
        raise ValueError("forecast table outside the dev window (an outcome on/after 2024-01-01 or a decision before 2015-01-01)")
    return fc


def build_scores(y, res: dict, ew, gar: dict, gar5: dict, hm: dict) -> tuple[dict, dict]:
    """Pure. Log scores and variances (percent units, index t = forecast made at t for y_{t+2}, length M-2) of every
    model. Scored observation of index t is y[t+2] = y[2:][t]."""
    score = {k: v["logscore2"] for k, v in res.items()}
    var = {k: v["var2"] for k, v in res.items()}
    score["EWMA-N"] = baselines.logpdf_normal(y[2:], ew[:-2]); var["EWMA-N"] = ew[:-2]
    score["EWMA-t"] = baselines.logpdf_t_var(y[2:], ew[:-2]); var["EWMA-t"] = ew[:-2]
    score["GARCH-t"] = baselines.logpdf_t_var(y[2:], gar["var2"][:-2], gar["nu"][:-2]); var["GARCH-t"] = gar["var2"][:-2]
    score["GARCH-t5"] = baselines.logpdf_t_var(y[2:], gar5["var2"][:-2], 5.0); var["GARCH-t5"] = gar5["var2"][:-2]
    score["HMM2-N"] = hm["logscore2"]; var["HMM2-N"] = hm["var2"]
    return score, var


def build_signals(dates, y, econ: int, end: int, weights: dict[str, np.ndarray]) -> pd.DataFrame:
    """Pure. Signal table for decision days econ-20 .. end-1 (end = M-2): date, outcome_end (= date of y_{t+2}), y_next and
    one column per weight. weights[name][t] is decided with y_{0..t} and earns y_{t+2}. NaN is allowed only BEFORE `econ` (cash there); a NaN from `econ` on is an error."""
    sl = slice(econ - 20, end)
    out = {"date": dates[sl], "outcome_end": dates[np.arange(len(y))[sl] + 2], "y_next": y[np.arange(len(y))[sl] + 2] / 100.0}
    for name, w in weights.items():
        w = np.asarray(w, float)
        if np.isnan(w[econ:end]).any():
            raise ValueError(f"NaN weight for {name} on or after the economics start")
        out[name] = np.nan_to_num(w, nan=0.0)[sl]
    df = pd.DataFrame(out)
    if not df["outcome_end"].max() < LAST_OUTCOME:
        raise ValueError("signal table has an outcome on/after 2024-01-01")
    return df


def _garch(y):
    return baselines.garch_run(y)


def _garch5(y):
    return baselines.garch_run(y, nu_fixed=5.0)


def _hmm(y):
    r = hmm.hmm_run(y)
    return {"p_high": r["p_high"], "logscore2": hmm.hmm_logscore2(r, y), "var2": r["var2"][:-2], "n_fits": len(r["fits"])}


def _jm(args):
    y, month_starts, t_end = args
    return signals.jm_all(y, month_starts, t_end, with_cv=True)


def refit_table(dates, jm: dict) -> pd.DataFrame:
    rows = []
    sets = [("JM-fix", jump.LAM_FIX, jm["_fits_fix"]), ("JM-vol", jump.LAM_FIX, jm["_fits_vol"])]
    sets += [("JM-lambda", lam, f) for lam, f in jm["_fits_lam"].items()]
    for name, lam, fits in sets:
        for f in fits:
            rows.append({"model": name, "lambda": lam, "date": dates[f["r"]], **{k: v for k, v in f.items() if np.ndim(v) == 0}})
    return pd.DataFrame(rows)


class _Now:
    """Stand-in for a finished future (used when no executor is given)."""

    def __init__(self, value):
        self._v = value

    def result(self):
        return self._v


def _submit(ex, fn, *args):
    return ex.submit(fn, *args) if ex is not None else _Now(fn(*args))


class Assembled(NamedTuple):
    """Result of `assemble`: the three tables that are written to disk, the per-model scores, and the internals that
    `main` needs for diagnostics.json and the other result files."""
    forecasts: pd.DataFrame
    signals: pd.DataFrame
    scores: dict  # {"score": {model: array}, "var": {model: array}} in percent units, index t = forecast made at t
    ctx: dict


def assemble(df: pd.DataFrame, ex=None) -> Assembled:
    """Everything that turns a price table (date index; close, high, low) into the forecast table and the signal table.
    No file is read or written. `ex` is an optional executor (e.g. ProcessPoolExecutor) used only to run the slow
    models in parallel; with ex=None the same computation runs in this process (identical output)."""
    ypct = data_vnc.log_returns_pct(df["close"])
    dates, y = ypct.index, ypct.to_numpy()
    M = len(y)
    first_dec = int(np.searchsorted(dates.to_numpy(), np.datetime64(DEV_START)))
    econ = int(np.searchsorted(dates.to_numpy(), np.datetime64(ECON_START)))
    ref_start = int(np.searchsorted(dates.to_numpy(), np.datetime64(REF_START_DATE)))
    sig_star_n = int(np.searchsorted(dates.to_numpy(), np.datetime64(SIGMA_STAR_END), side="right"))
    sigma_star = float(np.std(y[:sig_star_n] / 100.0, ddof=1))
    month_starts = signals.month_start_days(dates[: M - 2], econ)
    end = M - 2

    f_g, f_g5 = _submit(ex, _garch, y), _submit(ex, _garch5, y)  # slow models first (in parallel when `ex` is given)
    f_h, f_j = _submit(ex, _hmm, y), _submit(ex, _jm, (y, month_starts, M - 2))
    res = {}
    res["STATIC-t"] = bocpd.bocpd_run(y, "t", 0.0, GRID_MAIN)
    res["BOCPD-N"] = bocpd.bocpd_run(y, "N", H_MAIN, GRID_MAIN)
    res["BOCPD-t"] = bocpd.bocpd_run(y, "t", H_MAIN, GRID_MAIN)
    for h in H_ALT:
        res[f"BOCPD-t(H=1/{round(1 / h)})"] = bocpd.bocpd_run(y, "t", h, GRID_MAIN)
    res600 = bocpd.bocpd_run(y, "t", H_MAIN, GRID_ALT)
    ew = baselines.ewma_var(y)
    gar, gar5, hm, jm = f_g.result(), f_g5.result(), f_h.result(), f_j.result()
    score, var = build_scores(y, res, ew, gar, gar5, hm)

    c, hi, lo = (df[k].to_numpy() for k in ("close", "high", "low"))
    fc = build_forecasts(dates, y, c, hi, lo, score, var, first_dec)

    # signals (decision at t uses y_{0..t}); saved from econ-20 to M-3
    sg = bocpd.bocpd_signal(res["BOCPD-t"], ref_start)
    sg600 = bocpd.bocpd_signal(res600, ref_start)
    alt = {f"H=1/{round(1 / h)}": bocpd.bocpd_signal(res[f"BOCPD-t(H=1/{round(1 / h)})"], ref_start) for h in H_ALT}
    vt = np.zeros(M)
    vt[econ:end] = signals.vol_target_weights(ew[econ:end], sigma_star)
    wts = {"JM-CV": jm["JM-CV"], "JM-fix": jm["JM-fix"], "JM-vol": jm["JM-vol"],
           "BOCPD-hyst": sg["w_hyst"], "BOCPD-half": sg["w_half"],
           "HMM2": signals.hmm_signal(hm["p_high"]), "VolTarget": vt}
    wts.update({f"JM-lam{lam:g}": p for lam, p in jm["_paths"].items()})  # fixed-lambda paths (for ex-post tables)
    sig = build_signals(dates, y, econ, end, wts)
    ctx = {"dates": dates, "y": y, "M": M, "first_dec": first_dec, "econ": econ, "end": end, "ref_start": ref_start,
           "sigma_star": sigma_star, "month_starts": month_starts, "gar": gar, "gar5": gar5, "hm": hm, "jm": jm,
           "sg": sg, "sg600": sg600, "alt": alt, "wts": wts, "ew": ew, "res": res}
    return Assembled(fc, sig, {"score": score, "var": var}, ctx)


def main(reason: str) -> None:
    code = provenance.start(TRIAL, reason)
    warnings.filterwarnings("ignore")
    RESULTS.mkdir(exist_ok=True)
    df = data_vnc.load_vn30()
    with ProcessPoolExecutor(max_workers=4) as ex:
        out = assemble(df, ex)
    fc, sig, ctx = out.forecasts, out.signals, out.ctx
    dates, M, econ, end, first_dec, ref_start = ctx["dates"], ctx["M"], ctx["econ"], ctx["end"], ctx["first_dec"], ctx["ref_start"]
    gar, gar5, hm, jm, sg, sg600, alt, wts = (ctx[k] for k in ("gar", "gar5", "hm", "jm", "sg", "sg600", "alt", "wts"))
    fc.to_csv(RESULTS / "forecasts_daily.csv", index=False)
    summ = []
    for name, g in fc.groupby("model", sort=False):
        summ.append({"model": name, "n": len(g), "logscore": g.logscore.mean(), "n_nan": int(g.logscore.isna().sum()),
                     "qlike": np.nanmean(evaluate.qlike(g.proxy_next.to_numpy(), g["var"].to_numpy())),
                     "mean_vol_ann": float(np.sqrt(g["var"] * 252).mean())})
    summ = pd.DataFrame(summ)
    summ.to_csv(RESULTS / "density_summary.csv", index=False)
    sig.to_csv(RESULTS / "signals_daily.csv", index=False)
    pd.Series(jm["_chosen"]).rename_axis("decision_idx").rename("lambda").to_frame().assign(
        date=lambda d: dates[d.index.to_numpy()]).to_csv(RESULTS / "jm_cv_lambda.csv")
    refit_table(dates, jm).to_csv(RESULTS / "jm_refit_diagnosis.csv", index=False)

    def stats(w):
        w = np.nan_to_num(np.asarray(w, float), nan=0.0)[econ:end]
        return {"cash_share": float((w == 0).mean()), "switches_yr": signals.switches_per_year(w)}

    diag = {
        "n_obs": M, "first_dec_idx": first_dec, "econ_idx": econ, "ref_start_idx": ref_start, "sigma_star": ctx["sigma_star"],
        "n_scored": int(M - 2 - first_dec), "garch_failed_refits": gar["n_fail"], "garch_nonconverged_fits": gar["n_nonconv"],
        "garch5_failed_refits": gar5["n_fail"], "garch5_nonconverged_fits": gar5["n_nonconv"],
        "garch_fits_total": len(gar["fits"]), "hmm_fits": hm["n_fits"],
        "jm_fix_fits_single_state": int(sum(f["n_states"] < 2 for f in jm["_fits_fix"])),
        "jm_fix_fits_total": len(jm["_fits_fix"]),
        "jm_cv_lambda_counts": pd.Series(jm["_chosen"]).value_counts().sort_index().to_dict(),
        "grid600_vs_300_signal_agreement": float((sg["w_hyst"][econ:end] == sg600["w_hyst"][econ:end]).mean()),
        "switch_definition": "position changes per year including the entry from cash",
        "signal_stats": {"BOCPD-hyst": stats(sg["w_hyst"]), "BOCPD-half": stats(sg["w_half"]),
                         "JM-CV": stats(jm["JM-CV"]), "JM-fix": stats(jm["JM-fix"]), "JM-vol": stats(jm["JM-vol"]),
                         "HMM2": stats(wts["HMM2"]),
                         **{f"BOCPD-hyst {k}": stats(v["w_hyst"]) for k, v in alt.items()}},
    }
    (RESULTS / "diagnostics.json").write_text(json.dumps(diag, indent=2, default=str), encoding="utf-8")
    provenance.end(
        TRIAL, reason,
        {"H": H_MAIN, "H_alt": H_ALT, "grid": [GRID_MAIN, GRID_ALT], "nu": bocpd.NU, "prior_sd": bocpd.PRIOR_SD, "lam_ewma": 0.94,
         "garch": "t and t5 (true refit, nu fixed), refit 21, expanding, min 500", "hmm": "2 states, min 500, refit 21, 10 inits",
         "jm": {"lambdas": jump.LAMBDAS, "fix": jump.LAM_FIX, "refit": jump.REFIT, "fit_max": jump.FIT_MAX, "burn": jump.BURN},
         "costs_bps_side": [15, 27.5, 55]},
        "dev decisions 2015-01-01..2023 (outcomes before 2024-01-01); signals from 2017-01-01",
        {"logscore": dict(zip(summ.model, summ.logscore.round(5))), "diagnostics": diag}, code,
        note="PLAN.md locked; no model setting changed because of results")
    pd.set_option("display.width", 200)
    print(summ.round(4).to_string())
    print(json.dumps(diag, indent=2, default=str))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reason", required=True, help="why this run is made (written to trials.jsonl)")
    main(ap.parse_args().reason)
