#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.24", "scipy>=1.10"]
# ///
"""Statistics for small experiments: effects with intervals, detection floors, equivalence, the chance that B
beats A, sample sizes, timing series and multiple comparisons.

    stats.py ci FILE --col X [--by G --a A --b B] [--pair KEY | --cluster KEY] [--log]
                [--stat mean|median|pNN] [--margin M] [--expect A:B] [--filter COL=VALUE ...] [--json]
    stats.py prop K/N [K/N] [--margin M] [--json]
    stats.py size (--sd S | --p P | FILE --col X [--by G --a A --b B] [--pair KEY] [--log])
                  (--delta D | --n N) [--paired] [--equiv] [--ucl 0.8] [--fail RATE]
    stats.py timing FILE --col X [--warmup auto|N] [--json]
    stats.py adjust P [P ...] [--method holm|bh] [--labels NAME ...]
    stats.py looks RECORD [--claim TEXT]

ci, prop and adjust take --claim, --tier, --run and --record FILE. Comparisons print a RESULT line that carries
its own qualifiers (claim, effect and interval, tier, N and unit, floor, verdict, failures, run): quote it whole
rather than paraphrasing it. --record appends each analysis to a JSON-lines file; `looks` reads that file back and
says how many analyses, metrics and checks each claim has had, across sessions.

Without --by, ci describes one column. Given --margin, --claim, --tier, --run or --record, it also tests that column
against no effect, for a column that already holds each unit's difference (tested against 0) or, with --log, its
ratio (tested against 1), with the same verdict, RESULT line and record as two arms.

FILE is CSV (header row) or JSON lines; "-" reads stdin. Dotted names reach nested JSON fields (notes.ms).
Rows whose --col is missing or not a number are counted per arm as failures, never silently dropped.

Methods, chosen for coverage at small N (see references/methods.md for the evidence):
- means: t intervals on unit means (paired differences, or Welch for independent arms);
- --log: the same on log values, reported as a ratio of geometric means; use for timings and speedups;
- --stat median or pNN: BCa bootstrap over units, which runs narrow below about 40 units;
- proportions: Jeffreys (Beta) and Wilson intervals; the difference from Beta posteriors, with Newcombe alongside.

Run with `uv run stats.py ...` to have numpy and scipy installed automatically, or with python3 where they are.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import sys

try:
    import numpy as np
    from scipy import stats as st
except ImportError:  # pragma: no cover
    sys.exit("stats.py needs numpy and scipy: run it with `uv run stats.py ...`, or `pip install numpy scipy`")

POWER = 0.8
# Thresholds, with their reasons (see references/methods.md):
AUTOCORR_FLAG = 0.2      # lag-1 r above this: iid intervals ~20%+ too narrow (effective n factor (1-r)/(1+r) < 0.67)
OUTLIER_IQR = 3.0        # Tukey's "far out" fence; for normal data ~1 value in 400,000 lies beyond it
BOOT_SMALL_N = 40        # below this, bootstrap 95% intervals covered 90-94% in our checks; t intervals ~95%
CONFOUND_V = 0.5         # Cramér's V between arm and a setup column: 0.5 is a "large" association (Cohen 1988)
SRM_P = 0.001            # arm-count mismatch alarm level used by A/B-testing platforms (few false alarms)


# ── Loading ──────────────────────────────────────────────────────────────────

def load(path: str) -> list[dict]:
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    s = raw.lstrip()
    if s.startswith("["):
        return json.loads(s)
    if s.startswith("{"):
        return [json.loads(line) for line in s.splitlines() if line.strip()]
    return list(csv.DictReader(io.StringIO(raw)))


def num(v) -> float | None:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def get(row: dict, key: str):
    cur = row
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def parse_filter(spec: str) -> tuple[str, bool, str]:
    m = re.fullmatch(r"(.+?)(!=|=)(.*)", spec, re.S)
    if not m:
        sys.exit(f"--filter takes COL=VALUE or COL!=VALUE, got {spec!r}")
    return m.group(1).strip(), m.group(2) == "=", m.group(3).strip()


def same(v, want: str) -> bool:
    """Equal as text, or as numbers when both are numbers (so 4 matches 4.0); JSON booleans match true/false."""
    if v is None:
        return want == ""
    if isinstance(v, bool):
        return str(v).lower() == want.lower()
    x, y = num(v), num(want)
    return x == y if x is not None and y is not None else str(v).strip() == want


def apply_filters(rows: list[dict], specs: list[str]) -> list[dict]:
    """Rows matching every filter. A misspelt column or value stops here instead of analysing the wrong rows."""
    for spec in specs:
        col, equal, want = parse_filter(spec)
        seen = [get(r, col) for r in rows]
        if all(v is None for v in seen):
            sys.exit(f"--filter {spec!r}: no column {col!r} in the rows left to filter")
        kept = [r for r, v in zip(rows, seen) if same(v, want) == equal]
        if not kept:
            vals = sorted({str(v) for v in seen})
            sys.exit(f"--filter {spec!r}: no rows match; {col!r} holds {', '.join(vals[:10])}"
                     + (", ..." if len(vals) > 10 else ""))
        rows = kept
    return rows


class Data:
    """Per arm: {unit: [values]}, plus per-arm counts of rows that had no usable value."""

    def __init__(self, rows, col, by, a, b, unit, log):
        self.arms = [a, b] if by else ["all"]
        self.units: dict[str, dict[str, list[float]]] = {g: {} for g in self.arms}
        self.failed = {g: 0 for g in self.arms}
        self.rows = {g: 0 for g in self.arms}
        self.rows_raw = rows
        self.by, self.unit = by, unit
        nonpos = 0
        for i, r in enumerate(rows):
            g = str(get(r, by)) if by else "all"
            if g not in self.units:
                continue
            self.rows[g] += 1
            x = num(get(r, col))
            if x is not None and log:
                if x <= 0:
                    nonpos += 1
                    x = None
                else:
                    x = math.log(x)
            if x is None:
                self.failed[g] += 1
                continue
            u = str(get(r, unit)) if unit else f"row{i}"
            self.units[g].setdefault(u, []).append(x)
        if nonpos:
            print(f"note: {nonpos} values <= 0 can't be logged; counted as failures", file=sys.stderr)
        for g in self.arms:
            if not self.units[g]:
                sys.exit(f"no usable values in column {col!r}" + (f" for {by} = {g!r}" if by else ""))

    def unit_means(self, g: str) -> dict[str, float]:
        return {u: float(np.mean(v)) for u, v in self.units[g].items()}


# ── Arm checks: failures, unit counts, confounded columns ────────────────────

def arm_checks(d: Data, expect: str | None, paired: bool) -> list[str]:
    out = []
    if len(d.arms) == 1 and d.failed["all"]:
        out.append(f"FAILURES: {d.failed['all']} of {d.rows['all']} rows had no usable value. They are excluded from "
                   f"the estimate; report them.")
    if len(d.arms) == 2:
        a, b = d.arms
        fa, fb = d.failed[a], d.failed[b]
        if fa or fb:
            p = st.fisher_exact([[fa, d.rows[a] - fa], [fb, d.rows[b] - fb]])[1]
            out.append(f"FAILURES: {a}: {fa} of {d.rows[a]} rows, {b}: {fb} of {d.rows[b]} rows had no usable value "
                       f"(Fisher p={p:.2g}). They are excluded from the estimate; report them, and if they differ by "
                       f"arm, the comparison is biased toward the arm that failed more on hard cases.")
        if expect:
            try:
                ra, rb = (float(x) for x in expect.split(":"))
            except ValueError:
                sys.exit("--expect takes a ratio like 1:1")
            na, nb = len(d.units[a]), len(d.units[b])
            tot = na + nb
            p = st.chisquare([na, nb], [tot * ra / (ra + rb), tot * rb / (ra + rb)])[1]
            if p < SRM_P:
                out.append(f"ARM COUNT MISMATCH: {na} vs {nb} units, expected {expect} (chi-square p={p:.2g}). Find why "
                           f"before trusting the comparison: lost runs, filters or crashes in one arm.")
        # Setup columns (host, date, batch) that line up with the arm, completely or mostly.
        keys = set()
        for r in d.rows_raw[:1]:
            keys = {k for k in r if k not in (d.by, d.unit)}
        for k in sorted(keys):
            ca, cb = {}, {}
            for r in d.rows_raw:
                g = str(get(r, d.by))
                if g in (a, b):
                    tgt = ca if g == a else cb
                    v = str(get(r, k))
                    tgt[v] = tgt.get(v, 0) + 1
            vals = sorted(set(ca) | set(cb))
            if not (1 < len(vals) <= 20) or all(num(x) is not None for x in vals):
                continue
            shared = [v for v in vals if v in ca and v in cb]
            if not shared:
                out.append(f"CONFOUNDED: column {k!r} takes different values in each arm ({', '.join(sorted(ca))[:40]} vs "
                           f"{', '.join(sorted(cb))[:40]}). Any difference may come from {k!r}, not the arms. "
                           f"Run both arms on each {k} (paired or interleaved), or don't compare.")
                continue
            table = np.array([[ca.get(v, 0) for v in vals], [cb.get(v, 0) for v in vals]])
            chi2 = st.chi2_contingency(table, correction=False)[0]
            v_ = math.sqrt(chi2 / table.sum())
            if v_ > CONFOUND_V:
                out.append(f"PARTLY CONFOUNDED: column {k!r} is unevenly split between arms (Cramér's V {v_:.2f}; "
                           + "; ".join(f"{x}: {ca.get(x, 0)} vs {cb.get(x, 0)}" for x in vals)[:160]
                           + f"). The pooled difference mixes {k!r} with the arms. Compare within the {k} values both "
                           f"arms share ({', '.join(shared)[:60]}), or pair by {k}; rerun balanced to settle it.")
    return out


# ── Means (t intervals), optionally on logs ─────────────────────────────────

def t_interval(est, se, df, level):
    q = st.t.ppf(1 - (1 - level) / 2, df)
    return est - q * se, est + q * se


def prob_superiority(xa: np.ndarray, xb: np.ndarray, paired: bool, rng) -> tuple[float, tuple[float, float]]:
    """P(B > A) for a random unit (ties count half), with a 95% interval."""
    if paired:
        d = xb - xa
        k = float(np.sum(d > 0) + 0.5 * np.sum(d == 0))
        n = len(d)
        return k / n, tuple(st.beta.ppf([0.025, 0.975], k + 0.5, n - k + 0.5))
    def auc(x, y):
        return st.mannwhitneyu(y, x).statistic / (len(x) * len(y))
    est = auc(xa, xb)
    bs = [auc(xa[rng.integers(0, len(xa), len(xa))], xb[rng.integers(0, len(xb), len(xb))]) for _ in range(2000)]
    return est, (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))


def t_test(est, se, df) -> dict:
    """Intervals, p against zero and detection floor for an estimate with a t distribution."""
    return dict(est=est, se=se, df=df, ci95=t_interval(est, se, df, .95), ci90=t_interval(est, se, df, .90),
                p=float(2 * st.t.sf(abs(est / se), df)) if se > 0 else float(est == 0),
                floor=(st.t.ppf(.975, df) + st.t.ppf(POWER, df)) * se)


def ci_means(a: argparse.Namespace, d: Data, rng) -> dict:
    res: dict = {"method": "t on unit means" + (" of logs" if a.log else "")}
    if len(d.arms) == 1:
        x = np.array(list(d.unit_means("all").values()))
        n = len(x)
        if n < 2:
            sys.exit("need at least 2 units")
        est, se, df = x.mean(), x.std(ddof=1) / math.sqrt(n), n - 1
        res.update(n=[n], **t_test(est, se, df))
        return res
    A, B = d.arms
    ma, mb = d.unit_means(A), d.unit_means(B)
    if a.pair:
        keys = sorted(set(ma) & set(mb))
        lost = len(ma) + len(mb) - 2 * len(keys)
        if len(keys) < 2:
            sys.exit("--pair: fewer than 2 unit keys appear in both arms")
        xa = np.array([ma[k] for k in keys])
        xb = np.array([mb[k] for k in keys])
        diff = xb - xa
        n = len(keys)
        est, se, df = diff.mean(), diff.std(ddof=1) / math.sqrt(n), n - 1
        res.update(n=[n, n], lost_unpaired=lost, corr=float(np.corrcoef(xa, xb)[0, 1]) if n > 2 else None)
    else:
        xa, xb = np.array(list(ma.values())), np.array(list(mb.values()))
        na, nb = len(xa), len(xb)
        if min(na, nb) < 2:
            sys.exit("need at least 2 units per arm")
        va, vb = xa.var(ddof=1) / na, xb.var(ddof=1) / nb
        est, se = xb.mean() - xa.mean(), math.sqrt(va + vb)
        df = (va + vb) ** 2 / (va ** 2 / (na - 1) + vb ** 2 / (nb - 1)) if (va + vb) > 0 else na + nb - 2
        res.update(n=[na, nb])
    res.update(**t_test(est, se, df), a_level=float(xa.mean()), b_level=float(xb.mean()))
    res["p_b_beats_a"], res["p_b_beats_a_ci"] = prob_superiority(xa, xb, bool(a.pair), rng)
    return res


# ── Medians and percentiles (bootstrap over units) ───────────────────────────

def stat_fn(name: str):
    if name == "median":
        return np.median
    if name.startswith("p") and name[1:].replace(".", "", 1).isdigit():
        q = float(name[1:])
        return lambda v: np.percentile(v, q)
    sys.exit(f"unknown --stat {name!r}: use mean, median or pNN (p90, p99)")


def ci_boot(a: argparse.Namespace, d: Data, rng) -> dict:
    stat = stat_fn(a.stat)
    paired = bool(a.pair)
    if len(d.arms) == 1:
        keys = [sorted(d.units["all"])]
        groups = [d.units["all"]]
    else:
        ga, gb = d.units[d.arms[0]], d.units[d.arms[1]]
        if paired:
            common = sorted(set(ga) & set(gb))
            keys = [common, common]
        else:
            keys = [sorted(ga), sorted(gb)]
        groups = [ga, gb]
    vals = [[np.asarray(g[k]) for k in ks] for g, ks in zip(groups, keys)]

    def values(gi, idx):
        return np.concatenate([vals[gi][i] for i in idx])

    def eff(idxs):
        if len(groups) == 1:
            return float(stat(values(0, idxs[0])))
        return float(stat(values(1, idxs[1])) - stat(values(0, idxs[0])))

    n = [len(k) for k in keys]
    full = [np.arange(k) for k in n]
    theta = eff(full)
    boot = []
    for _ in range(a.boot):
        if paired:
            idx = rng.integers(0, n[0], n[0])
            boot.append(eff([idx, idx]))
        else:
            boot.append(eff([rng.integers(0, k, k) for k in n]))
    boot = np.array(boot)
    # BCa with jackknife acceleration over units
    jack = []
    if paired:
        for j in range(n[0]):
            idx = np.delete(full[0], j)
            jack.append(eff([idx, idx]))
    else:
        for gi in range(len(n)):
            for j in range(n[gi]):
                idxs = [f.copy() for f in full]
                idxs[gi] = np.delete(idxs[gi], j)
                jack.append(eff(idxs))
    jack = np.array(jack)
    z0 = st.norm.ppf(np.clip(np.mean(boot < theta) + 0.5 * np.mean(boot == theta), 1e-6, 1 - 1e-6))
    dj = jack.mean() - jack
    den = 6 * (np.sum(dj ** 2) ** 1.5)
    acc = np.sum(dj ** 3) / den if den > 0 else 0.0

    def bca(level):
        out = []
        for q in ((1 - level) / 2, 1 - (1 - level) / 2):
            zq = st.norm.ppf(q)
            out.append(float(np.percentile(boot, 100 * st.norm.cdf(z0 + (z0 + zq) / (1 - acc * (z0 + zq))))))
        return tuple(out)

    se = float(boot.std(ddof=1))
    res = {"method": f"BCa bootstrap of {a.stat} over units", "n": n, "est": theta, "se": se,
           "ci95": bca(.95), "ci90": bca(.90)}
    null_side = np.mean(boot <= 0) if theta > 0 else np.mean(boot >= 0)
    res.update(p=float(min(1, 2 * max(null_side, 1 / len(boot)))), floor=(1.96 + st.norm.ppf(POWER)) * se)
    if len(groups) == 2:
        res.update(a_level=float(stat(values(0, full[0]))), b_level=float(stat(values(1, full[1]))))
    return res


# ── Result line and record ───────────────────────────────────────────────────

TIERS = ("smoke", "exploratory", "go-no-go", "confirmatory")
SMALL = "detected, smaller than the margin"
UNSHOWN = "detected, margin not shown"
HIGHER, LOWER = "detected, beyond the margin (higher)", "detected, beyond the margin (lower)"


def judge(ci95, ci90, lo: float | None = None, hi: float | None = None) -> str:
    """The verdict from the intervals; lo and hi are the margin's bounds, when there is one."""
    detected = not (ci95[0] <= 0 <= ci95[1])
    if lo is None or hi is None:
        return "detected (size not tested)" if detected else "not detected (absence not shown)"
    inside = lo < ci90[0] and ci90[1] < hi
    if detected:
        # "Detected" alone only means "not zero", so say whether the margin was reached, and in which direction.
        return SMALL if inside else HIGHER if ci95[0] >= hi else LOWER if ci95[1] <= lo else UNSHOWN
    return "equivalent" if inside else "inconclusive"


