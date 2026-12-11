"""Regenerate tools/devlog_data.py from git.

COMMITS: every short hash that tools/site_devlog.py links (COMMITS_(...),
GH("..."), code_label(..., "...")), with full hash, subject and ET time.
DAYS: commits per day (America/New_York) across every remote branch.

Needs the history: fetch all branches first, e.g.
  git fetch --depth=1000 origin '+refs/heads/*:refs/remotes/origin/*'
Run from the repo root: python3 tools/devlog_refresh.py
"""
import collections
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "tools" / "site_devlog.py").read_text()
ENV = dict(os.environ, TZ="America/New_York")


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, env=ENV, check=True).stdout


hashes = []
for m in re.finditer(r'COMMITS_\(([^)]*)\)', SRC):
    hashes += re.findall(r'"([0-9a-f]{7,40})"', m.group(1))
hashes += re.findall(r'GH\("([0-9a-f]{7,40})"\)', SRC)
hashes += re.findall(r'code_label\([^)]*?,\s*"([0-9a-f]{7,40})"\)', SRC)
seen = []
for h in hashes:
    if h not in seen:
        seen.append(h)

commits = {}
for h in seen:
    full, subj, when = git("show", "-s", "--format=%H%x1f%s%x1f%ad", "--date=format-local:%Y-%m-%d %H:%M", h).strip().split("\x1f")
    commits[h] = (full, subj, when)

days = collections.Counter(git("log", "--remotes=origin", "--format=%ad", "--date=format-local:%Y-%m-%d").split())
days = {d: days[d] for d in sorted(days) if d >= "2026-05-17"}

out = ['"""Data for /devlog, generated from git (all branches of joegelman/svg-to-g-slides)',
       'by tools/devlog_refresh.py. Do not edit by hand.',
       '',
       'COMMITS: short hash -> (full hash, subject, local date/time, America/New_York).',
       'DAYS: commits per day across every branch, for the cadence strip.',
       '"""', '', 'COMMITS = {']
out += [f"    {h!r}: {v!r}," for h, v in commits.items()]
out += ['}', '', 'DAYS = {']
out += [f"    {d!r}: {n}," for d, n in days.items()]
out += ['}', '']
(ROOT / "tools" / "devlog_data.py").write_text("\n".join(out))
print(f"{len(commits)} commits linked, {sum(days.values())} commits on {len(days)} days")
