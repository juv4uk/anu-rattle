#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-VOLNOSTI
"""Проби для компілятора мови Anu.

    proby_anu.py тека_cml/anu

GOOD: програми, які мусять поводитися так само, як у rustc: краї таблиць, далекі
переходи, порядок дій. BAD: програми, хибні за типами; rustc відхиляє їх усі, а тут
видно, які з них compiler.anu без rustc пропускає мовчки.
"""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, sys.argv[1])
import compiler_fuzz as fuzz  # noqa: E402
import core  # noqa: E402

main = lambda b,pre='':pre+'fn main() {\n'+b+'\n}\n'
S="struct S { n: u32, }\nfn a(s: &mut S) -> u32 { s.n = s.n * 3u32 + 1u32; return s.n; }\n"
GOOD = {
'255 змінних':main(''.join(f'let v{i} = {i}u32;\n' for i in range(255))+'println!("{}", v254);'),
'256 змінних':main(''.join(f'let v{i} = {i}u32;\n' for i in range(256))+'println!("{}", v255);'),
'257 змінних':main(''.join(f'let v{i} = {i}u32;\n' for i in range(257))+'println!("{}", v256);'),
'300 процедур':main('println!("{}", f299(1u32));',''.join(f'fn f{i}(x: u32) -> u32 {{ return x + {i}u32; }}\n' for i in range(300))),
'1500 процедур':main('println!("{}", f1499(1u32));',''.join(f'fn f{i}(x: u32) -> u32 {{ return x; }}\n' for i in range(1500))),
'100 записів':main('let q = T99 { a: 5u32 }; println!("{}", q.a);',''.join(f'struct T{i} {{ a: u32, }}\n' for i in range(100))),
'300 полів':main('let q = T { '+', '.join(f'a{i}: {i}u32' for i in range(300))+' }; println!("{}", q.a299);','struct T { '+', '.join(f'a{i}: u32' for i in range(300))+', }\n'),
'20 параметрів':main('println!("{}", f('+', '.join(f'{i}u32' for i in range(20))+'));','fn f('+', '.join(f'a{i}: u32' for i in range(20))+') -> u32 { return a19 * 100u32 + a0 + a7; }\n'),
'40 параметрів':main('println!("{}", f('+', '.join(f'{i}u32' for i in range(40))+'));','fn f('+', '.join(f'a{i}: u32' for i in range(40))+') -> u32 { return a39 * 100u32 + a0 + a7; }\n'),
'300 сталих':main('println!("{}", K299);',''.join(f'const K{i}: u32 = {i}u32;\n' for i in range(300))),
'дужки 500':main('let x = 1u32; println!("{}", '+'('*500+'x'+' + 1u32)'*500+');'),
'праві дужки 500':main('let x = 1u32; println!("{}", '+'(1u32 + '*500+'x'+')'*500+');'),
'if у if 100':main('let mut x = 1u32;\n'+'if x > 0u32 {\n'*100+'x += 1u32;\n'+'}\n'*100+'println!("{}", x);'),
'while у while 40':main('let mut x = 0u32;\n'+''.join(f'let mut i{k} = 0u32; while i{k} < 1u32 {{ i{k} += 1u32;\n' for k in range(40))+'x += 1u32;\n'+'}\n'*40+'println!("{}", x);'),
'довге тіло while':main('let mut i = 0u32; let mut x = 0u32;\nwhile i < 5u32 {\n'+'x = (x * 3u32 + i) % 1009u32;\n'*1500+'if x == 5u32 { return; }\ni += 1u32;\n}\nprintln!("{}", x);'),
'довге тіло if':main('let mut x = 1u32;\nif x == 2u32 {\n'+'x = (x * 3u32) % 1009u32;\n'*1500+'} else {\nx = 77u32;\n}\nprintln!("{}", x);'),
'&& через далеке':main('let mut x = 1u32;\nif x == 1u32 && ('+' + '.join(['x']*1200)+') == 1200u32 {\nx = 5u32;\n}\nprintln!("{}", x);'),
'порядок аргументів':main('let mut s = S { n: 1u32 };\nprintln!("{}", g(&mut s, 5u32));',S+'fn t(x: u32) -> u32 { println!("{}", x); return x; }\nfn h(a: u32, b: u32, c: u32) -> u32 { return a * 100u32 + b * 10u32 + c; }\nfn g(s: &mut S, k: u32) -> u32 { return h(a(s) % 9u32, a(s) % 9u32, a(s) % 9u32) + h(t(1u32), t(2u32), t(3u32)) + k; }\n'),
'поле, тоді виклик в аргументах':main('let mut s = S { n: 1u32 };\nprintln!("{}", h(s.n, a(&mut s), s.n));',S+'fn h(a: u32, b: u32, c: u32) -> u32 { return a * 100u32 + b * 10u32 + c; }\n'),
'поля запису з викликами':main('let mut s = S { n: 1u32 };\nlet p = P { y: a(&mut s), x: a(&mut s) };\nprintln!("{}", p.x);\nprintln!("{}", p.y);',S+'struct P { x: u32, y: u32, }\n'),
'повтор масиву з викликом':main('let mut s = S { n: 1u32 };\nlet v = [a(&mut s); 3];\nprintln!("{}", v[2usize]);\nprintln!("{}", s.n);',S),
'println з викликами':main('let mut s = S { n: 1u32 };\nprintln!("{} {} {}", s.n, a(&mut s), a(&mut s));',S),
'println з викликами 2':main('let mut s = S { n: 1u32 };\nprintln!("{} {}", a(&mut s), a(&mut s));',S),
'println друк усередині':main('println!("{} {}", t(1u32), t(2u32));','fn t(x: u32) -> u32 { println!("t{}", x); return x; }\n'),
'println зупинка посередині':main('let z = t(0u32);\nprintln!("початок {} {}", t(1u32), 5u32 / z);','fn t(x: u32) -> u32 { return x; }\n'),
'u64 краї':main('let x = t(18446744073709551615u64);\nprintln!("{}", x);\nprintln!("{}", x / 3u64 % 1000007u64);\nif x > 9223372036854775808u64 { println!("big"); }\nprintln!("{}", x - 1u64 + 1u64);\nprintln!("{}", x + 1u64);','fn t(x: u64) -> u64 { return x; }\n'),
'u64 множення':main('let x = t(4294967296u64);\nprintln!("{}", x * 4294967295u64);\nprintln!("{}", x * x);','fn t(x: u64) -> u64 { return x; }\n'),
'u64::from':main('let x = t(4294967295u32);\nprintln!("{}", u64::from(x) * 2u64);\nprintln!("{}", u64::from(200u8) + 1u64);\nlet v = [t(4000000000u32); 3];\nprintln!("{}", u64::from(v[1usize]) + 4294967295u64);','fn t(x: u32) -> u32 { return x; }\n'),
'bool через виклик':main('let mut b = t(false);\nb = !b && t(true) || t(false);\nprintln!("{}", b);\nlet c = 3u32 < 2u32;\nprintln!("{} {}", c, b);','fn t(x: bool) -> bool { println!("t{}", x); return x; }\n'),
'рядок із нулем і %':main('println!("100% \\0 \\\\ {{}} {}", 5u32);'),
'return у while у while':main('println!("{}", f(7u32));\nprintln!("{}", f(100u32));','fn f(n: u32) -> u32 {\n let mut i = 0u32;\n while i < 10u32 {\n let mut k = 0u32;\n while k < 10u32 {\n if i * k == n { return i * 10u32 + k; }\n k += 1u32;\n }\n i += 1u32;\n }\n return 999u32;\n}\n'),
}