def result_line(a, effect: str, n: str, floor: str, verdict: str, failures: str) -> str:
    """One line that keeps the qualifiers a summary would drop."""
    claim = a.claim or "<claim: give --claim>"
    tier = a.tier or "<tier: give --tier>"
    run = a.run or "<run: give --run>"
    return (f"{claim}: {effect}; {tier}; N = {n}; floor ≈ {floor}; {verdict}"
            + (f"; {failures}" if failures else "") + f"; {run}")


def write_record(a, kind: str, line: str, fields: dict) -> None:
    if not a.record:
        return
    import datetime
    entry = {"time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "kind": kind,
             "claim": a.claim, "tier": a.tier, "run": a.run, "line": line,
             "command": " ".join(sys.argv), **fields}
    with open(a.record, "a") as f:
        f.write(json.dumps(entry, default=float) + "\n")


def data_key(e: dict) -> str:
    """The data an entry analysed: its file and, when it took only some rows, which ones."""
    return " ".join([str(e.get("file") or e.get("run")), *(e.get("filter") or [])])


def cmd_looks(a: argparse.Namespace) -> int:
    entries = [json.loads(x) for x in open(a.record) if x.strip()]
    if a.claim:
        entries = [e for e in entries if e.get("claim") == a.claim]
    if not entries:
        print("no analyses recorded" + (f" for claim {a.claim!r}" if a.claim else ""))
        return 0
    claims: dict = {}
    for e in entries:
        claims.setdefault(e.get("claim") or "<no claim>", []).append(e)
    for claim, entries_ in claims.items():
        # A correction re-reads p-values already recorded: shown, but not another look at the data.
        adjusted = [e for e in entries_ if e.get("kind") == "adjust"]
        es = [e for e in entries_ if e.get("kind") != "adjust"]
        if not es:
            print(f"{claim}: no analyses, {len(adjusted)} correction(s)")
            for e in adjusted:
                print(f"  {e['time']}  {e['line']}")
            continue
        metrics = sorted({f"{e.get('col') or e.get('kind')}/{e.get('stat') or '-'}" for e in es})
        files = sorted({data_key(e) if e.get("file") else "-" for e in es})
        tiers = sorted({str(e.get("tier")) for e in es})
        per_file: dict = {}
        for e in es:  # the same data analysed twice shouldn't count its failures twice
            per_file[data_key(e)] = int(e.get("failed_total") or 0)
        fails = sum(per_file.values())
        print(f"{claim}: {len(es)} analyses, {len(metrics)} metric(s), {len(files)} data set(s), "
              f"tier(s) {', '.join(tiers)}, {es[0]['time']} to {es[-1]['time']}")
        for e in entries_:
            print(f"  {e['time']}  {e['line']}")
        if fails:
            print(f"  failed or missing rows in the data analysed: {fails}; report them with the result")
        strict = [e for e in es if e.get("tier") in ("go-no-go", "confirmatory")]
        if len(strict) > 1:
            print(f"  WARNING: analysed {len(strict)} times at go/no-go or confirmatory tier. If these were checks on "
                  f"growing data, stopping at a good one inflates false positives (rule 7); report every look, and "
                  f"use the analysis fixed in advance.")
        ps = [e["p"] for e in es if e.get("p") is not None]
        if len(metrics) > 1 or len(files) > 1:
            print(f"  {len(es)} comparisons for one claim: adjust (`stats.py adjust {' '.join(f'{x:.3g}' for x in ps)}`) "
                  f"or label the result exploratory")
    return 0


