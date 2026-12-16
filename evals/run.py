#!/usr/bin/env python3
"""Run a skill's eval scenarios with and without the skill, using `claude plugin eval`.

    evals/run.py SKILL [--case GLOB] [--runs N] [--model M] [--judge M] [--max-cost USD] [--dry-run]
                       [-- extra `claude plugin eval` options]

evals/SKILL/evals.json stays the only source. This script turns it into a throwaway plugin outside the repo and
the home directory (neither is readable from inside a run), holding one case per scenario:

- the workspace starts with only the scenario's input files ("file": names, separated by commas) and the contents of
  its folders ("dirs": a list, later ones on top), so `truth` and `expect` are out of the agent's reach;
- each `expect` item becomes one judge check, scored on the final message, or on a file the agent leaves behind
  when the item is {"file": ..., "check": ...}. The judge also sees the prompt and `truth`;
- whether the skill was used is reported but not scored.

Every arm gets the same Python, with the packages the skill's scripts declare. Shell commands run sandboxed without
network access, so `uv run script.py` is answered by a small stand-in that uses that Python.

A top-level "npm" list of pinned packages in evals.json is installed into every workspace, in both arms, with Node on
PATH. Packages' install scripts don't run.

A top-level "web" list of domains in evals.json gives every run web search, and lets WebFetch and shell commands reach
those domains. Such runs could find the answers in this repo's public copy, which can't be blocked on its own, so a
summary of the traces follows the scores: what each run searched for and opened, with a warning if this repo shows up.

This calls models, on your Claude plan's limits or your API bill. --dry-run builds the cases and prints the command without running it.
"""

from __future__ import annotations

import argparse
import datetime
import fnmatch
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EVALS = Path(__file__).resolve().parent
REPO = EVALS.parent

CLONE = "-Rc" if sys.platform == "darwin" else "-R --reflink=auto"  # share disk blocks: node_modules can be large

UV_STANDIN = """#!/bin/sh
# Offline stand-in for `uv run [options] script.py ...`
[ "$1" = run ] || { echo "uv: only 'uv run' is available here" >&2; exit 2; }
shift
while [ $# -gt 0 ]; do
  case "$1" in
    --with|--python|-p) shift 2 ;;
    python|python3) shift; break ;;
    -*) shift ;;
    *) break ;;
  esac
done
exec "%s" "$@"
"""


def declared_packages(skill: Path) -> list[str]:
    """Packages named in the inline metadata (PEP 723) of the skill's scripts."""
    found: set[str] = set()
    for script in skill.rglob("*.py"):
        m = re.search(r"^# dependencies = (\[.*\])$", script.read_text(), re.M)
        if m:
            found.update(json.loads(m.group(1)))
    return sorted(found)


def install_npm(root: Path, packages: list[str]) -> Path:
    """A project folder with these npm packages installed, to copy into each workspace."""
    out = root / "npm"
    out.mkdir()
    (out / "package.json").write_text('{"name": "site", "private": true}\n')
    subprocess.run(["npm", "install", "--save-exact", "--ignore-scripts", "--no-audit", "--no-fund", "--silent",
                    *packages], cwd=out, check=True)
    return out


def build_bin(root: Path, packages: list[str], node: bool) -> Path:
    """A folder for PATH holding python3, its packages and uv. Runs may read folders on PATH, and little else here."""
    base = Path(shutil.which("python3") or sys.executable).resolve()
    if base.is_relative_to(Path.home()):
        sys.exit(f"{base} is in the home directory, which runs can't read; put another python3 first on PATH")
    out = root / "bin"
    out.mkdir()
    if packages:
        subprocess.run([base, "-m", "pip", "install", "-q", "--disable-pip-version-check", "--target", out / "packages",
                        *packages], check=True)
    python = f'#!/bin/sh\nPYTHONPATH="{out}/packages" exec "{base}" "$@"\n'
    for name, text in (("python3", python), ("python", python), ("uv", UV_STANDIN % (out / "python3"))):
        (out / name).write_text(text)
        (out / name).chmod(0o755)
    if node:  # version managers keep it in the home directory, so copy it
        found = shutil.which("node") or sys.exit("node isn't on PATH")
        shutil.copy(Path(found).resolve(), out / "node")
    return out


