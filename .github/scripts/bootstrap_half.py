#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Adapted from the Open Rattle bootstrap splitter:
# https://github.com/openrattleorg/rattle/blob/main/.github/scripts/bootstrap_half.py

"""Run one half of rattle/bootstrap.sh so each GitHub job stays below six hours.

The split is derived from exact marker lines in bootstrap.sh. If that script
changes, this helper fails closed rather than silently skipping a stage.
Usage: bootstrap_half.py first|second [MINUTES]
"""

import os
import re
import signal
import subprocess
import sys
import threading
import time
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "rattle/bootstrap.sh"
START = 'echo "Stage 0"'
CLEAR = "rm -rf build/stage{1..5}"
CUT = 'echo "Stage 2"'
STAGE = re.compile(r"Stage (\\d+)")

def halves(text):
    lines = text.splitlines()
    for marker in (START, CLEAR, CUT):
        if lines.count(marker) != 1:
            raise ValueError(f"rattle/bootstrap.sh must contain exactly one line: {marker}")
    start, clear, cut = map(lines.index, (START, CLEAR, CUT))
    if not clear < start < cut:
        raise ValueError("Unexpected order of bootstrap stage markers")
    setup = [line for line in lines[:start] if line != CLEAR]
    return "\\n".join(lines[:cut]) + "\\n", "\\n".join(setup + lines[cut:]) + "\\n"

def span(seconds):
    minutes, rest = divmod(round(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours} h {minutes} min" if hours else f"{minutes} min {rest} s"

def summary(stages, end, problem, last):
    rows = ["| Stage | Time |", "|---|---|"]
    boundaries = [*stages[1:], ("", end)]
    for (name, begun), (_, finished) in zip(stages, boundaries):
        rows.append(f"| {name} | {span(finished - begun)} |")
    if problem:
        rows = [f"**{problem}**", "", "Last output:", "```text", *last, "```", "", *rows]
    return "\\n".join(rows) + "\\n"

def escaped(value):
    return value.replace("%", "%25").replace("\\r", "%0D").replace("\\n", "%0A")

def run(script, limit):
    begun = time.monotonic()
    late = []
    last = deque(maxlen=25)
    stages = [("Setup", begun)]
    process = subprocess.Popen(
        ["bash", "-c", script, str(SCRIPT)], stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, errors="replace", start_new_session=True,
    )

    def stop():
        late.append(True)
        os.killpg(process.pid, signal.SIGKILL)

    timer = threading.Timer(limit, stop)
    timer.daemon = True
    timer.start()
    for line in process.stdout:
        print(line, end="", flush=True)
        line = line.rstrip()
        if STAGE.fullmatch(line):
            stages.append((line, time.monotonic()))
        if line:
            last.append(line[:400])
    status = process.wait()
    timer.cancel()
    end = time.monotonic()
    problem = None
    if status:
        reason = "ran out of time" if late else f"stopped with status {status}"
        problem = f"{stages[-1][0]} {reason} after {span(end-stages[-1][1])}, {span(end-begun)} into this job."
    return status, problem, summary(stages, end, problem, list(last)), list(last)

def main(argv):
    if len(argv) not in (1, 2) or argv[0] not in ("first", "second"):
        raise SystemExit(__doc__.strip().splitlines()[-1])
    minutes = float(argv[1]) if len(argv) == 2 else 340
    if minutes <= 0:
        raise SystemExit("MINUTES must be positive")
    try:
        script = halves(SCRIPT.read_text(encoding="utf-8"))[argv[0] == "second"]
    except (OSError, ValueError) as error:
        message = f"Bootstrap split refused: {error}"
        print(f"::error title=Rattle bootstrap not run::{escaped(message)}")
        return 1

    status, problem, report, last = run(script, minutes * 60)
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as output:
            output.write(report)
    if problem:
        details = "\\n".join([problem, *last[-5:]])
        print("::error title=Rattle bootstrap failed::" + escaped(details))
    return 1 if status else 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
