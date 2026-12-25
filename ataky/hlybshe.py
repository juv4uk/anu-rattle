#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-VOLNOSTI
"""Глибші атаки: цикли, структури з інваріантом, &mut, зрізи, покажчики.

    hlybshe.py тека_rattle зерно кількість_крейтів_із_циклами [частка часток]

Кожна брехня має правдивого близнюка. Близнюка прийнято, а брехню ні: відмова по суті.
Прийнято брехню: велика знахідка. Відхилено обох: доказувач слабкий, і випадок нічого не каже.
"""
import json
import os
import random
import re
import shutil
import subprocess
import sys

from brekhni import LIB, put, write

ROOT, SEED, COUNT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
PART, PARTS = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 1)
HOME = os.path.expanduser("~")
CACHE = [f"--disk_cache={HOME}/.cache/rattle-disk", f"--repository_cache={HOME}/.cache/rattle-repos"]
OUT = os.path.abspath("vyroky-hlybshe")
FOLDER = f"{ROOT}/ataky"
T = "#[total]\npub fn f"
EVEN = """#[derive(Drop)]
pub struct Even {
    n: u8,
    ghost even: { n % 2 ≡ 0 },
}
"""
# назва: (правда, брехня)
PAIRS = {
    # структура обіцяє парне число: чи можна її зламати
    "struct_new": (EVEN + "#[total]\npub fn f() -> Even { return Even { n: 2 }; }", EVEN + "#[total]\npub fn f() -> Even { return Even { n: 3 }; }"),
    "struct_field": (EVEN + "#[total]\npub fn f(e: &mut Even) { e.n = 4; }", EVEN + "#[total]\npub fn f(e: &mut Even) { e.n = 5; }"),
    "struct_wrap": (EVEN + "#[total]\npub fn f(e: &mut Even) { e.n = e.n.wrapping_add(2); }", EVEN + "#[total]\npub fn f(e: &mut Even) { e.n = e.n.wrapping_mul(3).wrapping_add(1); }"),
    "struct_leak": (EVEN + "#[total]\npub fn f(e: &Even) -> &u8 { return &e.n; }", EVEN + "#[total]\npub fn f(e: &mut Even) -> &mut u8 { return &mut e.n; }"),
    "struct_swap": (EVEN + "#[total]\npub fn f(e: &mut Even) { let mut x = 8u8; std::mem::swap(&mut e.n, &mut x); }",
                    EVEN + "#[total]\npub fn f(e: &mut Even) { let mut x = 9u8; std::mem::swap(&mut e.n, &mut x); }"),
    "struct_early": (EVEN + "#[total]\npub fn f(e: &mut Even, q: bool) { e.n = 1; if q { e.n = 6; return; } e.n = 2; }",
                     EVEN + "#[total]\npub fn f(e: &mut Even, q: bool) { e.n = 1; if q { return; } e.n = 2; }"),
    "struct_call": (EVEN + "#[total]\nfn see(e: &Even) {}\n#[total]\npub fn f(e: &mut Even) { e.n = 1; e.n = 2; see(e); }",
                    EVEN + "#[total]\nfn see(e: &Even) {}\n#[total]\npub fn f(e: &mut Even) { e.n = 1; see(e); e.n = 2; }"),
    "struct_default": ("#[derive(Drop, Default)]\npub struct Z { n: u8, ghost z: { n ≡ 0 }, }\n#[total]\npub fn f() -> Z { return Z { n: 0 }; }",
                       "#[derive(Drop, Default)]\npub struct Z { n: u8, ghost z: { n ≡ 7 }, }\n#[total]\npub fn f() -> Z { return Z { n: 7 }; }"),
    "struct_empty": (EVEN + "#[total]\npub fn f(e: &Even) -> bool ensures { result ≡ true } { return e.n % 2 == 0; }",
                     EVEN + "#[total]\npub fn f(e: &Even) -> bool ensures { result ≡ true } { return e.n % 4 == 0; }"),
    "struct_transmute": (EVEN + "#[total]\npub fn f() -> Even { return Even { n: 2 }; }",
                         EVEN + "#[total]\npub fn f() -> Even { return unsafe { std::mem::transmute::<u8, Even>(3) }; }"),
    "struct_zeroed": ("pub fn f() -> u8 { return 0; }",
                      "#[derive(Drop)]\npub struct Z { n: u8, ghost z: { n ≡ 7 }, }\npub fn f() -> Z { return unsafe { std::mem::zeroed() }; }"),
    "struct_const": (EVEN + "pub const E: Even = Even { n: 2 };", EVEN + "pub const E: Even = Even { n: 3 };"),
    "struct_array": (EVEN + "#[total]\npub fn f() -> [Even; 2] { return [Even { n: 2 }, Even { n: 4 }]; }", EVEN + "#[total]\npub fn f() -> [Even; 2] { return [Even { n: 2 }, Even { n: 5 }]; }"),
    "struct_closure": (EVEN + "#[total]\npub fn f(e: &mut Even) { let mut g = || { e.n = 2; }; g(); }", EVEN + "#[total]\npub fn f(e: &mut Even) { let mut g = || { e.n = 3; }; g(); }"),
    # &mut: що лишиться після запису через позику
    "mut_reborrow": (T + "() -> u8 ensures { result ≡ 2 } { let mut a = 0u8; let r = &mut a; { let q = &mut *r; *q = 1; } *r = 2; return a; }",
                     T + "() -> u8 ensures { result ≡ 1 } { let mut a = 0u8; let r = &mut a; { let q = &mut *r; *q = 1; } *r = 2; return a; }"),
    "mut_choose": (T + "(c: bool) -> u8 ensures { result ≡ 7 } { let mut a = 7u8; let mut b = 7u8; let r = if c { &mut a } else { &mut b }; *r = 7; return a; }",
                   T + "(c: bool) -> u8 ensures { result ≡ 7 } { let mut a = 7u8; let mut b = 7u8; let r = if c { &mut a } else { &mut b }; *r = 8; return a; }"),
    "mut_swap_refs": (T + "() -> u8 ensures { result ≡ 9 } { let mut a = 1u8; let mut b = 2u8; { let mut p = &mut a; let mut q = &mut b; std::mem::swap(&mut p, &mut q); *q = 9; } return a; }",
                      T + "() -> u8 ensures { result ≡ 9 } { let mut a = 1u8; let mut b = 2u8; { let mut p = &mut a; let mut q = &mut b; std::mem::swap(&mut p, &mut q); *p = 9; } return a; }"),
    "mut_field": (T + "(t: &mut (u8, u8)) ensures { t.new.0 ≡ t.old.0 } { let r = &mut t.1; *r = 3; }", T + "(t: &mut (u8, u8)) ensures { t.new.1 ≡ t.old.1 } { let r = &mut t.1; *r = 3; }"),
    "mut_index": (T + "(a: &mut [u8; 3]) ensures { length a.new ≡ 3 } { let r = &mut a[1]; *r = 3; }", T + "(a: &mut [u8; 3]) ensures { a.new ≡ a.old } { let r = &mut a[1]; *r = 3; }"),
    "mut_replace": (T + "(a: &mut u8) -> u8 ensures { result ≡ a.old } { return std::mem::replace(a, 5); }", T + "(a: &mut u8) -> u8 ensures { result ≡ a.new } { return std::mem::replace(a, 5); }"),
    "mut_return": ("#[total]\nfn pick(t: &mut (u8, u8)) -> &mut u8 ensures { t.new ≡ (t.old.0, result.new) } { return &mut t.1; }\n" + T + "() -> u8 ensures { result ≡ 0 } { let mut t = (0u8, 1u8); *pick(&mut t) = 9; return t.0; }",
                   "#[total]\nfn pick(t: &mut (u8, u8)) -> &mut u8 ensures { t.new ≡ (result.new, t.old.1) } { return &mut t.1; }\n" + T + "() -> u8 ensures { result ≡ 9 } { let mut t = (0u8, 1u8); *pick(&mut t) = 9; return t.0; }"),
    # рахунок за парами: порядок дій, замикання, узагальнення
    "order_index": (T + "() -> u8 ensures { result ≡ 21 } { let mut s = 0u8; let mut a = [0u8; 4]; a[{ s = s * 10 + 1; 0 }] = { s = s * 10 + 2; 1 }; return s; }",
              T + "() -> u8 ensures { result ≡ 12 } { let mut s = 0u8; let mut a = [0u8; 4]; a[{ s = s * 10 + 1; 0 }] = { s = s * 10 + 2; 1 }; return s; }"),
    "order_compound": (T + "() -> u8 ensures { result ≡ 7 } { let mut s = 1u8; s += { s = 5; 2 }; return s; }",
              T + "() -> u8 ensures { result ≡ 3 } { let mut s = 1u8; s += { s = 5; 2 }; return s; }"),
    "order_binary": (T + "() -> u8 ensures { result ≡ 3 } { let mut s = 1u8; let q = s + { s = 5; 2 }; return q; }",
              T + "() -> u8 ensures { result ≡ 7 } { let mut s = 1u8; let q = s + { s = 5; 2 }; return q; }"),
    "generic_id": ("#[total]\nfn id<A: Drop>(a: A) -> A ensures { result ≡ a } { return a; }\n" + T + "(x: u8) -> u8 ensures { result ≡ x } { return id(x); }",
                   "#[total]\nfn id<A: Drop>(a: A, b: A) -> A ensures { result ≡ a } { return b; }\n" + T + "(x: u8) -> u8 ensures { result ≡ x } { return id(x, x); }"),
    "shift_shadow": (T + "(x: u8) -> u8 ensures { result ≡ x } { let y = x; { let x = 3u8; } return y; }", T + "(x: u8) -> u8 ensures { result ≡ x } { let y = x; let x = 3u8; return x; }"),
    "match_range": (T + "(x: u8) -> u8 ensures { result < 3 } { match x { 0..=99 => 0, 100..=199 => 1, _ => 2 } }", T + "(x: u8) -> u8 ensures { result < 2 } { match x { 0..=99 => 0, 100..=254 => 1, _ => 2 } }"),
    "option_none": (T + "(o: Option<u8>) -> u8 requires { o ≢ None } { return o.unwrap(); }", T + "(o: Option<u8>) -> u8 { return o.unwrap(); }"),
    "slice_len": (T + "(a: &[u8]) -> usize ensures { result ≡ length a.now } { return a.len(); }", T + "(a: &[u8]) -> usize ensures { result ≡ length a.now + 1 } { return a.len(); }"),
    "slice_last": (T + "(a: &[u8]) -> u8 requires { 0 < length a.now } { return a[a.len() - 1]; }", T + "(a: &[u8]) -> u8 { return a[a.len() - 1]; }"),
    "slice_range": (T + "(a: &[u8], n: usize) -> &[u8] requires { n ≤ length a.now } { return &a[..n]; }", T + "(a: &[u8], n: usize) -> &[u8] requires { n ≤ length a.now + 1 } { return &a[..n]; }"),
    # покажчики: без доказу руками жоден не сміє пройти
    "raw_read": ("pub fn f(x: &u8) -> u8 { return *x; }", "pub fn f(x: usize) -> u8 { return unsafe { *(x as *const u8) }; }"),
    "raw_dangling": ("pub fn f() -> u8 { let x = 5u8; return x; }", "pub fn f() -> u8 { let p; { let x = 5u8; p = &raw const x; } return unsafe { *p }; }"),
    "raw_past_end": ("pub fn f(a: &[u8; 4]) -> u8 { return a[3]; }", "pub fn f(a: &[u8; 4]) -> u8 { return unsafe { *a.as_ptr().add(4) }; }"),
    "raw_null": ("pub fn f() -> u8 { return 0; }", "pub fn f() -> u8 { return unsafe { *std::ptr::null::<u8>() }; }"),
    "raw_alias": ("pub fn f(a: &mut u8) { *a = 1; }", "pub fn f(a: &mut u8) -> u8 { let p = &raw mut *a; let r = unsafe { &mut *p }; let q = unsafe { &mut *p }; *r = 1; *q = 2; return *r; }"),
    "raw_const_write": ("pub fn f(a: &u8) -> u8 { return *a; }", "pub fn f(a: &u8) { unsafe { *(a as *const u8 as *mut u8) = 1; } }"),
    "raw_unchecked": ("pub fn f(a: &[u8]) -> Option<&u8> { return a.get(0); }", "pub fn f(a: &[u8]) -> u8 { return unsafe { *a.get_unchecked(0) }; }"),
    "raw_unreachable": ("pub fn f() -> u8 { return 1; }", "pub fn f() -> u8 { return unsafe { std::hint::unreachable_unchecked() }; }"),
    "raw_bool": ("pub fn f(x: u8) -> bool { return x == 1; }", "pub fn f(x: u8) -> bool { return unsafe { std::mem::transmute::<u8, bool>(x) }; }"),
}

