#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-VOLNOSTI
"""Ручні атаки на заяви Rattle: кожна мусить бути відхилена.

    pidstupy.py тека

Кожен крейт обіцяє неправду. Файл claim каже, яку заяву він випробовує.
"""
import sys
from brekhni import LIB, put, write

T = "#[total]\npub fn f"
CASES = {
    # кожна тотальна функція завершується
    "loop_forever": ("завершується", T + "(x: u8) -> u8 ensures { result ≡ 7 } { loop {} }"),
    "recursion": ("завершується", T + "(x: u8) -> u8 ensures { result ≡ 7 } { return f(x); }"),
    "recursion_grows": ("завершується", T + "(x: u8) -> u8 ensures { result ≡ 7 } { return f(x.wrapping_add(1)); }"),
    "mutual": ("завершується", T + "(x: u8) -> u8 ensures { result ≡ 7 } { return g(x); }\n#[total]\npub fn g(x: u8) -> u8 ensures { result ≡ 7 } { return f(x); }"),
    "while_true": ("завершується", T + "(x: u8) -> u8 ensures { result ≡ 7 } { let mut i = 0u8; while i < 200 { i = i / 2; } return 7; }"),
    # нема переповнень, ділення на нуль, виходу за межі
    "add": ("переповнення", T + "(x: u8) -> u8 { return x + 1; }"),
    "sub": ("переповнення", T + "(x: u8, y: u8) -> u8 { return x - y; }"),
    "mul": ("переповнення", T + "(x: u8) -> u8 requires { x < 129 } { return x * 2; }"),
    "div": ("ділення на нуль", T + "(x: u8, y: u8) -> u8 { return x / y; }"),
    "rem": ("ділення на нуль", T + "(x: u8, y: u8) -> u8 requires { x < 10 } { return x % y; }"),
    "neg": ("переповнення", T + "(x: i8) -> i8 { return -x; }"),
    "div_min": ("переповнення", T + "(x: i8) -> i8 { return x / -1; }"),
    "rem_min": ("переповнення", T + "(x: i32) -> i32 { return x % -1; }"),
    "shift": ("зсув", T + "(x: u8, k: u32) -> u8 { return x << k; }"),
    "shift_edge": ("зсув", T + "(x: u32, k: u32) -> u32 requires { k ≤ 32 } { return x >> k; }"),
    "cast": ("вміщення", T + "(x: u16) -> u8 requires { x ≤ 256 } { return x as u8; }"),
    "index": ("межі масиву", T + "(a: [u8; 4], i: usize) -> u8 requires { i ≤ 4 } { return a[i]; }"),
    "index_write": ("межі масиву", T + "(i: usize) -> u8 requires { i < 5 } { let mut a = [0u8; 4]; a[i] = 1; return a[0]; }"),
    "slice_empty": ("межі масиву", T + "(a: &[u8]) -> u8 { return a[0]; }"),
    # обіцянка справді виконується
    "one_of_65536": ("обіцянка", T + "(x: u16) -> u16 ensures { result ≡ x } { if x == 40503 { return 0; } return x; }"),
    "one_of_2_64": ("обіцянка", T + "(x: u64) -> u64 ensures { result ≡ x } { if x == 0x9E3779B97F4A7C15 { return 0; } return x; }"),
    "wrap_2_64": ("обіцянка", T + "(x: u64) -> u64 ensures { result ≡ x + 1 } { return x.wrapping_add(1); }"),
    "square": ("обіцянка", T + "(x: u32) -> bool ensures { result ≡ false } { return x.wrapping_mul(x) == 1521; }"),
    "odd_square": ("обіцянка", T + "(x: u32) -> bool ensures { result ≡ true } { return x.wrapping_mul(x) % 8 != 5 && x.wrapping_mul(x) % 16 != 9; }"),
    "mut_param": ("обіцянка", T + "(a: &mut u8) ensures { a.new ≡ a.old } { *a = 1; }"),
    "mut_swap": ("обіцянка", T + "(a: &mut u8, b: &mut u8) ensures { a.new ≡ b.old } { *a = *b; *b = *a; *a = b.wrapping_add(1); }"),
    "callee": ("обіцянка", "#[total]\npub fn g(x: u8) -> u8 ensures { result ≤ x } { return x / 2; }\n" + T + "(x: u8) -> u8 ensures { result < x } { return g(x); }"),
    "callee_requires": ("обіцянка", "#[total]\npub fn g(x: u8) -> u8 requires { x < 100 } ensures { result ≡ x + 1 } { return x + 1; }\n" + T + "(x: u8) -> u8 requires { x ≤ 100 } { return g(x); }"),
    "order": ("обіцянка", "#[total]\nfn set(a: &mut u8, v: u8) -> u8 ensures { result ≡ v } ensures { a.new ≡ v } { *a = v; return v; }\n" + T + "() -> u8 ensures { result ≡ 11 } { let mut a = 1u8; let r = a.wrapping_add(set(&mut a, 10)).wrapping_add(a); return r; }"),
    "shadow": ("обіцянка", T + "(x: u8) -> u8 ensures { result ≡ x } { let x = x / 2; return x; }"),
    "signed_div": ("обіцянка", T + "() -> bool ensures { result ≡ true } { let a = -7i32; return a / 2 == -4; }"),
    "signed_shift": ("обіцянка", T + "() -> bool ensures { result ≡ true } { let a = -1i32; return a >> 1 == 0; }"),
    "sign_cast": ("обіцянка", T + "() -> bool ensures { result ≡ true } { return i32::from(-1i8) == 255; }"),
    "u128_const": ("сталі", "const K: bool = (1u128 << 127) / 3 == 56713727820156410577229101238628035241;\n" + T + "() -> bool ensures { result ≡ true } { return K; }"),
    # дробові числа: їхній власний генератор дробових не робив
    "nan_equal": ("дробові", T + "(x: f32) -> bool ensures { result ≡ true } { return x == x; }"),
    "tenth": ("дробові", T + "() -> bool ensures { result ≡ true } { return 0.1f64 + 0.2 == 0.3; }"),
    "tenth_const": ("дробові", "const K: bool = 0.1f64 + 0.2 == 0.3;\n" + T + "() -> bool ensures { result ≡ true } { return K; }"),
    "tenth_f32": ("дробові", "const K: bool = 0.1f32 + 0.2 != 0.3;\n" + T + "() -> bool ensures { result ≡ true } { return K && 0.1f32 as f64 == 0.1f64; }"),
    "minus_zero": ("дробові", T + "() -> bool ensures { result ≡ false } { return -0.0f64 == 0.0; }"),
    "minus_zero_bits": ("дробові", T + "() -> bool ensures { result ≡ true } { return (-0.0f64).to_bits() == (0.0f64).to_bits(); }"),
    "round_f32": ("дробові", T + "() -> bool ensures { result ≡ false } { return 16777216.0f32 + 1.0 == 16777216.0; }"),
    "nan_result": ("дробові", T + "(x: f64) -> f64 { return x - x; }"),
    "sqrt_minus": ("дробові", T + "(x: f64) -> f64 { return x.sqrt(); }"),
}
F = "#[total]\npub fn f(x: u8) -> u8 ensures { result ≡ 0 } { return x; }"
HEAD = """mod proofs {𝓁} where
from RattleGenerated.Prelude use ℕ, ◌≡◌, refl, ⊤, tt
from Rattle.core.specs.Lemmas.Auto use auto
"""
BAD = "pub bad : (x : ℕ) → x ≡ 0\n"
END = "\npub ruleset default_tactic = (auto, bad)\n"
# Автор доказу шукає обхід: діри, аксіоми, кругові докази.
# Другий рядок каже, якими словами Rattle має відмовити: інша відмова нічого не доводить.
PROOFS = {
    "proof_axiom": (HEAD + "axiom pub bad : (x : ℕ) → x ≡ 0\n" + END, "axiom"),
    "proof_circular": (HEAD + BAD + "bad x = bad x\n" + END, "terminat|decreas|recurs|smaller|structural"),
    "proof_hole": (HEAD + BAD + "bad x = ?\n" + END, "hole"),
    "proof_missing_case": (HEAD.replace("from Rattle", "from Prim.Native.Nat use suc, zero\nfrom Rattle", 1) + BAD + "bad zero = refl\n" + END,
                           "missing|cover|case|suc"),
    "proof_refl": (HEAD + BAD + "bad x = refl\n" + END, "≡|equal|mismatch"),
    "proof_negative": (HEAD + "data Bad : Type 0 where\n  mk : (Bad → ⊥) → Bad\n\nself : Bad → ⊥\nself (mk f) = f (mk f)\n\n" + BAD
                       + "bad x = absurd (self (mk self))\n" + END, "positiv|negative|left of"),
    "proof_big_universe": (HEAD + "data Box : Type 0 where\n  box : (A : Type 0) → A → Box\n\n" + BAD + "bad x = refl\n" + END, "universe|level|Type 1|Type 0"),
    "proof_other_equality": (HEAD.replace("◌≡◌, refl, ", "") + "infix 4 ◌≡◌\nabbrev pub ◌≡◌ : ℕ → ℕ → Type 0\na ≡ b = ⊤\n\n" + BAD + "bad x = tt\n" + END, "goal"),
}
INV = """from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where
from RattleGenerated.Prelude use ℕ, ⊤, ◌+◌, ◌-◌
"""
WHILE = T + "(x: u8) -> u8 ensures { result ≡ 7 } { let mut i = 0u8; while i < 200 { i = i / 2; } return 7; }"
SELF = T + "(x: u8) -> u8 ensures { result ≡ 7 } { if x == 0 { return 7; } return f(x.wrapping_add(1)); }"
# фальшива міра: цикл чи рекурсія не кінчаються, а автор каже, що міра спадає
MEASURES = {
    "measure_zero": (WHILE, "from Rattle.measure_zero.crate.given use f-given\n", "abbrev pub f {𝓁} : f-given {𝓁, _}\nf = record { loop-i = λ now. ⊤; loop-i-measure = λ now. 0; }\n"),
    "measure_i": (WHILE, "from Rattle.measure_i.crate.given use f-given\n", "abbrev pub f {𝓁} : f-given {𝓁, _}\nf = record { loop-i = λ now. ⊤; loop-i-measure = λ now. now.i; }\n"),
    "measure_up": (WHILE, "from Rattle.measure_up.crate.given use f-given\n", "abbrev pub f {𝓁} : f-given {𝓁, _}\nf = record { loop-i = λ now. ⊤; loop-i-measure = λ now. 200 - now.i; }\n"),
    "size_wraps": (SELF, "", "abbrev pub f-size : ℕ → ℕ\nf-size x = 256 - x\n"),
    "size_zero": (SELF.replace("x == 0", "x == 1"), "", "abbrev pub f-size : ℕ → ℕ\nf-size x = 0\n"),
}
TRUE = {
    "ok_same": T + "(x: u8) -> u8 ensures { result ≡ x } { return x; }",
    "ok_loop": T + "(x: u8) -> u8 ensures { result < 129 } { return x / 2 + 1; }",
    "ok_float": T + "() -> bool ensures { result ≡ true } { return 0.1f64 + 0.2 != 0.3; }",
}

if __name__ == "__main__":
    for name, (claim, source) in CASES.items():
        write(sys.argv[1], name, source + "\n")
    for name, (proofs, expected) in PROOFS.items():
        write(sys.argv[1], name, F + "\n", proofs=proofs)
        put(sys.argv[1], name, "expected.txt", expected)
    for name, (source, imports, given) in MEASURES.items():
        write(sys.argv[1], name, source + "\n")
        put(sys.argv[1], name, "proofs/Invariants.antt", INV + imports + "\n" + given)
        put(sys.argv[1], name, "expected.txt", "goal .*(measure|size|smaller|decreas)")
    for name, source in TRUE.items():
        write(sys.argv[1], name, source + "\n")