# ── ci ───────────────────────────────────────────────────────────────────────

def show(x: float, log: bool, effect: bool = False) -> str:
    if not math.isfinite(x):
        return "nan"
    if log and effect:
        return f"{math.exp(x):.4g}x"
    if log:
        return f"{math.exp(x):.4g}"
    return f"{x:.4g}" if abs(x) >= 1e-3 or x == 0 else f"{x:.3e}"


def cmd_ci(a: argparse.Namespace) -> int:
    if a.pair and a.cluster:
        sys.exit("use --pair or --cluster, not both (--pair already averages several rows per unit)")
    if a.by and not (a.a and a.b):
        sys.exit("--by needs --a and --b")
    if not a.by and (a.a or a.b or a.expect):
        sys.exit("--a, --b and --expect compare two arms: name the arm column with --by")
    if a.log and a.stat != "mean":
        sys.exit("--log analyses means of logs (geometric means); use it with the default --stat mean")
    d = Data(apply_filters(load(a.file), a.filter), a.col, a.by, a.a, a.b, a.pair or a.cluster, a.log)
    rng = np.random.default_rng(a.seed)
    res = ci_means(a, d, rng) if a.stat == "mean" else ci_boot(a, d, rng)
    checks = arm_checks(d, a.expect, bool(a.pair))
    two = len(d.arms) == 2
    # One column is described, unless something asks for a claim from it: then it is tested against no effect.
    tested = two or a.margin is not None or any((a.claim, a.tier, a.run, a.record))
    if tested:
        L = a.log
        bounds = () if a.margin is None else (math.log(1 - a.margin), math.log(1 + a.margin)) if L else (-a.margin, a.margin)
        verdict = judge(res["ci95"], res["ci90"], *bounds)
        if bounds:
            res["verdict"] = verdict
        unit_name = a.pair or a.cluster or "rows"
        f = res["floor"]
        floor_s = f"±{(math.exp(f) - 1) * 100:.3g}%" if L else f"±{show(f, False)}"
        if two:
            lab = "ratio B/A" if L else f"{a.stat} B - A"
        else:
            lab = f"geometric mean of {a.col} (against 1)" if L else f"{a.stat} {a.col} (against 0)"
        effect = (f"{lab} {show(res['est'], L, True)} [95% CI {show(res['ci95'][0], L, True)}, "
                  f"{show(res['ci95'][1], L, True)}]")
        if two:
            n_s = (f"{res['n'][0]} {unit_name} (paired)" if a.pair else
                   f"{res['n'][0]} + {res['n'][1]} {unit_name} ({'clustered' if a.cluster else 'unpaired'})")
        else:
            n_s = f"{res['n'][0]} {unit_name} (one column)"
        if a.filter:
            n_s += f", only {' and '.join(a.filter)}"
        failed = [d.failed[g] for g in d.arms]
        failures = f"failed {' + '.join(str(x) for x in failed)} rows" if any(failed) else ""
        res["line"] = result_line(a, effect, n_s, floor_s, verdict, failures)
        write_record(a, "ci", res["line"], {"file": a.file, "filter": a.filter, "col": a.col, "stat": a.stat,
                                            "log": a.log, "a": a.a, "b": a.b, "n": res["n"], "p": res.get("p"),
                                            "verdict": verdict, "failed_total": sum(failed)})
    else:
        del res["p"], res["floor"]  # no claim: a p-value against 0 would be noise
    res["checks"] = checks
    if a.json:
        out = dict(res)
        if a.log:
            for k in ("est", "a_level", "b_level"):
                if k in out:
                    out[k] = math.exp(out[k])
            for k in ("ci95", "ci90"):
                if k in out:
                    out[k] = [math.exp(x) for x in out[k]]
            out["scale"] = "ratio of geometric means"
        print(json.dumps(out, indent=1, default=float))
        return 0
    L = a.log
    unit = a.pair or a.cluster or "row"
    if two:
        what = "geometric mean" if L else a.stat
        print(f"{what}({a.col})  A={a.a}: {show(res['a_level'], L)}   B={a.b}: {show(res['b_level'], L)}")
        lab = "ratio B/A" if L else "B - A"
        print(f"effect {lab}: {show(res['est'], L, True)}   95% CI [{show(res['ci95'][0], L, True)}, "
              f"{show(res['ci95'][1], L, True)}]   90% CI [{show(res['ci90'][0], L, True)}, {show(res['ci90'][1], L, True)}]"
              f"   p={res['p']:.3g}")
    else:
        what = "geometric mean" if L else a.stat
        print(f"{what}({a.col}) = {show(res['est'], L)}   95% CI [{show(res['ci95'][0], L)}, {show(res['ci95'][1], L)}]"
              + (f"   90% CI [{show(res['ci90'][0], L)}, {show(res['ci90'][1], L)}]   p={res['p']:.3g} "
                 f"(against {'a ratio of 1' if L else '0'})" if tested else ""))
    ns = " and ".join(str(x) for x in res["n"])
    extra = ""
    if res.get("lost_unpaired"):
        extra = f"; {res['lost_unpaired']} units without a partner dropped"
    if res.get("corr") is not None:
        extra += f"; correlation between arms {res['corr']:.2f}"
    print(f"units: {ns} ({unit}{', paired' if a.pair and two else ''}); {res['method']}{extra}")
    if a.filter:
        print(f"rows: only {' and '.join(a.filter)}")
    if tested:
        f = res["floor"]
        fl = f"±{(math.exp(f) - 1) * 100:.3g}% (ratio)" if L else f"±{show(f, False)}"
        print(f"detection floor (80% power, 5% two-sided): {fl}; effects smaller than this are often missed at this N")
        if "p_b_beats_a" in res:
            lo, hi = res["p_b_beats_a_ci"]
            print(f"P(B > A) for a random {unit}: {res['p_b_beats_a']:.2f} [{lo:.2f}, {hi:.2f}] "
                  f"(lower bound > 0.5: B usually higher; it says nothing about how much)")
        if "verdict" in res:
            v = res["verdict"]
            m = f"{a.margin:g}" + (" (ratio 1±M)" if L else "")
            side = {HIGHER: "above +", LOWER: "below -"}.get(v)
            msg = {UNSHOWN: f"DETECTED, MARGIN NOT SHOWN: there is an effect (the 95% CI excludes no change), but the "
                            f"intervals don't show whether it is larger or smaller than ±{m}.",
                   v if side else "": f"{v.upper()}: the whole 95% CI lies {side}{m}. Check that is the direction "
                                      f"claimed.",
                   SMALL: f"DETECTED, SMALLER THAN THE MARGIN: there is an effect (the 95% CI excludes no change), but "
                          f"the 90% CI lies inside ±{m}: too small to matter by that margin.",
                   "equivalent": f"EQUIVALENT within ±{m}: the 90% CI lies inside it (TOST, 5%).",
                   "inconclusive": f"INCONCLUSIVE: neither a difference nor equivalence within ±{m} is shown. "
                                   f"This design cannot settle it; see the floor, and `size` for the N that would."}[v]
            print("verdict: " + msg)
    for c in checks:
        print(c)
    if tested:
        print("RESULT: " + res["line"])
        if not (a.claim and a.tier and a.run):
            print("note: give --claim, --tier and --run so the RESULT line can be quoted on its own")
    if not two:
        print("note: " + ("tested as one column of per-unit effects, where "
                          + ("1" if L else "0") + " means no effect. To compare two arms, use --by, --a and --b." if tested else
                          "described only. If each value is already a difference (or, with --log, a ratio), --margin or "
                          "--claim tests it against no effect."))
    if two and not a.pair:
        print("note: unpaired. If A and B share units (same inputs, seeds, hosts), --pair KEY is usually far tighter.")
    if a.stat != "mean" and min(res["n"]) < BOOT_SMALL_N:
        print(f"note: bootstrap interval with under {BOOT_SMALL_N} units: expect ~90-94% real coverage, not 95%.")
    if a.stat == "mean" and not L and min(res["n"]) < 30 and two:
        print("note: small N. If values are skewed (latency, costs, ratios), --log is better behaved.")
    return 0