m = lambda b,p='':p+'fn main() {\n'+b+'\n}\n'
BAD = {
'u8 = u32':m('let x: u8 = 300u32;\nprintln!("{}", x);'),
'u8 + u32':m('let a = 250u8;\nlet b = 10u32;\nprintln!("{}", a + b);'),
'bool як число':m('let b = true;\nprintln!("{}", b + 1u32);'),
'bool у u32':m('let b: u32 = true;\nprintln!("{}", b);'),
'if числа':m('if 5u32 { println!("y"); }'),
'неініційоване':m('let x: u32;\nprintln!("{}", x);'),
'присвоєння без mut':m('let x = 1u32;\nx = 2u32;\nprintln!("{}", x);'),
'немає return':m('println!("{}", f(3u32));','fn f(x: u32) -> u32 { println!("{}", x); }\n'),
'return не того типу':m('println!("{}", f(3u32));','fn f(x: u32) -> bool { return x; }\n'),
'мало аргументів':m('println!("{}", f(3u32));','fn f(x: u32, y: u32) -> u32 { return x + y; }\n'),
'зайві аргументи':m('println!("{}", f(3u32, 4u32));','fn f(x: u32) -> u32 { return x; }\n'),
'не той запис':m('let mut b = B { k: 7u8 };\nprintln!("{}", f(&mut b));','struct A { x: u32, y: u32, }\nstruct B { k: u8, }\nfn f(a: &mut A) -> u32 { a.y = 9u32; return a.y; }\n'),
'короткий масив':m('let a = [1u32; 2];\nprintln!("{}", f(&a));','fn f(a: &[u32; 100]) -> u32 { return a[90usize]; }\n'),
'запис через &':m('let mut a = [1u32; 2];\nf(&a);\nprintln!("{}", a[0usize]);','fn f(a: &[u32; 2]) { a[0usize] = 5u32; }\n'),
'масив за індексом u32':m('let a = [1u32; 2];\nlet i = 1u32;\nprintln!("{}", a[i]);'),
'виклик невідомого':m('g();'),
'без поля':m('let a = A { x: 1u32 };\nprintln!("{}", a.y);','struct A { x: u32, y: u32, }\n'),
'двічі поле':m('let a = A { x: 1u32, x: 2u32 };\nprintln!("{}", a.x);','struct A { x: u32, y: u32, }\n'),
'дві процедури з одним іменем':m('println!("{}", f());','fn f() -> u32 { return 1u32; }\nfn f() -> u32 { return 2u32; }\n'),
'літерал завеликий':m('let x = 300u8;\nprintln!("{}", x);'),
'змінна з іншого блоку':m('if true { let q = 5u32; }\nprintln!("{}", q);'),
'двоє &mut':m('let mut s = S { n: 1u32 };\nprintln!("{}", f(&mut s, &mut s));','struct S { n: u32, }\nfn f(a: &mut S, b: &mut S) -> u32 { a.n = 5u32; b.n = 6u32; return a.n; }\n'),
}