def frontmatter(fields: dict, body: str) -> str:
    # JSON values are valid YAML
    return "---\n" + "".join(f"{k}: {json.dumps(v)}\n" for k, v in fields.items()) + f"---\n\n{body}\n"


def rubric(case: dict, check: str, file: str | None) -> str:
    subject = f"the file {file} that the assistant left behind" if file else "the assistant's final message"
    parts = [f"Judge {subject} on one requirement only:", f"REQUIREMENT: {check}",
             "PASS if the requirement is met in substance. Wording, format and length don't matter, and neither do "
             "other strengths or faults. FAIL if it is not met, is contradicted, or there is nothing to judge.",
             "For context, the user asked:", case["prompt"]]
    if case.get("truth"):
        parts += ["Background the assistant was not given:", case["truth"]]
    return "\n\n".join(parts)


def write_case(dest: Path, src: Path, case: dict, skill: str, a: argparse.Namespace, npm: Path | None) -> None:
    (dest / "graders").mkdir(parents=True)
    (dest / "files").mkdir()
    for name in filter(None, (n.strip() for n in case.get("file", "").split(","))):
        shutil.copy(src / name, dest / "files" / name)
    for name in case.get("dirs", []):
        shutil.copytree(src / name, dest / "files", dirs_exist_ok=True)
    (dest / "prompt.md").write_text(frontmatter(
        {"max_turns": a.max_turns, "timeout_seconds": a.timeout,
         "allowed_tools": ["Read", "Glob", "Grep", "Skill", "Bash", "Write", "Edit"]}, case["prompt"]))
    (dest / "case.yaml").write_text(
        f'schema_version: "1.1"\nname: {json.dumps(case["id"])}\ncontext:\n  scaffold_script: setup.sh\n')
    (dest / "setup.sh").write_text("set -e\n" + "".join(
        f"cp {CLONE} {shlex.quote(str(d))}/. .\n" for d in (npm, dest / "files") if d))
    for i, item in enumerate(case["expect"], 1):
        file, check = (item["file"], item["check"]) if isinstance(item, dict) else (None, item)
        fields: dict = {"type": "llm"}
        if file:
            fields["focus"] = {"source": "file", "path": file}
        (dest / "graders" / f"expect-{i}.md").write_text(frontmatter(fields, rubric(case, check, file)))
    (dest / "graders" / "skill-used.md").write_text(frontmatter(
        {"type": "tool_used", "tool": "Skill", "input_match": rf'"skill"\s*:\s*"(?:[\w-]+:)?{re.escape(skill)}"'}, ""))


