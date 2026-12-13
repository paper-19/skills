#!/usr/bin/env python3
"""Lookup, cost planning and checker for GPU jobs on Modal.

Standard library only. Prices come from `modal billing rates --json` (cached a day) or a rates
file you keep; nothing here hardcodes a price. Run:
  python3 <skill-dir>/scripts/modal_lookup.py <command> [args]
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
import os
from collections import defaultdict
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

sys.dont_write_bytecode = True  # importing ledger shouldn't leave __pycache__ in the skill
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger  # noqa: E402

HELP = """modal_lookup <command> [args]
  version                     installed modal client and Python; the auth profile in use
  prices [--refresh] [--set GPU=$/s ...] [--show-raw]
                              current per-second rates and where they came from: `modal billing
                              rates --json` (cached a day) or your rates file
                              (--set B200=0.002081 cpu_core=0.0000131 memory_gib=0.00000222)
  gpus [filter]               gpu= strings: VRAM, compute capability, FP8/FP4, $/h, notes
  pick --vram-gb N [--fp8|--fp4] [--count N] [--min-cc X.Y]
                              GPUs that fit, cheapest first (largest first if prices are unknown)
  cost <gpu> <minutes> [--count N] [--region-mult X] [--cpu CORES] [--mem GIB]
       [--runs R --startup-min S]
                              estimate; with --runs/--startup-min, separate runs vs one container
  spend <dir|file>... [--by label|day|gpu|status|commit] [--phases]
                              ledger totals at current rates: runs, failures, hung runs, runs that
                              started but never finished, time, cost, phase shares, wrong-card runs,
                              hosts that differ, runs from uncommitted code
  value <dir|file>... [--label PREFIX] [--work N]
                              cost per unit of work by GPU, from ledger records with throughput
                              (the template's --mode compare): $/h, units/s, cost per unit, startup;
                              with --work, the total for N units and which GPU wins at what size
  budget                      the workspace budget (modal-gpu.json or MODAL_GPU_*): billed spend
                              since its start date, what's left, the ask-first threshold
  running [--probe] [--older-than MIN] [--gpu-limit N] [--container-limit N]
                              apps and containers running now, their age, containers against the
                              limit; with --probe, GPU type and count, utilization samples, cost so
                              far and GPUs in use against the workspace limit (gpu_limit in
                              modal-gpu.json or MODAL_GPU_LIMIT; else the published 10), with idle
                              GPUs and old containers flagged
  check <file.py>...          errors (exit 1) and notes: GPU pinning, timeouts, layer order, pins,
                              Volumes, secrets, downloads on GPU, idle billing, uncapped fan-out,
                              GPU builds, retries, fail-fast check, CPU download step
Rates file: $MODAL_GPU_RATES, default ~/.cache/modal-gpu/rates.json. Workspace settings: modal-gpu.json
in this folder or a parent (gpu_limit, budget_usd, budget_since, ask_above_usd, own_gpus)."""

# Hardware facts, not prices. gpu string -> (VRAM GB for sizing, VRAM shown, compute capability,
# low precision, notes). NVIDIA specs unless Modal states them; unpinned types sized at the
# smallest card they can land on.
GPUS: dict[str, tuple[float, str, str, str, str]] = {
    "T4": (16, "16", "7.5", "fp16", "no bf16"),
    "L4": (24, "24", "8.9", "fp8", "flaky driver init known: retry cuInit in @modal.enter"),
    "A10": (24, "24", "8.6", "bf16", "max 4 per container"),
    "L40S": (48, "48", "8.9", "fp8", ""),
    "A100-40GB": (40, "40", "8.0", "bf16", ""),
    "A100": (40, "40 (may get 80)", "8.0", "bf16", "may be upgraded to 80GB; pin a size to benchmark"),
    "A100-80GB": (80, "80", "8.0", "bf16", ""),
    "RTX-PRO-6000": (96, "96", "12.0", "fp8, fp4", "Blackwell sm_120 (RTX 50 family)"),
    "H100": (80, "80 (may get 141)", "9.0", "fp8", "may run on H200, billed as H100: use H100! to benchmark"),
    "H100!": (80, "80", "9.0", "fp8", "pinned H100, SXM"),
    "H200": (141, "141", "9.0", "fp8", "HBM3e 4.8 TB/s"),
    "B200": (180, "180", "10.0", "fp8, fp4", "native NVFP4/MXFP8; few precompiled kernels for Blackwell"),
    "B200+": (180, "180 or 288", "10.0 / 10.3", "fp8, fp4", "B200 or B300, billed as B200; B300 needs CUDA >= 13.1"),
    "B300": (288, "288", "10.3", "fp8, fp4", "needs CUDA >= 13.1 in the image"),
}
UNPINNED = {"A100", "H100", "B200+"}
# Workspace concurrency on the Starter plan (Team: 50 GPUs), as published on modal.com/pricing, December 2026.
# Neither the CLI nor the API reports a workspace's limits, and the real one can be lower (5 GPUs measured on a
# Starter-credit workspace): measure with assets/concurrency_probe.py and set gpu_limit in modal-gpu.json.
STARTER_GPU_LIMIT = 10
STARTER_CONTAINER_LIMIT = 250
MAX_COUNT = {"A10": 4}


def load_rates(refresh: bool = False, quiet: bool = False) -> dict[str, float]:
    r, info = ledger.rates(refresh=refresh)
    if not quiet:
        if info.get("warning"):
            print(f"warning: {info['warning']}", file=sys.stderr)
        elif info.get("source"):
            print(f"(rates: {info['source']}, {info.get('age_days', '?')} days old)", file=sys.stderr)
    return r


def per_hour(r: dict[str, float], gpu: str) -> float | None:
    v = ledger.gpu_rate(r, gpu)
    return v * 3600 if v is not None else None


def money(v: float | None, width: int = 0) -> str:
    s = "?" if v is None else f"${v:.2f}"
    return f"{s:>{width}}" if width else s


def fmt_s(s: float) -> str:
    return f"{s / 3600:.2f} h" if s >= 3600 else f"{s / 60:.1f} min" if s >= 60 else f"{s:.0f} s"


# ---------- version / prices / gpus / pick ----------

def cmd_version(_a) -> None:
    try:
        v = metadata.version("modal")
    except metadata.PackageNotFoundError:
        v = "(not installed: pip install modal)"
    print(f"{'modal':10} {v}")
    print(f"{'python':10} {sys.version.split()[0]}  (modal 1.7 supports 3.11-3.15 locally)")
    if shutil.which("modal"):
        r = subprocess.run(["modal", "profile", "current"], capture_output=True, text=True)
        print(f"{'profile':10} {(r.stdout or r.stderr).strip() or '(none: run modal setup)'}")


def cmd_prices(a) -> None:
    if a.set:
        pairs = {}
        for item in a.set:
            k, _, v = item.partition("=")
            if k not in GPUS and k not in ("cpu_core", "memory_gib"):
                sys.exit(f"unknown resource {k!r}: a gpu= string, cpu_core or memory_gib")
            pairs[ledger.BILLED_AS.get(k, k)] = float(v)
        ledger.set_rates(pairs)
        print(f"saved {len(pairs)} rate(s) to {ledger.RATES_FILE}")
    r, info = ledger.rates(refresh=a.refresh)
    print(f"file     {ledger.RATES_FILE}")
    print(f"source   {info.get('source') or '(none)'}")
    if info.get("as_of"):
        print(f"as of    {info['as_of']} ({info.get('age_days')} days)")
    if info.get("live_error"):
        print(f"live     {info['live_error']}")
    if info.get("warning"):
        print(f"warning  {info['warning']}")
    if r:
        print(f"\n{'resource':16} {'$/s':>12} {'$/h':>8}")
        for k in sorted(r, key=lambda k: -r[k]):
            print(f"{k:16} {r[k]:12.8f} {r[k] * 3600:8.3f}")
        missing = [g for g in GPUS if ledger.gpu_rate(r, g) is None]
        if missing:
            print(f"\nno rate for: {', '.join(missing)}")
    if a.show_raw:
        data = json.loads(ledger.RATES_FILE.read_text()) if ledger.RATES_FILE.exists() else {}
        print(json.dumps(data.get("raw", "(no raw output stored)"), indent=1)[:4000])


def cmd_gpus(a) -> None:
    r = load_rates()
    flt = (a.filter or "").lower()
    print(f"{'gpu=':14} {'VRAM GB':>16} {'CC':>11} {'low precision':>14} {'$/h':>7}  notes")
    for name, (_, vram, cc, lp, notes) in GPUS.items():
        if flt and flt not in f"{name} {lp} {notes}".lower():
            continue
        ph = per_hour(r, name)
        print(f"{name:14} {vram:>16} {cc:>11} {lp:>14} {'?' if ph is None else format(ph, '7.2f'):>7}  {notes}")
    print('\ncount: "H100:8" (up to 8; A10 up to 4) · fallback list: gpu=["H100", "A100-80GB"]'
          "\nVRAM/CC: NVIDIA specs unless Modal states them")


def cmd_pick(a) -> None:
    r = load_rates()
    need = "fp4" if a.fp4 else "fp8" if a.fp8 else None
    rows = []
    for name, (vram, _, cc, lp, notes) in GPUS.items():
        if a.count > MAX_COUNT.get(name, 8) or vram * a.count < a.vram_gb:
            continue
        if need and need not in lp:
            continue
        if a.min_cc and float(cc.split()[0]) < a.min_cc:
            continue
        ph = per_hour(r, name)
        rows.append((ph * a.count if ph is not None else None, name, vram * a.count, notes))
    own = ledger.settings().get("own_gpus") or []
    for g in own:
        fits = (g.get("vram_gb") or 0) >= a.vram_gb and a.count == 1 and (not need or g.get(need))
        verdict = ("does not fit" if not fits else
                   f"fits: use it unless the job needs a Modal GPU (access: {g['access']})" if g.get("access") else
                   "fits, but not reachable yet (no access in the settings)")
        print(f"own: {g.get('name')} ({g.get('vram_gb', '?')} GB): {verdict}"
              f"{'; ' + g['notes'] if g.get('notes') else ''}")
    if own:
        print()
    if not rows:
        sys.exit(f"nothing fits {a.vram_gb:g} GB with {a.count} GPU(s)"
                 f"{' and ' + need if need else ''}: try --count {a.count * 2}")
    # Priced rows cheapest first; rows without a rate after them, largest first.
    rows.sort(key=lambda x: (0, x[0], x[1]) if x[0] is not None else (1, -x[2], x[1]))
    unpriced = sum(1 for c, *_ in rows if c is None)
    print(f"fits {a.vram_gb:g} GB{' with ' + need if need else ''} on {a.count} GPU(s), cheapest first"
          f"{f' ({unpriced} without a rate listed last: see `prices`)' if unpriced else ''}\n")
    print(f"{'gpu=':16} {'VRAM':>6} {'$/h':>7} {'$/GB-h':>7}  notes")
    for cost, name, vram, notes in rows:
        g = f"{name}:{a.count}" if a.count > 1 else name
        pin = "  (unpinned: don't benchmark on it)" if name in UNPINNED else ""
        per_gb = "?" if cost is None else f"{cost / vram:.3f}"
        print(f"{g:16} {vram:6.0f} {'?' if cost is None else format(cost, '.2f'):>7} {per_gb:>7}  {notes}{pin}")
    print("\nDebug on the cheapest row that runs the same code path; measure on a pinned type.")


# ---------- value ----------

def _scale(costs: list[float]) -> tuple[float, str]:
    """A unit multiple that shows the cheapest cost per unit as at least a cent."""
    best = min(costs)
    for mult, name in ((1, ""), (1e3, "1k "), (1e6, "1M "), (1e9, "1B "), (1e12, "1T ")):
        if best * mult >= 0.01:
            return mult, name
    return 1e12, "1T "


def _envelope(lines: dict[str, tuple[float, float]]) -> list[tuple[str, float]]:
    """Cheapest GPU as work grows: lines are gpu -> (startup $, $ per unit). Returns [(gpu, from_units)]."""
    cur = min(lines, key=lambda g: (lines[g][0], lines[g][1]))
    out, n = [(cur, 0.0)], 0.0
    while True:
        s0, c0 = lines[cur]
        nxt = [((lines[g][0] - s0) / (c0 - lines[g][1]), g) for g in lines if lines[g][1] < c0]
        nxt = [(x, g) for x, g in nxt if x > n]
        if not nxt:
            return out
        n, cur = min(nxt)
        out.append((cur, n))


def cmd_value(a) -> None:
    import statistics
    recs = [x for x in _records(a.paths) if x.get("status") == "ok" and (x.get("notes") or {}).get("throughput")
            and (not a.label or x.get("label", "").startswith(a.label))]
    if not recs:
        sys.exit("no ok ledger records with throughput (run the template's --mode compare, then "
                 "`modal volume get --force results ledger .`)")
    r = load_rates()
    unit = recs[0]["notes"].get("unit", "unit")
    # (setup, case) -> gpu -> lists of units/s and startup seconds
    table: dict[str, dict[str, dict[str, list]]] = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    meta: dict[str, tuple[str, int, float | None, float | None]] = {}
    for x in recs:
        gpu, count = x.get("billed_gpu"), x.get("gpu_count") or 1
        own = x.get("platform") == "own"
        short = re.sub(r"^NVIDIA |GeForce |\bGB\b", "", gpu or "?").strip()
        key_gpu = (f"{short}:{count}" if count > 1 else short) + (" (own)" if own else "")
        meta[key_gpu] = (gpu, count, x.get("cpu"), x.get("mem_gib"), own)
        ph = x.get("phases", {})
        n_setups = len({json.dumps(t["setup"], sort_keys=True) for t in x["notes"]["throughput"]}) or 1
        startup = ph.get("setup", ph.get("load", 0.0)) / n_setups + ph.get("host", 0.0) + (x.get("before_ledger_s") or 0)
        for t in x["notes"]["throughput"]:
            k = json.dumps({"setup": t["setup"], "case": t["case"]}, sort_keys=True)
            table[k][key_gpu]["ups"].append(t["units_per_s"])
            table[k][key_gpu]["startup"].append(startup)
            table[k][key_gpu]["launch"].append((x.get("host") or {}).get("launch_us"))
    launches = [(x.get("host") or {}).get("launch_us") for x in recs]
    launches = [v for v in launches if v]
    print("startup = setup per container (shared setup time split evenly) + host probe + process start; image "
          "pull and scheduling aren't counted")
    for k, by_gpu in table.items():
        rows = []
        for g, d in by_gpu.items():
            name, count, cpu, mem, own = meta[g]
            rate_s = 0.0 if own else ledger.estimate(r, 1.0, name, count, cpu, mem)
            ups = statistics.median(d["ups"])
            st = statistics.median(d["startup"])
            if rate_s is None or not ups:
                rows.append((g, None, ups, None, st, None, len(d["ups"])))
                continue
            rows.append((g, rate_s * 3600, ups, rate_s / ups, st, rate_s * st, len(d["ups"])))
        owned = [x for x in rows if meta[x[0]][4]]
        priced = [x for x in rows if x[3] is not None and not meta[x[0]][4]]
        print(f"\n{k}")
        if not priced:
            print("  no rates for these GPUs: see `prices`")
            continue
        mult, mname = _scale([x[3] for x in priced])
        rows = [x for x in rows if not meta[x[0]][4]] + owned  # own GPUs last: free per second, not on Modal
        hdr = f"  {'gpu':14} {'$/h':>7} {unit + '/s':>14} {'$/' + mname + unit:>14} {'startup':>9} {'start $':>8}"
        if a.work:
            hdr += f" {'total for ' + format(a.work, ',.0f'):>20}"
        print(hdr + "  runs")
        for g, ph_, ups, cpu_, st, st_cost, n in sorted(rows, key=lambda x: (meta[x[0]][4], x[3] is None,
                                                                             x[3] or 0)):
            line = (f"  {g:14} {money(ph_, 7) if ph_ is not None else '      ?'} {ups:14.4g} "
                    f"{('?' if cpu_ is None else format(cpu_ * mult, '.4f')):>14} {fmt_s(st):>9} "
                    f"{money(st_cost, 8) if st_cost is not None else '       ?'}")
            if a.work:
                line += f" {money(None if cpu_ is None else st_cost + cpu_ * a.work, 20)}"
            print(line + f"  {n}")
        lines = {x[0]: (x[5], x[3]) for x in priced}
        env = _envelope(lines)
        if len(env) == 1:
            print(f"  cheapest at any amount of work: {env[0][0]}")
        else:
            parts = [f"{g} from {n:,.0f} {unit}" if n else f"{g} for small jobs" for g, n in env]
            print("  cheapest: " + "; ".join(parts))
        if a.work:
            best = min(priced, key=lambda x: x[5] + x[3] * a.work)
            print(f"  for {a.work:,.0f} {unit}: {best[0]}")
        for g, _, ups, *_ in owned:
            fastest = max(priced, key=lambda x: x[2])
            print(f"  {g}: no per-second bill; {ups / fastest[2]:.2f}x the throughput of {fastest[0]}, so "
                  f"{a.work / ups / 3600:.1f} h for the work" if a.work else
                  f"  {g}: no per-second bill; {ups / fastest[2]:.2f}x the throughput of {fastest[0]}")
    if launches and max(launches) >= HOST_SPREAD * min(launches):
        print(f"\nhosts differ (bare launch {min(launches):.1f}-{max(launches):.1f} us): compute-bound throughput "
              "is unaffected, host-bound throughput may rank differently on another day")


# ---------- budget ----------

def cmd_budget(a) -> None:
    cfg = ledger.settings()
    if cfg.get("_error"):
        sys.exit(f"settings file unreadable: {cfg['_error']}")
    from_env = any(os.environ.get(e) for e, _ in ledger._SETTINGS_ENV.values())
    print(f"settings      {cfg.get('_path', 'no modal-gpu.json found')}"
          f"{' (+ MODAL_GPU_* environment)' if from_env else ''}")
    if cfg.get("budget_usd") is None:
        print("budget        none set (budget_usd in modal-gpu.json, or MODAL_GPU_BUDGET_USD)")
    else:
        since = cfg.get("budget_since") or datetime.now(timezone.utc).strftime("%Y-%m-01")
        spent, src = ledger.spent_since(since)
        print(f"budget        ${cfg['budget_usd']:.2f} since {since}")
        if spent is None:
            print(f"spent         unknown: {src}")
        else:
            print(f"spent         ${spent:.2f} ({src}; can lag a few minutes)")
            print(f"left          ${cfg['budget_usd'] - spent:.2f}")
    ask = cfg.get("ask_above_usd")
    print(f"ask first     {'above $%.2f worst case per run' % ask if ask is not None else 'not set'}")
    print(f"GPU limit     {cfg.get('gpu_limit', 'not set (published Starter: 10)')}")
    for g in cfg.get("own_gpus") or []:
        print(f"own GPU       {g.get('name')} {g.get('vram_gb', '?')} GB  "
              f"{'access: ' + g['access'] if g.get('access') else 'not reachable yet'}"
              f"{'  (' + g['notes'] + ')' if g.get('notes') else ''}")


# ---------- cost ----------

def cmd_cost(a) -> None:
    r = load_rates()
    gpu, count = ledger._split(a.gpu)
    if a.count != 1:
        count = a.count
    if gpu not in GPUS:
        sys.exit(f"unknown gpu {gpu!r}; see `gpus`")
    one_s = ledger.estimate(r, 1.0, gpu, count, a.cpu, a.mem, a.region_mult)
    if one_s is None:
        sys.exit(f"no rate for {gpu}{' or CPU/memory' if a.cpu or a.mem else ''}: see `prices`")
    label = f"{count}x {gpu}{f' (x{a.region_mult:g} region)' if a.region_mult != 1 else ''}"
    if a.runs or a.startup_min:
        runs, start = a.runs or 1, a.startup_min or 0.0
        naive = runs * (start + a.minutes) * 60 * one_s
        batched = (start + runs * a.minutes) * 60 * one_s
        print(f"{label}: {runs} measurements of {a.minutes:g} min, startup {start:g} min each time")
        print(f"  separate runs     {runs} x ({start:g} + {a.minutes:g}) min = {money(naive, 8)}")
        print(f"  one container     {start:g} + {runs} x {a.minutes:g} min   = {money(batched, 8)}  "
              f"(saves {money(naive - batched)}, {100 * (naive - batched) / naive:.0f}%)")
        print(f"  startup share     {100 * runs * start / (runs * (start + a.minutes)):.0f}% of separate runs")
    else:
        print(f"{label} for {a.minutes:g} min: {money(one_s * a.minutes * 60)}"
              f"{f' (incl. {a.cpu:g} cores, {a.mem:g} GiB)' if a.cpu or a.mem else ''}")
    print("  (before credits and minimums)")


# ---------- spend ----------

def _records(paths: list[str]) -> list[dict]:
    out = []
    for p in map(Path, paths):
        files = sorted(p.rglob("*.json")) + sorted(p.rglob("*.jsonl")) if p.is_dir() else [p]
        for f in files:
            text = f.read_text().strip()
            if not text:
                continue
            if f.suffix == ".jsonl":
                out += [json.loads(line) for line in text.splitlines() if line.strip()]
            else:
                d = json.loads(text)
                out += d if isinstance(d, list) else [d]
    return [r for r in out if isinstance(r, dict) and "label" in r]


def _run_seconds(rec: dict) -> float:
    return rec["seconds"] + rec.get("before_ledger_s", 0.0)


def _ran_on_other(rec: dict) -> bool:
    billed, seen = rec.get("billed_gpu"), rec.get("gpus_seen")
    if not billed or not seen:
        return False
    return ledger.modal_type(seen[0]) not in {"A100": {"A100-40GB"}, "B200+": {"B200"}}.get(
        billed, {billed.rstrip("!")})


HOST_SPREAD = 1.3  # launch times this far apart on one GPU type: eager and batch-1 timings won't compare


def _host_spread(recs: list[dict]) -> None:
    """Flag GPU types whose runs landed on hosts with very different launch times."""
    by_gpu: dict[str, list[dict]] = defaultdict(list)
    for x in recs:
        if x.get("billed_gpu") and (x.get("host") or {}).get("launch_us"):
            by_gpu[x["billed_gpu"]].append(x)
    for gpu, rs in sorted(by_gpu.items()):
        lo = min(rs, key=lambda x: x["host"]["launch_us"])
        hi = max(rs, key=lambda x: x["host"]["launch_us"])
        if hi["host"]["launch_us"] >= HOST_SPREAD * lo["host"]["launch_us"]:
            print(f"\n{gpu}: hosts differ: a bare launch took {lo['host']['launch_us']:.1f} us ({lo.get('label')}) "
                  f"to {hi['host']['launch_us']:.1f} us ({hi.get('label')}). Eager-mode and batch-1 timings "
                  "from these runs measure the host as much as the change; compare CUDA-graph runs, or GPU "
                  "busy time from a trace")


def _commit_key(x: dict) -> str:
    p = x.get("provenance") or {}
    if not p.get("commit"):
        return "(no commit recorded)"
    return p["commit"][:10] + (f"+{p.get('changes_sha', 'dirty')}" if p.get("dirty") else "")


def cmd_spend(a) -> None:
    every = _records(a.paths)
    recs = [x for x in every if "seconds" in x]
    unfinished = [x for x in every if "seconds" not in x and x.get("status") == "running"]
    if not every:
        sys.exit("no ledger records found (fetch them: modal volume get --force <vol> ledger .)")
    if not recs:
        recs = []
    r = load_rates()
    for rec in recs:
        if rec.get("platform") == "own":  # the workspace's own hardware: no per-second bill
            rec["_cost"] = 0.0
            continue
        rec["_cost"] = ledger.estimate(r, _run_seconds(rec), rec.get("billed_gpu"), rec.get("gpu_count") or 1,
                                       rec.get("cpu"), rec.get("mem_gib"))
    key = {
        "label": lambda x: x.get("label", "?"),
        "day": lambda x: x.get("start", "?")[:10],
        "gpu": lambda x: (f"{x.get('gpu_count', 1)}x {re.sub(r'^NVIDIA |GeForce ', '', x['billed_gpu'])}"
                          f"{' (own)' if x.get('platform') == 'own' else ''}") if x.get("billed_gpu") else "CPU only",
        "status": lambda x: x.get("status", "?"),
        "commit": lambda x: _commit_key(x),
    }[a.by]
    groups: dict[str, list[dict]] = defaultdict(list)
    for rec in recs:
        groups[key(rec)].append(rec)

    def total(rs):
        cs = [x["_cost"] for x in rs]
        return None if any(c is None for c in cs) else sum(cs)

    print(f"{a.by:24} {'runs':>5} {'failed':>6} {'time':>10} {'est. cost':>10}")
    for k, rs in sorted(groups.items(), key=lambda kv: -(total(kv[1]) or 0)):
        print(f"{k[:24]:24} {len(rs):5d} {sum(1 for x in rs if x.get('status') != 'ok'):6d} "
              f"{fmt_s(sum(map(_run_seconds, rs))):>10} {money(total(rs), 10)}")
    tot_s = sum(map(_run_seconds, recs)) or 1e-9
    print(f"{'total':24} {len(recs):5d} {'':6} {fmt_s(tot_s):>10} {money(total(recs), 10)}")
    if total(recs) is None:
        print("('?': no rate for some GPU, CPU or memory; see `prices`)")
    failed = [x for x in recs if x.get("status") not in ("ok", "hung")]
    if failed:
        print(f"\nfailed runs cost {money(total(failed))}: "
              + "; ".join(f"{x.get('label')}: {x.get('error', '?')[:60]}" for x in failed[:5]))
    hung = [x for x in recs if x.get("status") == "hung"]
    if hung:
        print(f"\nhung runs (stopped by the watchdog) cost {money(total(hung))}: "
              + "; ".join(f"{x.get('label')}: {x.get('error', '?')[:70]}"
                          + (f" (last progress {x['last_progress']})" if x.get("last_progress") else "")
                          for x in hung[:5]))
    if unfinished:
        print(f"\n{len(unfinished)} run(s) started but never finished: killed from outside (timeout, preemption, "
              "`modal app stop`), or still running. Their cost is unknown here; check `running` and "
              "`modal billing report`:")
        for x in unfinished[:10]:
            print(f"  {x.get('start', '?')}  {x.get('label')}  on {x.get('billed_gpu') or 'CPU'}"
                  f"{'  last phase entered: ' + next(reversed(x['phases'])) if x.get('phases') else ''}")
    mism = [x for x in recs if _ran_on_other(x)]
    if mism:
        print(f"\n{len(mism)} run(s) ran on a different card than requested (e.g. "
              f"{mism[0]['billed_gpu']} -> {mism[0]['gpus_seen'][0]}): don't compare their timings")
    _host_spread(recs)
    dirty = [x for x in recs if (x.get("provenance") or {}).get("dirty")]
    if dirty:
        print(f"\n{len(dirty)} run(s) ran uncommitted code: their results can't be traced to a commit "
              f"(`--by commit` groups them by a hash of the changes)")
    if a.phases:
        ph: dict[str, float] = defaultdict(float)
        for rec in recs:
            for k, v in rec.get("phases", {}).items():
                ph[k] += v
            if rec.get("before_ledger_s"):
                ph["(process start)"] += rec["before_ledger_s"]
        untracked = tot_s - sum(ph.values())
        print("\nphase                  time    share")
        for k, v in sorted(ph.items(), key=lambda kv: -kv[1]):
            print(f"{k:16} {fmt_s(v):>10} {100 * v / tot_s:7.1f}%")
        print(f"{'(outside phases)':16} {fmt_s(untracked):>10} {100 * untracked / tot_s:7.1f}%")
        print("Image pull and container scheduling happen before the process starts and aren't counted.")


# ---------- running ----------

PROBE = ("for i in 1 2 3; do nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total "
         "--format=csv,noheader,nounits 2>/dev/null || echo NOGPU; echo ---; sleep 2; done")


def _modal_json(*args: str):
    r = subprocess.run(["modal", *args, "--json"], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        sys.exit(f"modal {' '.join(args)} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return json.loads(r.stdout or "[]")


def _probe(container_id: str) -> dict:
    """GPU name, count, utilization samples and memory, via `modal container exec`."""
    try:
        r = subprocess.run(["modal", "container", "exec", "--no-pty", container_id, "--", "sh", "-c", PROBE],
                           capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        return {"error": "probe timed out"}
    if r.returncode != 0 and "---" not in r.stdout:
        return {"error": (r.stderr or r.stdout).strip().splitlines()[-1][:120] if (r.stderr or r.stdout).strip() else "exec failed"}
    samples = [blk.strip().splitlines() for blk in r.stdout.split("---") if blk.strip()]
    if not samples or samples[0] == ["NOGPU"]:
        return {"gpu": None}
    first = [line.split(", ") for line in samples[0]]
    utils = [[int(float(line.split(", ")[1])) for line in blk] for blk in samples if blk != ["NOGPU"]]
    return {"gpu": first[0][0], "count": len(first), "util": utils,
            "mem": [f"{int(float(f[2]))}/{int(float(f[3]))} MiB" for f in first]}


def cmd_running(a) -> None:
    from datetime import datetime, timezone
    if not shutil.which("modal"):
        sys.exit("modal CLI not on PATH")
    apps = {x["app_id"]: x for x in _modal_json("app", "list") if not x.get("stopped_at")}
    containers = _modal_json("container", "list")
    r = load_rates(quiet=True) if a.probe else {}
    now = datetime.now(timezone.utc)
    if not apps and not containers:
        print("nothing running")
        return
    print(f"{'app':28} {'state':10} {'container':30} {'age':>9} {'GPU':>14} {'util %':>12} {'so far':>8}")
    seen_apps = set()
    flagged = []
    gpus_in_use, unknown = 0, 0
    probes: dict[str, dict] = {}
    if a.probe and containers:  # probe in parallel: each exec takes several seconds
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=min(16, len(containers))) as pool:
            probes = dict(zip((c["container_id"] for c in containers),
                              pool.map(_probe, (c["container_id"] for c in containers))))
    for c in containers:
        app = apps.get(c.get("app_id"), {})
        seen_apps.add(c.get("app_id"))
        age = (now - datetime.fromisoformat(c["start_time"])).total_seconds()
        gpu_s, util_s, cost_s, note = "", "", "", []
        if a.probe:
            p = probes[c["container_id"]]
            if "error" in p:
                gpu_s = "?"
                note.append(p["error"])
            elif p["gpu"] is None:
                gpu_s, cost_s = "CPU", "~0"
            else:
                gpus_in_use += p["count"]
                t = ledger.modal_type(p["gpu"]) or p["gpu"]
                gpu_s = f"{p['count']}x {t}"
                util_s = "/".join(str(max(u)) for u in p["util"])
                rate = ledger.gpu_rate(r, t)
                cost_s = money(rate * p["count"] * age) if rate is not None else "?"
                if all(max(u) == 0 for u in p["util"]):
                    note.append("GPU idle in every sample: hung, or loading/downloading (check logs)")
        if a.probe and gpu_s == "?":
            unknown += 1
        if a.older_than and age > a.older_than * 60:
            note.append(f"running {fmt_s(age)} (> {a.older_than:g} min)")
        print(f"{(c.get('app_name') or app.get('description') or '?')[:28]:28} {app.get('state', '?')[:10]:10} "
              f"{c['container_id'][:30]:30} {fmt_s(age):>9} {gpu_s:>14} {util_s:>12} {cost_s:>8}")
        for n in note:
            print(f"{'':40}^ {n}")
        if note:
            flagged.append((c, app))
    for app_id, app in apps.items():
        if app_id not in seen_apps:
            print(f"{(app.get('description') or '?')[:28]:28} {app.get('state', '?')[:10]:10} {'(no containers)':30}")
    limit_src = "workspace setting" if a.gpu_limit_set else ("published Starter limit, assumed; measure with "
                                                             "assets/concurrency_probe.py, set gpu_limit")
    print(f"\ncontainers: {len(containers)} of {a.container_limit} ({'--container-limit' if a.container_limit_set else 'assumed Starter plan'})")
    if a.probe:
        print(f"GPUs in use: {gpus_in_use}{f' (+{unknown} container(s) not probed)' if unknown else ''} of "
              f"{a.gpu_limit} ({limit_src})")
        if gpus_in_use >= a.gpu_limit:
            print("  at the GPU limit: new GPU inputs queue until a container stops (no fair sharing between "
                  "functions)")
    else:
        print("--probe: GPU type and count, utilization (3 samples, 2 s apart), cost so far and GPUs in use "
              "against the limit, via modal container exec")
    if flagged:
        c, app = flagged[0]
        print(f"\nInvestigate before stopping (references/operations.md, Hung or slow?):\n"
              f"  modal app logs {c.get('app_id')} --since 10m          last output, and when\n"
              f"  modal shell {c['container_id']}            debug shell with py-spy: py-spy dump --pid <python pid>\n"
              f"  modal app stop {c.get('app_id')}                     stop it (bills until stopped)")


# ---------- check ----------

def _kw(call: ast.Call, name: str):
    for k in call.keywords:
        if k.arg == name:
            return k.value
    return None


def _module_consts(tree: ast.Module) -> dict[str, ast.AST]:
    """Module-level NAME = <expr> assignments (last one wins), for resolving decorator options."""
    consts: dict[str, ast.AST] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            consts[node.targets[0].id] = node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
            consts[node.target.id] = node.value
    return consts


def _resolve(node, consts: dict, depth: int = 0):
    """Substitute module-level names (one level of indirection at a time, bounded)."""
    if isinstance(node, ast.Name) and node.id in consts and depth < 5:
        return _resolve(consts[node.id], consts, depth + 1)
    return node


def _num(node, consts: dict) -> float | None:
    """Value of a literal arithmetic expression, following module constants; None otherwise."""
    node = _resolve(node, consts)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        v = _num(node.operand, consts)
        return -v if v is not None else None
    if isinstance(node, ast.BinOp):
        lv, rv = _num(node.left, consts), _num(node.right, consts)
        if lv is None or rv is None:
            return None
        if isinstance(node.op, ast.Add):
            return lv + rv
        if isinstance(node.op, ast.Sub):
            return lv - rv
        if isinstance(node.op, ast.Mult):
            return lv * rv
        if isinstance(node.op, ast.Div) and rv:
            return lv / rv
    return None


def _strs(node, consts: dict) -> list[str] | None:
    """A string or list of strings, following module constants; None if not resolvable."""
    node = _resolve(node, consts)
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, (ast.List, ast.Tuple)):
        out = []
        for e in node.elts:
            s = _strs(e, consts)
            if s is None:
                return None
            out += s
        return out
    return None


def _attr_chain(node) -> str:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


def _image_chain(call: ast.Call) -> list[tuple[str, ast.Call]]:
    chain = []
    node = call
    while isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        chain.append((node.func.attr, node))
        node = node.func.value
    return list(reversed(chain))


DOWNLOAD_RX = re.compile(r"snapshot_download|hf_hub_download|\bhf download\b|huggingface-cli download")


def check_file(path: Path) -> list[str]:
    src = path.read_text()
    tree = ast.parse(src, str(path))
    consts = _module_consts(tree)
    out: list[str] = []

    def warn(node, msg, note=False):
        line = f"{path}:{getattr(node, 'lineno', 0)}: {'note: ' if note else ''}{msg}"
        if line not in out:
            out.append(line)

    uses_hf = bool(re.search(r"from_pretrained|snapshot_download|hf_hub|huggingface|HF_TOKEN|model[_-]path", src))
    has_volume = "Volume.from_name" in src
    has_secret = "Secret.from_name" in src or "Secret.from_dict" in src

    gpu_defs = []
    no_fail_fast = []
    cpu_download = False
    for d in ast.walk(tree):
        if not isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for dec in d.decorator_list:
            if not isinstance(dec, ast.Call) or not _attr_chain(dec.func).endswith(
                    ("app.function", "app.cls", "app.server")):
                continue
            fn = _attr_chain(dec.func)
            body_src = ast.get_source_segment(src, d) or ""
            gpu = _kw(dec, "gpu")
            if gpu is None:
                if DOWNLOAD_RX.search(body_src):
                    cpu_download = True
                continue
            gpu_defs.append(d)
            vals = _strs(gpu, consts)
            if vals is None:
                warn(dec, "gpu= isn't a literal or module constant: can't check it", note=True)
            for v in vals or []:
                base = v.split(":")[0]
                if base not in GPUS:
                    warn(dec, f'gpu="{v}" is not a known Modal GPU string (see `gpus`)')
                elif base in UNPINNED:
                    warn(dec, f'gpu="{v}" can land on a different card; pin it (H100!, A100-80GB, B200) '
                              "when the result is a benchmark")
            t = _kw(dec, "timeout")
            if t is None:
                warn(dec, "GPU function without timeout= (default 300 s; max 24 h): set it explicitly")
            elif (tv := _num(t, consts)) is not None and tv > 30 * 60:
                warn(dec, f"timeout {tv / 60:.0f} min: run with `modal run --detach`, and smoke-test with a "
                          "short timeout first", note=True)
            for opt, msg in (("min_containers", "bills GPUs around the clock, even idle"),
                             ("buffer_containers", "keeps idle GPUs running, billed")):
                o = _kw(dec, opt)
                if o is not None and (_num(o, consts) or 0) > 0:
                    warn(dec, f"{opt} > 0 on a GPU function {msg}")
            sw = _kw(dec, "scaledown_window")
            if sw is not None and (swv := _num(sw, consts)) is not None and swv > 5 * 60:
                warn(dec, f"scaledown_window {swv / 60:.0f} min: each idle GPU container bills that long "
                          "after its last call, and keeps its slot in the workspace GPU limit (other jobs queue)")
            if fn.endswith("app.server"):
                warn(dec, "served GPU app: it bills while containers are up; `modal app stop` when done", note=True)
            rt = _kw(dec, "retries")
            if rt is not None and (_num(rt, consts) or 0) > 0:
                warn(dec, "retries on a GPU function repeat the whole GPU run (and cost) on failure; "
                          "fine for flaky infra, not for bugs", note=True)
            fanout = _fanout(tree, d.name)
            if fanout and _kw(dec, "max_containers") is None:
                warn(dec, f"{d.name} fans out with .{fanout}() but has no max_containers=: it can take every "
                          "GPU the workspace allows (no fair sharing; gpu_limit) and queue your other GPU jobs "
                          "behind it", note=True)
            if DOWNLOAD_RX.search(body_src):
                warn(d, "downloads weights inside a GPU function: you pay GPU rates while it downloads. "
                        "Fill the cache Volume from a CPU-only function first")
            if "expect_gpu" not in body_src and "nvidia-smi" not in body_src:
                no_fail_fast.append(d)

    if gpu_defs and "ledger.run" in src and not re.search(r"\b(max_s|stall_s)\s*=", src):
        out.append(f"{path}: note: ledger.run without a watchdog: give long phases max_s= (or the run stall_s= "
                   "with rec.beat()) so a hang stops the run instead of billing until the timeout")
    if no_fail_fast:
        names = ", ".join(f"{d.name} (line {d.lineno})" for d in no_fail_fast)
        out.append(f"{path}: note: no fail-fast GPU check in {names}: call ledger.expect_gpu(...) "
                   "before loading anything")
    if gpu_defs and uses_hf and not cpu_download:
        warn(gpu_defs[0], "no CPU-only function fills the weight cache: on a cold Volume the first GPU run "
                          "downloads at GPU rates (see assets/job_template.py)", note=True)
    if gpu_defs and uses_hf and not has_volume:
        warn(gpu_defs[0], "loads model weights but mounts no Volume: cache HF_HOME on a Volume")

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = _attr_chain(node.func)
        if isinstance(node.func, ast.Attribute) and node.func.attr in (
            "uv_pip_install", "pip_install", "apt_install", "run_commands", "env",
            "add_local_dir", "add_local_file", "add_local_python_source", "run_function",
        ):
            seen_local = None
            for name, call in _image_chain(node):
                if name.startswith("add_local") and _kw(call, "copy") is None:
                    seen_local = call
                elif seen_local is not None and name in (
                    "uv_pip_install", "pip_install", "apt_install", "run_commands", "env", "run_function"
                ):
                    warn(call, f".{name}() after .add_local_*(): local files must come last unless copy=True")
                    seen_local = None
                if name in ("uv_pip_install", "pip_install"):
                    for arg in call.args:
                        if isinstance(arg, ast.Starred):
                            arg = arg.value
                        for pkg in _strs(arg, consts) or []:
                            if not pkg.startswith("-") and not re.search(r"==|@|\.whl|git\+|/", pkg):
                                warn(call, f'unpinned package "{pkg}": pin it (pkg==x.y.z)')
                    if _kw(call, "gpu") is not None:
                        warn(call, "GPU attached to an image build step: build time is billed at GPU rates; "
                                   "only do it when the build really needs a GPU", note=True)
                if name == "from_registry":
                    tag = (_strs(call.args[0], consts) or [""])[0] if call.args else ""
                    if "nvidia/cuda" in tag and _kw(call, "add_python") is None:
                        warn(call, "nvidia/cuda image without add_python=: Modal needs a Python in the image")
                    if tag and (tag.endswith(":latest") or ":" not in tag):
                        warn(call, f'base image "{tag}" isn\'t pinned to a tag')
        if fn.endswith("Volume.from_name"):
            if _kw(node, "create_if_missing") is None:
                warn(node, "Volume.from_name without create_if_missing=True fails on first run")
            if _kw(node, "version") is None:
                warn(node, "new Volumes: pass version=2 (v2 handles many files and concurrent writers)")

    if uses_hf and not has_secret:
        out.append(f"{path}: note: no Secret attached; gated HF models need HF_TOKEN "
                   '(modal.Secret.from_name("huggingface-secret"))')
    if uses_hf and "HF_HOME" not in src and "/root/.cache/huggingface" not in src:
        out.append(f"{path}: note: set HF_HOME to the Volume mount (or mount at /root/.cache/huggingface)")
    return out


_FANOUT_ALWAYS = {"map", "starmap", "spawn_map", "for_each"}
_LOOPS = (ast.For, ast.AsyncFor, ast.While, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _fanout(tree: ast.AST, fn: str) -> str | None:
    """The fan-out method called on function `fn`: .map() and friends anywhere, .spawn() only inside a loop or
    comprehension (one .spawn() is one container)."""
    def visit(node, in_loop):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            target = node.func.value
            if isinstance(target, ast.Call):  # cls().method.map(...)
                target = target.func
            name = target.id if isinstance(target, ast.Name) else getattr(target, "attr", None)
            if name == fn and (node.func.attr in _FANOUT_ALWAYS or (node.func.attr == "spawn" and in_loop)):
                return node.func.attr
        loop = in_loop or isinstance(node, _LOOPS)
        for child in ast.iter_child_nodes(node):
            found = visit(child, loop)
            if found:
                return found
        return None
    return visit(tree, False)


def cmd_check(a) -> None:
    problems = []
    for f in a.files:
        problems += check_file(Path(f))
    print("\n".join(problems) if problems else "no problems found")
    sys.exit(1 if any(": note:" not in p for p in problems) else 0)


def main() -> None:
    p = argparse.ArgumentParser(prog="modal_lookup", usage=HELP, add_help=False)
    p.add_argument("-h", "--help", action="store_true")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("version")
    sp = sub.add_parser("prices")
    sp.add_argument("--refresh", action="store_true")
    sp.add_argument("--set", nargs="+", metavar="RESOURCE=$/s")
    sp.add_argument("--show-raw", action="store_true")
    sub.add_parser("gpus").add_argument("filter", nargs="?")
    sp = sub.add_parser("pick")
    sp.add_argument("--vram-gb", type=float, required=True)
    sp.add_argument("--fp8", action="store_true")
    sp.add_argument("--fp4", action="store_true")
    sp.add_argument("--count", type=int, default=1)
    sp.add_argument("--min-cc", type=float)
    sp = sub.add_parser("cost")
    sp.add_argument("gpu")
    sp.add_argument("minutes", type=float)
    sp.add_argument("--count", type=int, default=1)
    sp.add_argument("--region-mult", type=float, default=1.0)
    sp.add_argument("--cpu", type=float)
    sp.add_argument("--mem", type=float)
    sp.add_argument("--runs", type=int)
    sp.add_argument("--startup-min", type=float)
    sp = sub.add_parser("spend")
    sp.add_argument("paths", nargs="+")
    sp.add_argument("--by", choices=("label", "day", "gpu", "status", "commit"), default="label")
    sp.add_argument("--phases", action="store_true")
    sp = sub.add_parser("running")
    sp.add_argument("--probe", action="store_true")
    sp.add_argument("--older-than", type=float, metavar="MIN")
    sp.add_argument("--gpu-limit", type=int)
    sp.add_argument("--container-limit", type=int)
    sub.add_parser("check").add_argument("files", nargs="+")
    sub.add_parser("budget")
    sp = sub.add_parser("value")
    sp.add_argument("paths", nargs="+")
    sp.add_argument("--label")
    sp.add_argument("--work", type=float)
    a = p.parse_args()
    if a.cmd == "running":
        ws_limit = ledger.settings().get("gpu_limit")
        a.gpu_limit_set = a.gpu_limit is not None or ws_limit is not None
        a.gpu_limit = a.gpu_limit or int(ws_limit or STARTER_GPU_LIMIT)
        a.container_limit_set = a.container_limit is not None
        a.container_limit = a.container_limit or STARTER_CONTAINER_LIMIT
    if a.help or not a.cmd:
        print(HELP)
        return
    {"version": cmd_version, "prices": cmd_prices, "gpus": cmd_gpus, "pick": cmd_pick, "cost": cmd_cost,
     "spend": cmd_spend, "running": cmd_running, "check": cmd_check, "budget": cmd_budget,
     "value": cmd_value}[a.cmd](a)


if __name__ == "__main__":
    main()