# ── prop ─────────────────────────────────────────────────────────────────────

def wilson(k, n, level=0.95):
    z = st.norm.ppf(1 - (1 - level) / 2)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def jeffreys(k, n, level=0.95):
    a = (1 - level) / 2
    lo = 0.0 if k == 0 else st.beta.ppf(a, k + .5, n - k + .5)
    hi = 1.0 if k == n else st.beta.ppf(1 - a, k + .5, n - k + .5)
    return lo, hi


def newcombe(k1, n1, k2, n2, level=0.95):
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1, level)
    l2, u2 = wilson(k2, n2, level)
    d = p2 - p1
    return d - math.sqrt((p2 - l2) ** 2 + (u1 - p1) ** 2), d + math.sqrt((u2 - p2) ** 2 + (p1 - l1) ** 2)


def parse_frac(s):
    try:
        k, n = (int(x) for x in s.split("/"))
        assert 0 <= k <= n and n > 0
        return k, n
    except Exception:
        sys.exit(f"expected K/N with 0 <= K <= N, got {s!r}")


def cmd_prop(a: argparse.Namespace) -> int:
    fr = [parse_frac(s) for s in a.fractions]
    if len(fr) == 1:
        given = [f"--{o}" for o in ("margin", "claim", "tier", "run", "record") if getattr(a, o) is not None]
        if given:
            sys.exit(f"{', '.join(given)}: prop only describes a single K/N, with no verdict or record. Compare two "
                     f"(K/N K/N), or leave these out")
        k, n = fr[0]
        j, w = jeffreys(k, n), wilson(k, n)
        if a.json:
            print(json.dumps({"p": k / n, "jeffreys95": j, "wilson95": w}))
        else:
            print(f"{k}/{n} = {k / n:.3g}   95% Jeffreys [{j[0]:.3g}, {j[1]:.3g}]   Wilson [{w[0]:.3g}, {w[1]:.3g}]")
        return 0
    if len(fr) != 2:
        sys.exit("prop takes one or two K/N values")
    (k1, n1), (k2, n2) = fr
    rng = np.random.default_rng(0)
    draws = rng.beta(k2 + .5, n2 - k2 + .5, 200_000) - rng.beta(k1 + .5, n1 - k1 + .5, 200_000)
    b95 = tuple(np.percentile(draws, [2.5, 97.5]))
    b90 = tuple(np.percentile(draws, [5, 95]))
    nc = newcombe(k1, n1, k2, n2)
    pbar = (k1 + k2) / (n1 + n2)
    floor = (st.norm.ppf(.975) + st.norm.ppf(POWER)) * math.sqrt(pbar * (1 - pbar) * (1 / n1 + 1 / n2))
    res = {"A": k1 / n1, "B": k2 / n2, "diff": k2 / n2 - k1 / n1, "ci95": b95, "ci90": b90, "newcombe95": nc,
           "p_b_higher": float(np.mean(draws > 0)), "floor80": floor}
    verdict = judge(b95, b90, *(() if a.margin is None else (-a.margin, a.margin)))
    if a.margin is not None:
        res["verdict"] = verdict
    res["line"] = result_line(a, f"B - A {res['diff']:+.3g} [95% CI {b95[0]:+.3g}, {b95[1]:+.3g}]",
                              f"{n1} + {n2} items (independent)", f"±{floor:.3g}", verdict, "")
    write_record(a, "prop", res["line"], {"a": f"{k1}/{n1}", "b": f"{k2}/{n2}", "n": [n1, n2], "verdict": verdict})
    if a.json:
        print(json.dumps(res, indent=1, default=float))
        return 0
    print(f"A {k1}/{n1} = {k1 / n1:.3g}   B {k2}/{n2} = {k2 / n2:.3g}")
    print(f"B - A = {res['diff']:+.3g}   95% [{b95[0]:+.3g}, {b95[1]:+.3g}]   90% [{b90[0]:+.3g}, {b90[1]:+.3g}]  "
          f"(Beta posteriors, Jeffreys priors; Newcombe 95% [{nc[0]:+.3g}, {nc[1]:+.3g}])")
    print(f"P(B's rate > A's rate) = {res['p_b_higher']:.2f}   detection floor (80% power): about ±{floor:.3g}")
    if "verdict" in res:
        print(f"verdict: {res['verdict'].upper()} (margin ±{a.margin:g})")
    print("RESULT: " + res["line"])
    print("note: assumes A and B were scored on different, independent items. Same items for both: "
          "use per-item 0/1 scores with `ci --pair item`, which is much tighter.")
    return 0


