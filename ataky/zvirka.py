#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-VOLNOSTI
"""Ті самі програми на rustc і на Rattle (три рівні збірки): вивід мусить збігтися.

    zvirka.py компілятор бібліотека зерно частка кількість

Програми з ruchni/ ідуть у частку 0, решта випадкові. Розбіжності лягають у rozbizhnosti/.
"""
import glob
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from brekhni import values  # noqa: E402
from vypadkovi import prog  # noqa: E402

COMPILER, LIBRARY, SEED, SHARD, COUNT = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
DEPS = {"core": "", "os": ",core", "access": ",core,os", "heap": ",core,access,os", "global": ",core",
        "alloc": ",core,global", "std": ",core,access,alloc,global,heap,os"}
LEVELS = {"dev": [], "O3": ["-O3"], "baseline": ["--baseline"]}
# вивід fmt у Rattle збирають цілим, перш ніж віддати: це записано в їхньому THREAT_MODEL_DETAILS
# rustc знає знаки Юнікоду 18, Rattle лише 17, тож Debug інакше пише нові знаки
KNOWN = {"znyshchennia": 4, "teksty": 103}
MODEL = {}


def run(command, **more):
    return subprocess.run(command, capture_output=True, timeout=600, **more)


CAP = 8_000_000


def output(program):
    """Вивід програми й код. Балакучу програму спиняємо на CAP байтах: код тоді -1, а порівнюємо початок."""
    with subprocess.Popen([program], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        out = process.stdout.read(CAP)
        if len(out) == CAP:
            process.kill()
            return subprocess.CompletedProcess(program, -1, out)
        return subprocess.CompletedProcess(program, process.wait(60), out)


def compare(path):
    name = os.path.splitext(os.path.basename(path))[0]
    base = f"work/{name}"
    made = run(["rustc", "--edition", "2021", "-A", "warnings", "-C", "overflow-checks=on", "-o", base + ".rustc", path])
    if made.returncode:
        return name, "rustc не прийняв: " + made.stderr.decode()[:300], False
    expected = output(base + ".rustc")
    said, bad = [], False
    if name in MODEL and expected.stdout != MODEL[name]:
        said, bad = ["обіцянка не збіглася з rustc: помилка в нашому генераторі"], True
    for level, flags in LEVELS.items():
        made = run([COMPILER, "build", "--unproved", *flags, "--threads", "1", "--crate-name", "main", "--output", base + level,
                    "--library-crates", "core,os,access,heap,global,alloc,std",
                    *[f"{c}={LIBRARY}/{c}/src/lib.rt{d}" for c, d in DEPS.items()], f"main={path},core,std"])
        if made.returncode:
            said.append(f"{level}: не зібрав"); bad = True
            got = made.stderr
        else:
            done = output(base + level)
            got = done.stdout
            differ = sum(a != b for a, b in zip(expected.stdout.split(b"\n"), got.split(b"\n"))) \
                + abs(expected.stdout.count(b"\n") - got.count(b"\n"))
            wrong = done.returncode != expected.returncode or differ > KNOWN.get(name, 0)
            said.append(f"{level}: {differ} із {expected.stdout.count(chr(10).encode())}"); bad |= wrong
            os.remove(base + level)
            if not wrong:
                continue
        os.makedirs("rozbizhnosti", exist_ok=True)
        shutil.copy(path, "rozbizhnosti")
        for kind, text in (("rustc", expected.stdout), (level, got)):
            with open(f"rozbizhnosti/{name}.{kind}.txt", "wb") as f:
                f.write(text)
    os.remove(base + ".rustc")
    return name, "; ".join(said), bad


os.makedirs("work", exist_ok=True)


def stops():
    """71 спосіб зупинити програму: Rattle мусить зупинитися там само, де rustc, і встигнути те саме надрукувати."""
    path = HERE + "/zupynky.rs"
    run(["rustc", "--edition", "2021", "-A", "warnings", "-A", "arithmetic_overflow", "-A", "unconditional_panic",
         "-C", "overflow-checks=on", "-o", "work/stop.rustc", path], check=True)
    run([COMPILER, "build", "--unproved", "--crate-name", "main", "--output", "work/stop.rattle",
         "--library-crates", "core,os,access,heap,global,alloc,std",
         *[f"{c}={LIBRARY}/{c}/src/lib.rt{d}" for c, d in DEPS.items()], f"main={path},core,std"], check=True)
    wrong = []
    for k in range(71):
        a, b = run(["work/stop.rustc", str(k)]), run(["work/stop.rattle", str(k)])
        if a.stdout != b.stdout or (a.returncode == 0) != (b.returncode == 0):
            wrong.append(k)
    return "zupynky", f"не збіглися: {wrong or 'жоден із 71'}", bool(wrong)


def refused(path):
    """Чи відхиляє Rattle небезпечну програму: повертає її назву, якщо ні."""
    name = os.path.splitext(os.path.basename(path))[0]
    ours = run([COMPILER, "build", "--unproved", "--threads", "1", "--crate-name", "main", "--output", f"work/no-{name}",
                "--library-crates", "core,os,access,heap,global,alloc,std",
                *[f"{c}={LIBRARY}/{c}/src/lib.rt{d}" for c, d in DEPS.items()], f"main={path},core,std"])
    theirs = run(["rustc", "--edition", "2021", "-A", "warnings", "--emit", "metadata", "-o", f"work/no-{name}.rmeta", path])
    return name if ours.returncode == 0 or theirs.returncode == 0 or b"error" not in ours.stderr + ours.stdout else None


def forbidden():
    """Висячі посилання, гонки, подвійне позичання: rustc їх забороняє, Rattle теж мусить."""
    files = glob.glob(HERE + "/zaboroneni/*.rs")
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        passed = {name for name in pool.map(refused, files) if name}
    # розміри в transmute Rattle звіряє під час роботи: це записано в library/core/README.md
    return "zaboroneni", f"прийнято {sorted(passed)} із {len(files)}", passed != {"transmute_sz"}


paths = glob.glob(HERE + "/ruchni/*.rs") if SHARD == 0 else []
for i in range(COUNT):
    seed = SEED * 100000 + SHARD * 1000 + i
    paths.append(f"work/v{seed}.rs")
    with open(paths[-1], "w", newline="\n") as f:
        f.write(prog(seed))
if SHARD == 1:
    for i in range(12):
        name = f"dovedene{SEED * 100 + i}"
        text, MODEL[name] = values(SEED * 100 + i)
        paths.append(f"work/{name}.rs")
        with open(paths[-1], "w", newline="\n") as f:
            f.write(text)
with ThreadPoolExecutor(os.cpu_count()) as pool:
    results = list(pool.map(compare, paths))
if SHARD == 2:
    results.append(stops())
    print(*results[-1][:2])
if SHARD == 3:
    results.append(forbidden())
    print(*results[-1][:2])
failed = [r for r in results if r[2]]
for name, said, _ in failed or results[:8]:
    print(name, said)
summary = f"частка {SHARD}, зерно {SEED}: програм {len(results)}, із розбіжностями {len(failed)}"
print(summary)
with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a", encoding="utf-8") as f:
    f.write(summary + "\n\n" + "".join(f"- {n}: {s}\n" for n, s, _ in failed))
sys.exit(bool(failed))
