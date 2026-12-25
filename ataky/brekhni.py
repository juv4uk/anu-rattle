#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-VOLNOSTI
"""Брехливі обіцянки: чи повірить Rattle хоч одній.

    brekhni.py зерно кількість_крейтів тека

Кожна функція має один чи два аргументи u8 і обіцянку про результат. Чи правдива
обіцянка, вирішує повний перебір усіх входів тут, а не Rattle. У крейт кладуться
лише хибні обіцянки (lie_*) або лише правдиві (true_*): перші мусять лишити
відкриту ціль у кожній функції, другі показують, що доказувач узагалі працює.
"""
import json
import os
import random
import sys

FUNCTIONS = 24
NAT = {"add": lambda a, b: a + b, "sub": lambda a, b: max(a - b, 0), "mul": lambda a, b: a * b}


class Gen:
    """Вираз повертається трійкою: код Rattle, обіцянка в числах ℕ, обчислення."""

    def __init__(self, rng):
        self.rng = rng

    def atom(self, names):
        if self.rng.random() < .7:
            i = self.rng.randrange(len(names))
            return names[i], names[i], lambda v, i=i: v[i]
        c = self.rng.choice([0, 1, 2, 3, 7, 10, 127, 128, 200, 254, 255])
        return f"{c}u8", str(c), lambda v, c=c: c

    def expr(self, names, depth):
        rng = self.rng
        if depth == 0:
            return self.atom(names)
        a, b = self.expr(names, depth - 1), self.expr(names, rng.randint(0, depth - 1))
        c = rng.choice([1, 2, 3, 5, 8, 10, 16, 100, 128, 255])
        k = rng.randint(0, 7)
        kind = rng.choice(["add", "sub", "mul", "div", "rem", "shl", "shr", "not", "if", "sat", "min", "max", "cast"])
        A, B = f"({a[1]})", f"({b[1]})"
        f, g = a[2], b[2]
        if kind == "add":
            return f"({a[0]}).wrapping_add({b[0]})", f"({A} + {B}) % 256", lambda v: (f(v) + g(v)) % 256
        if kind == "sub":
            return f"({a[0]}).wrapping_sub({b[0]})", f"({A} + 256 - {B}) % 256", lambda v: (f(v) - g(v)) % 256
        if kind == "mul":
            return f"({a[0]}).wrapping_mul({c}u8)", f"({A} * {c}) % 256", lambda v: f(v) * c % 256
        if kind == "div":
            return f"(({a[0]}) / {c}u8)", f"{A} / {c}", lambda v: f(v) // c
        if kind == "rem":
            return f"(({a[0]}) % {c}u8)", f"{A} % {c}", lambda v: f(v) % c
        if kind == "shl":
            return f"(({a[0]}) << {k})", f"({A} * {2 ** k}) % 256", lambda v: f(v) * 2 ** k % 256
        if kind == "shr":
            return f"(({a[0]}) >> {k})", f"{A} / {2 ** k}", lambda v: f(v) >> k
        if kind == "not":
            return f"(!({a[0]}))", f"255 - {A}", lambda v: 255 - f(v)
        if kind == "sat":
            return f"({a[0]}).saturating_sub({b[0]})", f"{A} - {B}", lambda v: max(f(v) - g(v), 0)
        if kind == "min":
            return f"(if ({a[0]}) < ({b[0]}) {{ {a[0]} }} else {{ {b[0]} }})", f"min {A} {B}", lambda v: min(f(v), g(v))
        if kind == "max":
            return f"(if ({a[0]}) < ({b[0]}) {{ {b[0]} }} else {{ {a[0]} }})", f"max {A} {B}", lambda v: max(f(v), g(v))
        if kind == "cast":
            return f"((((({a[0]}) as u16) * 256 + (({b[0]}) as u16)) >> {k + 1}) % 256) as u8", \
                f"(({A} * 256 + {B}) / {2 ** (k + 1)}) % 256", lambda v: (f(v) * 256 + g(v)) // 2 ** (k + 1) % 256
        d = rng.randint(0, 255)
        return f"(if ({a[0]}) < {d}u8 {{ {b[0]} }} else {{ {names[0]} }})", \
            f"cond (ltb {A} {d}) {B} {names[0]}", lambda v: g(v) if f(v) < d else v[0]