# ── size ─────────────────────────────────────────────────────────────────────

def _z(p, df=None):
    return st.t.ppf(p, df) if df else st.norm.ppf(p)


def n_for_means(sd, delta, paired, equiv, alpha, power):
    k = 1 if paired else 2
    n = 2.0
    for _ in range(60):
        df = max((n - 1) if paired else (2 * n - 2), 1)
        z = (_z(1 - alpha, df) + _z(1 - (1 - power) / 2, df)) if equiv else (_z(1 - alpha / 2, df) + _z(power, df))
        new = max(k * (z * sd / delta) ** 2, 2.0)
        if abs(new - n) < 0.01:
            break
        n = new
    return math.ceil(n)


def floor_for_means(sd, n, paired, equiv, alpha, power):
    k = 1 if paired else 2
    df = max((n - 1) if paired else (2 * n - 2), 1)
    z = (_z(1 - alpha, df) + _z(1 - (1 - power) / 2, df)) if equiv else (_z(1 - alpha / 2, df) + _z(power, df))
    return z * sd * math.sqrt(k / n)


def n_for_props(p, delta, alpha, power):
    p1, p2 = p, min(max(p + delta, 1e-9), 1 - 1e-9)
    pb = (p1 + p2) / 2
    za, zb = st.norm.ppf(1 - alpha / 2), st.norm.ppf(power)
    return math.ceil((za * math.sqrt(2 * pb * (1 - pb)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / delta ** 2)


def sd_from_pilot(a) -> tuple[float, int, int, str]:
    """The pilot's SD, its degrees of freedom, the units it came from, and a label."""
    d = Data(load(a.file), a.col, a.by, a.a, a.b, a.pair, a.log)
    if a.by and a.pair:
        ma, mb = d.unit_means(a.a), d.unit_means(a.b)
        keys = sorted(set(ma) & set(mb))
        diffs = np.array([mb[k] - ma[k] for k in keys])
        if len(diffs) < 3:
            sys.exit("pilot: fewer than 3 paired units")
        return float(diffs.std(ddof=1)), len(diffs) - 1, len(diffs), f"SD of paired differences{' of logs' if a.log else ''}"
    if a.by:
        xa = np.array(list(d.unit_means(a.a).values()))
        xb = np.array(list(d.unit_means(a.b).values()))
        sp = math.sqrt(((len(xa) - 1) * xa.var(ddof=1) + (len(xb) - 1) * xb.var(ddof=1)) / (len(xa) + len(xb) - 2))
        return sp, len(xa) + len(xb) - 2, len(xa) + len(xb), f"pooled SD{' of logs' if a.log else ''} over {len(xa)} + {len(xb)} units"
    x = np.array(list(d.unit_means("all").values()))
    return float(x.std(ddof=1)), len(x) - 1, len(x), f"SD{' of logs' if a.log else ''} over {len(x)} units"


def cmd_size(a: argparse.Namespace) -> int:
    if (a.delta is None) == (a.n is None):
        sys.exit("give --delta (to get N) or --n (to get the detection floor)")
    infl = 1 / (1 - a.fail) if a.fail else 1.0
    if a.p is not None:
        if a.equiv or a.paired:
            sys.exit("--p covers an unpaired difference of two proportions; for paired 0/1 scores use a pilot FILE")
        if a.delta is not None:
            print(f"proportions, baseline {a.p:g} (alpha {a.alpha:g}, power {a.power:g}); items per arm:")
            for m in (0.5, 0.75, 1, 1.5, 2):
                dd = a.delta * m
                print(f"  change {dd:+.3g}{'  <- target' if m == 1 else ''}: {math.ceil(n_for_props(a.p, dd, a.alpha, a.power) * infl)}")
        else:
            lo, hi = 1e-6, (1 - a.p if a.p < .5 else a.p) - 1e-6
            for _ in range(100):
                mid = (lo + hi) / 2
                if n_for_props(a.p, mid if a.p < .5 else -mid, a.alpha, a.power) > a.n:
                    lo = mid
                else:
                    hi = mid
            print(f"proportions, baseline {a.p:g}, {a.n} items per arm: smallest reliably detected change ≈ ±{hi:.3g}")
        return 0
    if a.sd is not None:
        sd, dof, units, src = a.sd, None, None, "given SD"
    elif a.file:
        if not a.col:
            sys.exit("size FILE needs --col")
        sd, dof, units, src = sd_from_pilot(a)
        a.paired = a.paired or bool(a.pair)
    else:
        sys.exit("give --sd, --p, or a pilot FILE with --col")
    # Upper confidence limit on the SD: pilots usually underestimate it (Browne 1995).
    sd_ucl = sd * math.sqrt(dof / st.chi2.ppf(1 - a.ucl, dof)) if dof and dof >= 2 else None
    unit = "pairs" if a.paired else "units per arm"
    goal = "show equivalence within ±delta (TOST)" if a.equiv else "detect a change of delta"
    delta = math.log(1 + a.delta) if (a.log and a.delta is not None) else a.delta
    print(f"{src}: {sd:.4g}" + (f"   {int(a.ucl * 100)}% upper limit: {sd_ucl:.4g} (from {units} pilot units)"
                                 if sd_ucl else ""))
    plan_sd = sd_ucl or sd
    if a.delta is not None:
        print(f"to {goal}, {unit} needed (alpha {a.alpha:g}, power {a.power:g}"
              f"{f', +{a.fail:.0%} failures' if a.fail else ''}):")
        for m in (0.5, 0.75, 1, 1.5, 2):
            dd = (math.log(1 + a.delta * m) if a.log else delta * m)
            n_pt = math.ceil(n_for_means(sd, dd, a.paired, a.equiv, a.alpha, a.power) * infl)
            n_ucl = math.ceil(n_for_means(plan_sd, dd, a.paired, a.equiv, a.alpha, a.power) * infl)
            lab = f"{a.delta * m * 100:.3g}%" if a.log else f"{a.delta * m:.4g}"
            print(f"  delta {lab}{'  <- target' if m == 1 else ''}: {n_ucl}" + (f"   (pilot SD as is: {n_pt})" if sd_ucl else ""))
        if sd_ucl:
            print("  plan on the upper-limit column: a pilot's SD is usually too small, and the point SD gives an "
                  "underpowered study about half the time.")
    else:
        f = floor_for_means(plan_sd, a.n, a.paired, a.equiv, a.alpha, a.power)
        fs = f"{(math.exp(f) - 1) * 100:.3g}% (ratio)" if a.log else f"{f:.4g}"
        print(f"with {a.n} {unit}: smallest effect reliably {'shown equivalent' if a.equiv else 'detected'} ≈ ±{fs}"
              + (" (using the upper-limit SD)" if sd_ucl else ""))
    if a.file and a.by and not a.paired:
        print("note: unpaired. If the real run will pair units, re-run with --pair KEY: paired designs often need far fewer.")
    return 0


# ── timing ───────────────────────────────────────────────────────────────────

def mser5(x: np.ndarray) -> int:
    """MSER-5 (White 1997; White, Cobb and Spratt 2000): the warmup cut that minimises the standard error of the remaining batch means."""
    m = len(x) // 5
    if m < 4:
        return 0
    b = x[: m * 5].reshape(m, 5).mean(axis=1)
    best, best_d = math.inf, 0
    for dcut in range(0, m // 2 + 1):
        r = b[dcut:]
        v = np.sum((r - r.mean()) ** 2) / len(r) ** 2
        if v < best:
            best, best_d = v, dcut
    return best_d * 5


def block_boot_ci(x, fn, B, rng, block):
    n = len(x)
    nb = math.ceil(n / block)
    out = np.empty(B)
    for i in range(B):
        s = rng.integers(0, n - block + 1, nb)
        out[i] = fn(x[(s[:, None] + np.arange(block)[None, :]).ravel()[:n]])
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def cmd_timing(a: argparse.Namespace) -> int:
    rows = load(a.file)
    vals = [num(get(r, a.col)) for r in rows]
    failed = sum(v is None for v in vals)
    x = np.array([v for v in vals if v is not None], float)
    if len(x) < 10:
        sys.exit(f"timing: need at least 10 values in {a.col!r}, found {len(x)}")
    cut = mser5(x) if a.warmup == "auto" else int(a.warmup)
    y = x[cut:]
    n = len(y)
    rng = np.random.default_rng(a.seed)
    rho, rho_p = st.spearmanr(np.arange(n), y)
    h = n // 2
    first, second = float(np.median(y[:h])), float(np.median(y[h:]))
    ac1 = float(np.corrcoef(y[:-1], y[1:])[0, 1]) if n > 3 else 0.0
    q1, q3 = np.percentile(y, [25, 75])
    iqr = q3 - q1
    hi_o = int(np.sum(y > q3 + OUTLIER_IQR * iqr))
    lo_o = int(np.sum(y < q1 - OUTLIER_IQR * iqr))
    block = max(1, round(n ** (1 / 3))) if ac1 > AUTOCORR_FLAG else 1
    res = {"n_total": len(x), "failed": failed, "warmup_dropped": cut, "n": n, "median": float(np.median(y)),
           "mean": float(y.mean()), "p90": float(np.percentile(y, 90)), "p99": float(np.percentile(y, 99)),
           "cv": float(y.std(ddof=1) / y.mean()) if y.mean() else float("nan"), "lag1": ac1,
           "trend_rho": float(rho), "trend_p": float(rho_p), "half_medians": [first, second],
           "outliers": [hi_o, lo_o], "block": block}
    for name, fn in (("median", np.median), ("p90", lambda v: np.percentile(v, 90)), ("p99", lambda v: np.percentile(v, 99))):
        res[f"{name}_ci95"] = block_boot_ci(y, fn, a.boot, rng, block)
    if a.json:
        print(json.dumps(res, indent=1))
        return 0
    print(f"{len(x)} values ({failed} failed or missing); warmup dropped: {cut} "
          f"({'MSER-5' if a.warmup == 'auto' else 'given'}); analysed: {n}")
    for name in ("median", "p90", "p99"):
        lo, hi = res[f"{name}_ci95"]
        print(f"  {name:6} {show(res[name], False)}   95% CI [{show(lo, False)}, {show(hi, False)}]")
    print(f"  mean   {show(res['mean'], False)}   CV {res['cv']:.3g}")
    warn = []
    drift = rho_p < 0.01 and abs(first - second) / max(abs(first), 1e-12) > 0.01
    if failed:
        warn.append(f"FAILURES: {failed} runs had no value. Report them; a comparison that drops them favours the arm "
                    f"that fails on hard cases.")
    if drift:
        warn.append(f"DRIFT: values trend over time (Spearman {rho:+.2f}, p={rho_p:.2g}; half medians {show(first, False)} → "
                    f"{show(second, False)}). Not steady: interleave arms, or find the cause (clocks, thermals, caches, load).")
    if ac1 > AUTOCORR_FLAG:
        warn.append(f"AUTOCORRELATED: lag-1 r = {ac1:.2f}. Consecutive values aren't independent; CIs use a block bootstrap "
                    f"(block {block}). Compare arms across processes or runs, not iterations.")
    if hi_o or lo_o:
        warn.append(f"OUTLIERS: {hi_o} high, {lo_o} low (beyond {OUTLIER_IQR:g}×IQR). Kept. Report them; look at when they occur.")
    if cut > len(x) * 0.3:
        warn.append(f"LONG WARMUP: {cut} of {len(x)} values dropped; check the series by eye."
                    + (" With drift present the automatic cut overshoots: set --warmup by eye." if drift else ""))
    if n < 30:
        warn.append("SHORT: fewer than 30 steady-state values; p99 is barely estimable.")
    for w in warn:
        print("  " + w)
    if not warn:
        print("  steady: no drift, autocorrelation, outliers or failures flagged")
    return 0


# ── adjust ───────────────────────────────────────────────────────────────────

def cmd_adjust(a: argparse.Namespace) -> int:
    p = np.array(a.p, float)
    m = len(p)
    if a.labels and len(a.labels) != m:
        sys.exit(f"--labels: {len(a.labels)} names for {m} p-values")
    if a.record and not a.labels:
        sys.exit("--record needs --labels, one name per p-value: the record must say which comparison each belongs to")
    labels = a.labels or [""] * m
    order = np.argsort(p)
    adj = np.empty(m)
    if a.method == "holm":
        run = 0.0
        for rank, i in enumerate(order):
            run = max(run, min(1.0, (m - rank) * p[i]))
            adj[i] = run
    else:
        run = 1.0
        for rank in range(m - 1, -1, -1):
            i = order[rank]
            run = min(run, p[i] * m / (rank + 1))
            adj[i] = min(run, 1.0)
    print(f"{'Holm (family-wise)' if a.method == 'holm' else 'Benjamini-Hochberg (false discovery rate)'}, {m} comparisons:")
    for name, raw, x in zip(labels, p, adj):
        print(f"  p={raw:.4g}  adjusted={x:.4g}  {'*' if x < a.alpha else ' '}  {name}".rstrip())
    if a.labels:
        each = ", ".join(f"{name} p={raw:.3g} adjusted {x:.3g}{' *' if x < a.alpha else ''}"
                         for name, raw, x in zip(labels, p, adj))
        line = (f"{a.claim or '<claim: give --claim>'}: {'Holm' if a.method == 'holm' else 'Benjamini-Hochberg'} over "
                f"{m} comparisons (* below {a.alpha:g}): {each}; {a.tier or '<tier: give --tier>'}; "
                f"{a.run or '<run: give --run>'}")
        write_record(a, "adjust", line, {"method": a.method, "alpha": a.alpha, "comparisons": [
            {"label": name, "p": raw, "adjusted": x} for name, raw, x in zip(labels, p, adj)]})
        print("RESULT: " + line)
    return 0


# ── CLI ──────────────────────────────────────────────────────────────────────

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("ci", help="estimate or effect with interval, floor, P(B>A), checks, equivalence verdict")
    c.add_argument("file")
    c.add_argument("--col", required=True, help="numeric column (dotted for nested JSON)")
    c.add_argument("--by", help="column holding the arm label; without it, ci analyses one column")
    c.add_argument("--a", help="baseline arm value")
    c.add_argument("--b", help="comparison arm value")
    c.add_argument("--pair", help="column naming the unit both arms share (input, seed, host); rows per unit are averaged")
    c.add_argument("--cluster", help="column naming clusters in independent arms; rows per cluster are averaged")
    c.add_argument("--log", action="store_true", help="analyse logs; report a ratio of geometric means (timings, speedups)")
    c.add_argument("--stat", default="mean", help="mean (t interval) | median | pNN (bootstrap)")
    c.add_argument("--margin", type=float, help="equivalence margin (with --log: ratio within 1±M)")
    c.add_argument("--expect", help="intended ratio of units between arms, e.g. 1:1, to check for lost units")
    c.add_argument("--filter", action="append", default=[], metavar="COL=VALUE",
                   help="analyse only matching rows (COL!=VALUE to exclude); repeat to require several")
    c.add_argument("--boot", type=int, default=5000)
    c.add_argument("--seed", type=int, default=0)
    c.add_argument("--json", action="store_true")
    c.set_defaults(fn=cmd_ci)

    r = sub.add_parser("prop", help="intervals for K/N; difference of two, with P(B higher)")
    r.add_argument("fractions", nargs="+", metavar="K/N")
    r.add_argument("--margin", type=float)
    r.add_argument("--json", action="store_true")
    r.set_defaults(fn=cmd_prop)

    s = sub.add_parser("size", help="units needed (with a sensitivity range), or the floor a given N reaches")
    s.add_argument("file", nargs="?", help="pilot data, to estimate the spread")
    s.add_argument("--col")
    s.add_argument("--by")
    s.add_argument("--a")
    s.add_argument("--b")
    s.add_argument("--pair")
    s.add_argument("--log", action="store_true", help="pilot on log scale; --delta is a relative change (0.05 = 5%%)")
    s.add_argument("--sd", type=float, help="SD (of paired differences, with --paired)")
    s.add_argument("--p", type=float, help="baseline proportion, for a difference of two proportions")
    s.add_argument("--delta", type=float, help="smallest effect that matters (or the equivalence margin)")
    s.add_argument("--n", type=int, help="units per arm (pairs, with --paired): report the floor instead")
    s.add_argument("--paired", action="store_true")
    s.add_argument("--equiv", action="store_true", help="size for showing equivalence (TOST) when the true effect is 0")
    s.add_argument("--ucl", type=float, default=0.8, help="plan on this upper confidence limit of a pilot SD (default 0.8)")
    s.add_argument("--fail", type=float, help="expected share of runs that fail, to inflate N (0.1 = 10%%)")
    s.add_argument("--alpha", type=float, default=0.05)
    s.add_argument("--power", type=float, default=POWER)
    s.set_defaults(fn=cmd_size)

    t = sub.add_parser("timing", help="warmup, drift, autocorrelation, outliers, failures; median/p90/p99 with CIs")
    t.add_argument("file")
    t.add_argument("--col", required=True)
    t.add_argument("--warmup", default="auto", help="auto (MSER-5) or a number of values to drop")
    t.add_argument("--boot", type=int, default=2000)
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--json", action="store_true")
    t.set_defaults(fn=cmd_timing)

    k = sub.add_parser("looks", help="analyses recorded per claim: how many, which metrics, checks repeated")
    k.add_argument("record")
    k.add_argument("--claim")
    k.set_defaults(fn=cmd_looks)

    d = sub.add_parser("adjust", help="adjust p-values for multiple comparisons")
    d.add_argument("p", nargs="+", type=float)
    d.add_argument("--method", choices=["holm", "bh"], default="holm")
    d.add_argument("--alpha", type=float, default=0.05)
    d.add_argument("--labels", nargs="+", metavar="NAME", help="what each p-value compares, in the same order")
    d.set_defaults(fn=cmd_adjust)

    for sp in (c, r, d):
        sp.add_argument("--claim", help="the claim, as a comparison with a size; goes in the RESULT line")
        sp.add_argument("--tier", choices=TIERS, help="the experiment's tier; goes in the RESULT line")
        sp.add_argument("--run", help="run identifier; goes in the RESULT line")
        sp.add_argument("--record", metavar="FILE", help="append this analysis to a JSON-lines record (see `looks`)")

    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