def ours(text, place):
    """Вивід і код програми, зібраної compiler.anu, або None, якщо він відмовив."""
    code, out = core.run(COMPILER, text.encode(), timeout=60)[:2]
    if not out.startswith(b"\x7fELF"):
        return None, f"код {code} {out[:60].decode('utf-8', 'replace').strip()}"
    path = os.path.join(place, "ours")
    with open(path, "wb") as f:
        f.write(out)
    os.chmod(path, 0o755)
    done = subprocess.run((["wsl", "--exec"] if os.name == "nt" else []) + [fuzz.linux_path(path)], capture_output=True, timeout=60)
    return (done.stdout, done.returncode), ""


def probe(item):
    number, (name, text, good) = item
    place = os.path.join(FOLDER, str(number))
    os.mkdir(place)
    mine, refused = ours(text, place)
    reference = core.build(text, place)[0]
    if not good:
        return name, "rustc ПРИЙНЯВ" if reference else "відхилив" if mine is None else f"ПРОПУСТИВ, друкує {mine[0][:40]}"
    if not reference:
        return name, "rustc відхилив" + ("" if mine is None else ", compiler.anu ПРОПУСТИВ")
    if mine is None:
        return name, "відмова: " + refused
    done = subprocess.run([reference], capture_output=True)
    want = done.stdout.replace(b"\r\n", b"\n"), done.returncode
    return name, "однаково" if want == mine else f"*** РІЗНЕ: rustc {want}, compiler.anu {mine}"


with tempfile.TemporaryDirectory() as FOLDER:
    with open(os.path.join(sys.argv[1], "compiler.anu"), encoding="utf-8") as source:
        COMPILER, message = core.build(source.read(), FOLDER)
    if not COMPILER:
        sys.exit(message)
    cases = [(n, s, True) for n, s in GOOD.items()] + [(n, s, False) for n, s in BAD.items()]
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(probe, enumerate(cases)))
for name, said in results:
    print(f"{name}: {said}")
sys.exit(any("РІЗНЕ" in said for _, said in results))