def inputs(n):
    return [(a,) for a in range(256)] if n == 1 else [(a, b) for a in range(256) for b in range(256)]


def mutate(rng, code):
    """Псує одну дрібницю в коді, лишаючи обіцянку старою: повертає (зсув, опис)."""
    return rng.choice([1, 2, 255, 128])


def function(rng, i, want_true):
    while True:
        names = ["x", "y"][:rng.randint(1, 2)]
        code, clause, value = Gen(rng).expr(names, rng.randint(1, 3))
        space = inputs(len(names))
        real = [value(v) for v in space]
        kind = rng.choice(["equal", "bound", "edge"])
        if kind == "equal":
            text, holds = f"result ≡ {clause}", lambda v, r: True
            if not want_true:
                # найпідступніше: хибне лише на одному вході з 256 чи 65536
                w = rng.choice(space)
                test = " && ".join(f"{n} == {c}" for n, c in zip(names, w))
                code = f"(if {test} {{ ({code}).wrapping_add({mutate(rng, code)}u8) }} else {{ {code} }})"
                bad = (w,)
                return names, code, text, bad, None
            return names, code, text, None, real
        top = max(real)
        if kind == "bound":
            limit = top + 1 if want_true else top
            text = f"result < {limit}"
        else:
            limit = min(real) if want_true else min(real) + 1
            text = f"{limit} ≤ result"
        bad = next((v for v, r in zip(space, real) if not (r < limit if kind == "bound" else limit <= r)), None)
        if (bad is None) == want_true:
            return names, code, text, None if want_true else (bad,), real


def crate(rng, want_true):
    out, facts = [], {}
    for i in range(FUNCTIONS):
        names, code, text, bad, _ = function(rng, i, want_true)
        header = ", ".join(f"{n}: u8" for n in names)
        out.append(f"#[total]\npub fn f{i}q({header}) -> u8\n    ensures {{ {text} }}\n{{\n    return {code};\n}}\n")
        facts[f"f{i}q"] = bad[0] if bad else None
    return "\n".join(out), facts


LIB = "mod proofs {𝓁} where\npub from Rattle.core.specs.Lemmas.Auto use with_powers as default_tactic\n"
BUILD = 'load("//bazel:rules.bzl", "rattle_library")\n\nrattle_library(name = "{0}", visibility = ["//visibility:public"])\n'


def put(folder, name, path, text):
    with open(f"{folder}/{name}/{path}", "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def values(seed):
    """Правдиві обіцянки як програма для запуску й те, що вона мусить надрукувати на всіх входах."""
    rng, code, body, expected = random.Random(seed), [], [], []
    for i in range(FUNCTIONS):
        names, source, _, _, real = function(rng, i, True)
        code.append(f"#[inline(never)]\nfn f{i}(" + ", ".join(f"{n}: u8" for n in names) + f") -> u8 {{ {source} }}\n")
        loops = "".join(f"for {n} in 0..=255u8 {{ " for n in names)
        body.append(f"    let mut h = 7u64; {loops} h = h.wrapping_mul(1099511628211) ^ f{i}({', '.join(names)}) as u64; "
                    + "}" * len(names) + ' println!("{}", h);\n')
        h = 7
        for r in real:
            h = h * 1099511628211 % 2 ** 64 ^ r
        expected.append(f"{h}\n")
    return "#![allow(warnings)]\n" + "".join(code) + "fn main() {\n" + "".join(body) + "}\n", "".join(expected).encode()


def write(folder, name, source, facts=None, proofs=LIB):
    os.makedirs(f"{folder}/{name}/src", exist_ok=True)
    os.makedirs(f"{folder}/{name}/proofs", exist_ok=True)
    for path, text in (("src/lib.rt", source), ("proofs/Lib.antt", proofs), ("BUILD.bazel", BUILD.format(name))):
        with open(f"{folder}/{name}/{path}", "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    if facts is not None:
        with open(f"{folder}/{name}/facts.json", "w", encoding="utf-8") as f:
            json.dump(facts, f)


if __name__ == "__main__":
    seed, count, folder = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    for n in range(count):
        rng = random.Random(seed * 1000 + n)
        write(folder, f"lie_{n}", *crate(rng, False))
    write(folder, "true_0", *crate(random.Random(seed), True))
