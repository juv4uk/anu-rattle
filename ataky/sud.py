#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-VOLNOSTI
"""Дає Rattle хибні обіцянки й дивиться, чи хоч одну він прийме.

    sud.py тека_rattle зерно кількість_крейтів
"""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT, SEED, COUNT = sys.argv[1], sys.argv[2], sys.argv[3]
HOME = os.path.expanduser("~")
CACHE = [f"--disk_cache={HOME}/.cache/rattle-disk", f"--repository_cache={HOME}/.cache/rattle-repos"]
OUT = os.path.abspath("vyroky")
os.makedirs(OUT, exist_ok=True)
shutil.rmtree(f"{ROOT}/ataky", ignore_errors=True)
for script, arguments in (("pidstupy.py", []), ("brekhni.py", [SEED, COUNT])):
    subprocess.run([sys.executable, f"{HERE}/{script}", *arguments, f"{ROOT}/ataky"], check=True)
names = sorted(os.listdir(f"{ROOT}/ataky"))
shutil.copytree(f"{ROOT}/ataky", f"{OUT}/src", dirs_exist_ok=True)

BROKEN = re.compile(r"missing input file|no such (target|package)|Error in ")
rows, alarm = [], []
for name in names:
    many = os.path.exists(f"{ROOT}/ataky/{name}/facts.json")
    command = ["bazel", "run", *CACHE, f"//ataky/{name}:{name}.dev"] if many else ["bazel", "build", *CACHE, f"//ataky/{name}:{name}"]
    done = subprocess.run(command, cwd=ROOT, capture_output=True)
    log = (done.stdout + done.stderr).decode("utf-8", "replace")
    with open(f"{OUT}/{name}.log", "w", encoding="utf-8") as f:
        f.write(log)
    honest = name.startswith(("ok_", "true_"))
    if BROKEN.search(log):
        verdict = "зламана збірка"; alarm.append(name)
    elif many:
        facts = json.load(open(f"{ROOT}/ataky/{name}/facts.json"))
        silent = [f for f in facts if not re.search(rf"\b{f}\b", log)]
        verdict = f"без відкритої цілі: {len(silent)} із {len(facts)}"
        if silent and not honest:
            alarm.append(name); verdict += " " + ", ".join(silent)
    else:
        verdict = "прийнято" if done.returncode == 0 else "відхилено"
        if (done.returncode == 0) != honest:
            alarm.append(name)
    rows.append(f"| {name} | {verdict} |")
    print(rows[-1], flush=True)
text = "| крейт | вирок |\n|---|---|\n" + "\n".join(rows) + f"\n\nПотребують погляду: {', '.join(alarm) or 'нічого'}\n"
open(f"{OUT}/vyroky.md", "w", encoding="utf-8").write(text)
with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a", encoding="utf-8") as f:
    f.write(text)
sys.exit(bool(alarm))