def repo_slug() -> str | None:
    """owner/name of this repo on GitHub, from its origin remote."""
    url = subprocess.run(["git", "-C", REPO, "remote", "get-url", "origin"], capture_output=True, text=True).stdout
    m = re.search(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?\s*$", url)
    return m.group(1) if m else None


def tool_calls(trace: str) -> list[tuple[str, dict]]:
    calls = []
    for line in trace.splitlines():
        try:
            content = (json.loads(line).get("message") or {}).get("content")
        except (ValueError, AttributeError):
            continue
        for block in content if isinstance(content, list) else []:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                calls.append((block["name"], block.get("input") or {}))
    return calls


def web_report(result: Path) -> None:
    """What each run really searched for and opened, whatever its answer claims."""
    slug = repo_slug()
    print("\nWeb use, from the traces (sources.py calls are shown as typed):")
    for case in json.loads(result.read_text())["cases"]:
        for arm, runs in case["arms"].items():
            for i, run in enumerate(runs, 1):
                path = Path(run.get("tracePath") or "")
                if not path.is_file():
                    print(f"  {case['name']} {arm} {i}: no trace")
                    continue
                trace = path.read_text()
                calls = tool_calls(trace)
                searches = sum(name == "WebSearch" for name, _ in calls)
                opened = [args.get("url", "") for name, args in calls if name == "WebFetch"]
                for name, args in calls:
                    if name == "Bash" and "sources.py" in args.get("command", ""):  # often called through a variable
                        opened += re.findall(r"""(?<=[\s"'])(?:check|read)\s+(?!-)(?:"[^"]*"|'[^']*'|[^\n|;&"'])+""",
                                             args["command"])
                print(f"  {case['name']} {arm} {i}: {searches} searches, {len(opened)} opened or checked")
                for ref in dict.fromkeys(opened):
                    print(f"      {ref[:150]}")
                if slug and slug.lower() in trace.lower():
                    print(f"      WARNING: {slug} appears in this run; it may have seen the answers. Read {path}")


def main() -> int:
    argv = sys.argv[1:]
    extra: list[str] = []
    if "--" in argv:
        cut = argv.index("--")
        argv, extra = argv[:cut], argv[cut + 1:]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("skill")
    p.add_argument("--case", default="*", help="only scenarios whose id matches this glob; separate several with commas")
    p.add_argument("--runs", type=int, default=3, help="runs per scenario and arm (default 3)")
    p.add_argument("--model", default="claude-opus-5-5", help="model under test")
    p.add_argument("--judge", default="claude-sonnet-5-5", help="judge; keep it different from --model")
    p.add_argument("--jobs", type=int, default=4, help="runs at once, 1-8")
    p.add_argument("--max-turns", type=int, default=50)
    p.add_argument("--timeout", type=int, help="seconds per run (default 900, or 1800 with web access)")
    p.add_argument("--max-cost", type=float, help="stop starting runs past this many dollars (list price)")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)

    skill, src = REPO / "skills" / a.skill, EVALS / a.skill
    if not (skill / "SKILL.md").is_file() or not (src / "evals.json").is_file():
        p.error(f"{a.skill} needs both skills/{a.skill}/SKILL.md and evals/{a.skill}/evals.json")
    spec = json.loads((src / "evals.json").read_text())
    web = spec.get("web", [])
    cases = [c for c in spec["evals"]
             if any(fnmatch.fnmatch(c["id"], g) for g in a.case.split(","))]
    a.timeout = a.timeout or (1800 if web else 900)
    if not cases:
        p.error(f"no scenario matches {a.case}")

    root = Path(tempfile.mkdtemp(prefix="skill-eval-")).resolve()
    plugin = root / "plugin"
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin/plugin.json").write_text(
        json.dumps({"name": "under-test", "version": "0.0.0", "description": f"{a.skill}, under test"}))
    shutil.copytree(skill, plugin / "skills" / a.skill, ignore=shutil.ignore_patterns("__pycache__"))
    npm = root / "npm" if spec.get("npm") else None
    for c in cases:
        write_case(plugin / "evals" / c["id"], src, c, a.skill, a, npm)

    out = EVALS / "results" / a.skill / datetime.datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
    cmd = ["claude", "plugin", "eval", str(plugin), "--ablation", "with-without", "--runs", str(a.runs),
           "--model", a.model, "--judge-model", a.judge, "--concurrency", str(a.jobs), "--scaffold", "--trust-plugin",
           "--no-publish", "--threshold", "0", "--output-dir", str(out)]
    if a.max_cost is not None:
        cmd += ["--max-cost-usd", str(a.max_cost)]
    if web:
        cmd += ["--keep-temp"]
    cmd += [*extra, "--allow-tools", "Bash", "Write", "Edit"]
    if web:
        cmd += ["WebSearch", *(f"WebFetch(domain:{d})" for d in web)]

    checks = sum(len(c["expect"]) for c in cases)
    print(f"{len(cases)} scenarios x {a.runs} runs x 2 arms = {len(cases) * a.runs * 2} agent runs ({a.model}), "
          f"{checks * a.runs * 2 * 3} judge calls ({a.judge})\ncases: {plugin / 'evals'}\n{shlex.join(cmd)}", flush=True)
    if a.dry_run:
        return 0
    if npm:
        install_npm(root, spec["npm"])
    env = dict(os.environ)
    env["PATH"] = f"{build_bin(root, declared_packages(skill), bool(npm))}:{env['PATH']}"
    code = subprocess.run(cmd, env=env).returncode
    if web and (out / "aggregate-result.json").is_file():
        web_report(out / "aggregate-result.json")
    print(f"results: {out}")
    return code


if __name__ == "__main__":
    sys.exit(main())