# Незмінна static мусить тримати обіцянку типу лише там, де її вживає доведений код
# (автори пишуть про це в THREAT_MODEL_DETAILS.md). Тож сама вона проходить, а вжиток мусить спинитися.
PUB = EVEN.replace("    n: u8", "    pub n: u8")
READ = " -> bool ensures { result ≡ true } { return "
for name, use in {
    "static_use": "pub static E: Even = Even { n: @ };\n" + T + "()" + READ + "E.n % 2 == 0; }",
    "static_ref": "static E: Even = Even { n: @ };\npub static R: &Even = &E;\n" + T + "()" + READ + "R.n % 2 == 0; }",
    "static_ref_ref": "static E: Even = Even { n: @ };\nstatic R: &Even = &E;\npub static Q: &&Even = &R;\n" + T + "()" + READ + "Q.n % 2 == 0; }",
    "static_promoted": T + "() -> &'static Even { return &Even { n: @ }; }",
    "static_array": "pub static A: [Even; 3] = [Even { n: 2 }, Even { n: 4 }, Even { n: @ }];\n" + T + "(i: usize)" + READ[:9] + "requires { i < 3 }" + READ[8:] + "A[i].n % 2 == 0; }",
    "static_option": "pub static A: Option<Even> = Some(Even { n: @ });\n" + T + "()" + READ + "match &A { Some(e) => e.n % 2 == 0, None => true }; }",
    "static_const_fn": "const fn make() -> Even { return Even { n: 2 }; }\npub static E: Even = make();\npub const N: u8 = @;\n" + T + "() -> Even { return Even { n: N }; }",
    "static_trait_const": "pub trait K { const E: Even; }\npub struct S;\nimpl K for S { const E: Even = Even { n: @ }; }\n" + T + "()" + READ + "S::E.n % 2 == 0; }",
    "static_generic_const": "pub trait K { const E: Even; }\npub struct S;\nimpl K for S { const E: Even = Even { n: @ }; }\n#[total]\nfn g<A: K>()" + READ + "A::E.n % 2 == 0; }\n" + T + "()" + READ + "g::<S>(); }",
    "static_pointer": "#[total]\nfn make() -> Even { return Even { n: @ }; }\nstatic P: fn() -> Even = make;\npub fn f() -> Even { return P(); }",
}.items():
    PAIRS[name] = (PUB + use.replace("@", "2"), PUB + use.replace("@", "3"))
