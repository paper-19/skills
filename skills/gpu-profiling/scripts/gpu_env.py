#!/usr/bin/env python3
"""Snapshot the state of NVIDIA GPUs before or after a timed run: model, driver, CUDA, clocks, power, temperature,
throttle reasons, persistence mode, other processes, performance-counter access, and profiler versions.

    gpu_env.py [--json]

Standard library only; needs `nvidia-smi` on PATH. Run it before and after a benchmark and keep both outputs
with the results: a change between them (clocks, temperature, another process) is a reason to distrust the run.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

FIELDS = [
    "index", "name", "uuid", "pci.bus_id", "driver_version", "pstate",
    "clocks.sm", "clocks.mem", "clocks.max.sm", "clocks.max.mem", "clocks.applications.graphics",
    "power.draw", "power.limit", "power.max_limit", "temperature.gpu",
    "utilization.gpu", "memory.used", "memory.total",
    "persistence_mode", "compute_mode", "clocks_event_reasons.active",
]
# Older drivers name the throttle field differently.
FALLBACK = {"clocks_event_reasons.active": "clocks_throttle_reasons.active"}

# Bits of clocks_event_reasons.active (nvidia-smi --help-query-gpu).
REASONS = {
    0x1: "gpu idle", 0x2: "application clocks setting", 0x4: "sw power cap", 0x8: "hw slowdown",
    0x10: "sync boost", 0x20: "sw thermal slowdown", 0x40: "hw thermal slowdown", 0x80: "hw power brake",
    0x100: "display clock setting",
}


def run(cmd: list[str], timeout: int = 20) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout + p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def query(fields: list[str]) -> list[dict] | None:
    code, out = run(["nvidia-smi", f"--query-gpu={','.join(fields)}", "--format=csv,noheader,nounits"])
    if code != 0:
        return None
    rows = []
    for line in out.splitlines():
        # Unsupported or deprecated fields come back as "[Not Supported]" or "[Requested functionality ...]".
        vals = ["n/a" if v.strip().startswith("[") else v.strip() for v in line.split(",")]
        if len(vals) == len(fields):
            rows.append(dict(zip(fields, vals)))
    return rows


def gpus() -> list[dict]:
    rows = query(FIELDS)
    if rows is not None:
        return rows
    # Some field isn't supported by this driver: query one at a time and keep what works.
    per: dict[str, list[str]] = {}
    for f in FIELDS:
        for name in (f, FALLBACK.get(f)):
            if not name:
                continue
            r = query([name])
            if r is not None:
                per[f] = [x[name] for x in r]
                break
    n = max((len(v) for v in per.values()), default=0)
    return [{f: v[i] for f, v in per.items() if i < len(v)} for i in range(n)]


def reasons(hexstr: str) -> str:
    try:
        bits = int(hexstr, 16)
    except (TypeError, ValueError):
        return hexstr or "unknown"
    if bits == 0:
        return "none"
    return ", ".join(v for k, v in REASONS.items() if bits & k) or hex(bits)


def processes() -> list[dict]:
    code, out = run(["nvidia-smi", "--query-compute-apps=gpu_bus_id,pid,process_name,used_memory",
                     "--format=csv,noheader,nounits"])
    if code != 0:
        return []
    procs = []
    for line in out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 4:
            procs.append({"bus_id": parts[0], "pid": parts[1], "name": parts[2], "mem_mib": parts[3]})
    return procs


def cuda_version() -> str | None:
    code, out = run(["nvidia-smi"])
    m = re.search(r"CUDA (?:UMD )?Version:\s*([\d.]+)", out) if code == 0 else None
    return m.group(1) if m else None


def counter_access() -> str:
    """Whether non-admin users can read GPU performance counters (needed by Nsight Compute)."""
    try:
        params = open("/proc/driver/nvidia/params").read()
    except OSError:
        return "unknown (no /proc/driver/nvidia/params; not Linux, or inside a container without it)"
    m = re.search(r"RmProfilingAdminOnly:\s*(\d)", params)
    if not m:
        return "unknown (RmProfilingAdminOnly not listed)"
    admin_only = m.group(1) == "1"
    is_root = hasattr(os, "geteuid") and os.geteuid() == 0
    if not admin_only:
        return "open to all users"
    return ("admin only; running as root, so likely available (containers may still need CAP_SYS_ADMIN)"
            if is_root else "admin only; ncu will fail with ERR_NVGPUCTRPERM unless run as root")


def tool_versions() -> dict:
    out = {}
    for tool, args in (("nsys", ["--version"]), ("ncu", ["--version"]), ("nvcc", ["--version"])):
        path = shutil.which(tool)
        if not path:
            out[tool] = None
            continue
        code, text = run([path, *args])
        line = [l for l in text.splitlines() if re.search(r"\d+\.\d+", l)]
        out[tool] = line[-1].strip() if line else text[:80]
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not shutil.which("nvidia-smi"):
        sys.exit("nvidia-smi not found: no NVIDIA driver on this machine, or it isn't on PATH")
    info = {"gpus": gpus(), "cuda_driver_api": cuda_version(), "processes": processes(),
            "counter_access": counter_access(), "tools": tool_versions()}
    if a.json:
        print(json.dumps(info, indent=1))
        return 0
    print(f"CUDA (driver API) {info['cuda_driver_api']}")
    for g in info["gpus"]:
        print(f"GPU {g.get('index')}: {g.get('name')}  {g.get('uuid')}  driver {g.get('driver_version')}  "
              f"{g.get('pci.bus_id')}")
        print(f"  clocks SM {g.get('clocks.sm')} / max {g.get('clocks.max.sm')} MHz, mem {g.get('clocks.mem')} / "
              f"max {g.get('clocks.max.mem')} MHz, application clocks {g.get('clocks.applications.graphics')} MHz, "
              f"pstate {g.get('pstate')}")
        print(f"  power {g.get('power.draw')} W of limit {g.get('power.limit')} W (max {g.get('power.max_limit')}), "
              f"temperature {g.get('temperature.gpu')} C, utilisation {g.get('utilization.gpu')} %")
        print(f"  memory {g.get('memory.used')} / {g.get('memory.total')} MiB, persistence {g.get('persistence_mode')}, "
              f"compute mode {g.get('compute_mode')}")
        print(f"  clock limits active: {reasons(g.get('clocks_event_reasons.active', ''))}")
    procs = info["processes"]
    in_container = os.path.exists("/.dockerenv") or os.path.exists("/run/.containerenv") or \
        "container" in os.environ
    print(f"other GPU processes: {len(procs)}" + (" (inside a container: other containers' processes aren't "
                                                  "listed)" if in_container else "") + "".join(
        f"\n  pid {p['pid']} {p['name']} {p['mem_mib']} MiB on {p['bus_id']}" for p in procs))
    print(f"performance counters: {info['counter_access']}")
    print("tools: " + ", ".join(f"{k} {v or 'not on PATH'}" for k, v in info["tools"].items()))
    warn = []
    for g in info["gpus"]:
        try:
            if float(g.get("utilization.gpu", 0)) > 5:
                warn.append(f"GPU {g.get('index')} is busy ({g.get('utilization.gpu')} % utilisation) before the run")
        except ValueError:
            pass
        r = reasons(g.get("clocks_event_reasons.active", ""))
        if any(x in r for x in ("thermal", "power cap", "hw slowdown", "power brake")):
            warn.append(f"GPU {g.get('index')} clocks are being limited: {r}")
    if procs:
        warn.append("other processes hold GPU memory; they may also use compute during the run")
    for w in warn:
        print("WARNING: " + w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
