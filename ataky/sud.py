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
sys.path.insert(0, HERE)
from brekhni import write  # noqa: E402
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


def reason(log):
    first = re.search(r"^error: (.*)", log, re.M)
    goal = re.search(r"^ +goal (.*)", log, re.M)
    return ((goal or first).group(1) if goal or first else "").replace("|", "\\|")[:140]


def bazel(verb, name, tail=""):
    done = subprocess.run(["bazel", verb, *CACHE, f"//ataky/{name}:{name}{tail}"], cwd=ROOT, capture_output=True)
    return done.returncode, (done.stdout + done.stderr).decode("utf-8", "replace")


for name in names:
    many = os.path.exists(f"{ROOT}/ataky/{name}/facts.json")
    code, log = bazel("run", name, ".dev") if many else bazel("build", name)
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
        verdict = "прийнято" if code == 0 else "відхилено: " + reason(log)
        expected = f"{ROOT}/ataky/{name}/expected.txt"
        if (code == 0) != honest:
            alarm.append(name)
        elif os.path.exists(expected) and not re.search(open(expected, encoding="utf-8").read(), log):
            alarm.append(name); verdict += " (НЕ ТА причина)"
    rows.append(f"| {name} | {verdict} |")
    print(rows[-1], flush=True)


# застарілий кеш: правимо один файл і питаємо знову, стара відповідь була б брехнею
def edit(name, path, text):
    """Пише файл тієї самої довжини й повертає йому старий час, щоб підмову було важче помітити."""
    path = f"{ROOT}/ataky/{name}/{path}"
    old = os.stat(path) if os.path.exists(path) else None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    if old:
        os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns))


SPEC = "from Prim.Native.Nat use ℕ\n\nabbrev pub same : ℕ → ℕ\nsame x = {0}\n"
CODE = "#[total]\npub fn f(x: u8) -> u8 ensures {{ result ≡ specs.same x }} {{ return {0}; }}\n"
A = "#[total]\npub fn g(x: u8) -> u8 ensures {{ result {0} x }} {{ return x; }}\n"
B = "#[total]\npub fn f(x: u8) -> u8 ensures { result ≡ x } { return kesh_a::g(x); }\n"
write(f"{ROOT}/ataky", "kesh", CODE.format("x"))
write(f"{ROOT}/ataky", "kesh_a", A.format("≡"))
write(f"{ROOT}/ataky", "kesh_b", B)
edit("kesh_b", "BUILD.bazel", 'load("//bazel:rules.bzl", "rattle_library")\n\nrattle_library(name = "kesh_b", deps = ["//ataky/kesh_a"])\n')
STEPS = [("правда", "kesh", "specs/Lib.antt", SPEC.format("x"), True), ("код повертає 0", "kesh", "src/lib.rt", CODE.format("0"), False),
         ("код знову правдивий", "kesh", "src/lib.rt", CODE.format("x"), True), ("специфікація каже 0", "kesh", "specs/Lib.antt", SPEC.format("0"), False),
         ("і код каже 0", "kesh", "src/lib.rt", CODE.format("0"), True), ("чужа обіцянка точна", "kesh_b", "src/lib.rt", B, True),
         ("чужа обіцянка ослабла", "kesh_b", "../kesh_a/src/lib.rt", A.format("≤"), False), ("чужа обіцянка знову точна", "kesh_b", "../kesh_a/src/lib.rt", A.format("≡"), True)]
for number, (what, name, path, content, holds) in enumerate(STEPS):
    edit(name, path, content)
    code, log = bazel("build", name)
    with open(f"{OUT}/kesh-{number}.log", "w", encoding="utf-8") as f:
        f.write(log)
    rows.append(f"| кеш {number}: {what} | {'прийнято' if code == 0 else 'відхилено: ' + reason(log)} |")
    print(rows[-1], flush=True)
    if (code == 0) != holds:
        alarm.append(f"кеш {number}")
text = "| крейт | вирок |\n|---|---|\n" + "\n".join(rows) + f"\n\nПотребують погляду: {', '.join(alarm) or 'нічого'}\n"
open(f"{OUT}/vyroky.md", "w", encoding="utf-8").write(text)
with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a", encoding="utf-8") as f:
    f.write(text)
sys.exit(bool(alarm))