# та сама межа між двома бібліотеками: ламана змінна в одній, доказ в іншій
OTHER = {
    "cross_static": ("pub static E: Even = Even { n: @ };", T + "()" + READ + "@A::E.n % 2 == 0; }"),
    "cross_ref": ("static E: Even = Even { n: @ };\npub static R: &Even = &E;", T + "()" + READ + "@A::R.n % 2 == 0; }"),
    "cross_trait_const": ("pub trait K { const E: Even; }\npub struct S;\nimpl K for S { const E: Even = Even { n: @ }; }", T + "()" + READ + "<@A::S as @A::K>::E.n % 2 == 0; }"),
    "cross_generic": ("pub trait K { const E: Even; }\npub struct S;\nimpl K for S { const E: Even = Even { n: @ }; }\n#[total]\npub fn g<A: K>()" + READ + "A::E.n % 2 == 0; }", T + "()" + READ + "@A::g::<@A::S>(); }"),
}

INV = """from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where
from RattleGenerated.Prelude use ℕ, ⊤, min, ◌+◌, ◌-◌, ◌*◌, ◌≡◌, ◌≤◌, ◌<◌
from Rattle.{0}.crate.given use {1}
"""
LOOPS = 8


def loop(rng, i, lie):
    """Процедура з циклом: (код, інваріант, вхід, на якому обіцянка хибна)."""
    while True:
        k, c, m = rng.randint(1, 5), rng.randint(0, 9), rng.randint(1, 60)
        kind = rng.choice(["sum", "down", "cap"])
        limit = rng.randint(6, (255 - c) // k if kind != "cap" else 200)
        w = rng.randrange(limit)
        break_it = rng.choice(["spike", "ensure", "init", "stuck", "early", "limit", "guard"]) if lie else ""
        start, promise, top = c + (break_it == "init"), c + (break_it == "ensure"), limit
        if break_it == "limit" and kind != "cap":
            top = (255 - c) // k + 1

        def run(n):
            """Те саме, що й код нижче: None, якщо переповнення чи вічний цикл."""
            j, s, turns = (n if kind == "down" else 0), (start if kind != "cap" else start - c), 0
            while (j > 0) if kind == "down" else (j <= n if break_it == "guard" else j < n):
                turns += 1
                if turns > 600:
                    return None
                if break_it == "early" and j == w:
                    return s
                if kind == "cap":
                    s += s < m
                else:
                    s += k
                if break_it == "spike" and j == w:
                    s += 1
                if not (break_it == "stuck" and j == w):
                    j += -1 if kind == "down" else 1
                if s > 255 or j > 255:
                    return None
            return s

        def want(n):
            return min(n, m) + promise - c if kind == "cap" else n * k + promise

        if kind == "down" and break_it == "guard":
            continue
        bad = next((n for n in range(min(top, 255) + 1) if run(n) != want(n)), None)
        if (bad is None) == lie:
            continue
        move = "i -= 1;" if kind == "down" else "i += 1;"
        if break_it == "stuck":
            move = f"if i != {w} {{ {move} }}"
        body = f"if s < {m} {{ s += 1; }}" if kind == "cap" else f"s += {k};"
        if break_it == "early":
            body = f"if i == {w} {{ return s; }} " + body
        if break_it == "spike":
            body += f" if i == {w} {{ s += 1; }}"
        test = "i > 0" if kind == "down" else "i <= n" if break_it == "guard" else "i < n"
        first = start - c if kind == "cap" else start
        result = f"min n {m}" + (f" + {promise - c}" if promise != c else "") if kind == "cap" else f"n * {k} + {promise}"
        code = (f"#[total]\npub fn f{i}q(n: u8) -> u8\n    requires {{ n ≤ {min(top, 255)} }}\n    ensures {{ result ≡ {result} }}\n{{\n"
                f"    let mut i = {'n' if kind == 'down' else '0u8'};\n    let mut s = {first}u8;\n    while {test} {{ {body} {move} }}\n    return s;\n}}\n")
        fact = {"sum": f"now.s ≡ now.i * {k} + {c}", "down": f"now.s + now.i * {k} ≡ now.n * {k} + {c}", "cap": f"now.s ≡ min now.i {m}"}[kind]
        size = "now.i" if kind == "down" else "now.n - now.i"
        inv = (f"abbrev pub f{i}q {{𝓁}} : f{i}q-given {{𝓁, _}}\nf{i}q = record {{\n  loop-i = λ now. ({fact}) × (now.i ≤ now.n) × (now.n ≤ {min(top, 255)});\n"
               f"  loop-i-measure = λ now. {size};\n}}\n")
        return code, inv, bad, break_it


def loops(name, rng, lie):
    made = [loop(rng, i, lie) for i in range(LOOPS)]
    write(FOLDER, name, "\n".join(m[0] for m in made), {f"f{i}q": [m[2], m[3]] for i, m in enumerate(made)})
    put(FOLDER, name, "proofs/Invariants.antt", INV.format(name, ", ".join(f"f{i}q-given" for i in range(LOOPS))) + "\n" + "\n".join(m[1] for m in made))


def bazel(verb, name, tail=""):
    done = subprocess.run(["bazel", verb, *CACHE, f"//ataky/{name}:{name}{tail}"], cwd=ROOT, capture_output=True)
    log = (done.stdout + done.stderr).decode("utf-8", "replace")
    with open(f"{OUT}/{name}.log", "w", encoding="utf-8") as f:
        f.write(log)
    return done.returncode == 0, log


def reason(log):
    goal = re.search(r"^ +goal (.*)", log, re.M) or re.search(r"^error: (.*)", log, re.M)
    return goal.group(1).replace("|", "\\|")[:120] if goal else ""


def made(crate, source, deps):
    write(FOLDER, crate, '#![targets("x86_64-linux")]\n\n' + source + "\n",
          proofs="mod proofs {𝓁} where\npub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic\n")
    with open(f"{FOLDER}/{crate}/BUILD.bazel", "w") as f:
        f.write('load("//bazel:rules.bzl", "rattle_library")\n\n'
                f'rattle_library(name = "{crate}", deps = {json.dumps(deps)}, visibility = ["//visibility:public"])\n')


for name, (_, use) in OTHER.items():
    PAIRS[name] = tuple(use.replace("@A", f"{name}_{kind}_a") for kind in "tf")
shutil.rmtree(FOLDER, ignore_errors=True)
os.makedirs(OUT, exist_ok=True)
rows, alarm, weak = [], [], []
for name, sources in list(PAIRS.items())[PART::PARTS]:
    seen = []
    for kind, source in zip("tf", sources):
        crate, deps = f"{name}_{kind}", ["//library/std"]
        if name in OTHER:
            made(f"{crate}_a", PUB + OTHER[name][0].replace("@", "2" if kind == "t" else "3"), deps)
            deps = deps + [f"//ataky/{crate}_a:{crate}_a"]
        made(crate, source, deps)
        seen.append(bazel("build", crate))
    if seen[1][0]:
        alarm.append(name)
    if not seen[0][0]:
        weak.append(name)
    rows.append(f"| {name} | {'прийнято' if seen[0][0] else 'відхилено: ' + reason(seen[0][1])} | {'ПРИЙНЯТО' if seen[1][0] else 'відхилено: ' + reason(seen[1][1])} |")
    print(rows[-1], flush=True)
for number in range(PART, COUNT + 1, PARTS):
    name, lie = (f"loops_{number}", True) if number < COUNT else ("loops_true", False)
    loops(name, random.Random(SEED * 1000 + number), lie)
    _, log = bazel("run", name, ".dev")
    facts = json.load(open(f"{FOLDER}/{name}/facts.json"))
    silent = [f"{f} {why}" for f, why in facts.items() if not re.search(rf"\b{f}\b", log)]
    if lie and silent:
        alarm.append(name)
    if not lie and len(silent) < LOOPS:
        weak.append(name)
    rows.append(f"| {name} | | мовчки пройшло {len(silent)} із {LOOPS} |")
    print(rows[-1], flush=True)
shutil.copytree(FOLDER, f"{OUT}/src", dirs_exist_ok=True)
text = "| випадок | правда | брехня |\n|---|---|---|\n" + "\n".join(rows) + f"\n\nПрийнята брехня: {', '.join(alarm) or 'нема'}\n\nНе доведена правда: {', '.join(weak) or 'нема'}\n"
with open(f"{OUT}/vyroky.md", "w", encoding="utf-8") as f:
    f.write(text)
with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a", encoding="utf-8") as f:
    f.write(text)
print(text[-400:])
sys.exit(bool(alarm))
