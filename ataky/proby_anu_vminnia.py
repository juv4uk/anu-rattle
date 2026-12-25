# SPDX-License-Identifier: LicenseRef-VOLNOSTI
"""Проби нового вміння compiler.anu: записи в результаті, derive, i64, &mut, виведення, модулі, fn-параметр.

    proby_anu_vminnia.py тека_cml/anu

ok: поводиться як rustc або правильно відмовляє. РІЗНЕ: друкує інше. ПРОПУСТИВ: rustc
відхиляє, а compiler.anu збирає. ВІДМОВА: compiler.anu ще не вміє."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, sys.argv[1])
import compiler_fuzz as fuzz, core
m = lambda b, p='': p + '\nfn main() {\n' + b + '\n}\n'
p = lambda x: f'println!("{{}}", {x});\n'
C='#[derive(Clone, Copy)]\nstruct P { x: i64, y: i64, }\n'; N='struct P { x: i64, y: i64, }\n'
I='fn t(x: i64) -> i64 { return x; }\n'; T='fn t(x: u32) -> u32 { return x; }\n'
MX='9223372036854775807i64'; MN='(-9223372036854775807i64 - 1i64)'
D='fn d(x: u32) -> u32 { return x * 2u32; }\nfn e(x: u32) -> u32 { return x + 1u32; }\nfn ap(f: fn(u32) -> u32, x: u32) -> u32 { return f(x); }\n'
Q={}
# i64
for n,e in {'ділення':'t(-7i64) / t(2i64)','остача':'t(-7i64) % t(2i64)','остача від від':'t(7i64) % t(-2i64)','мін':MN,'макс+1':f't({MX}) + 1i64','мін-1':f't({MN}) - 1i64','мін*-1':f't({MN}) * t(-1i64)','мін/-1':f't({MN}) / t(-1i64)','мін%-1':f't({MN}) % t(-1i64)','ділити на 0':'t(5i64) / t(0i64)','мінус змінна':'-t(5i64)','мінус мін':f'-t({MN})','подвійний мінус':'-(-t(5i64))','мінус дужки':'-(t(2i64) + 3i64)','мінус множення':'-t(2i64) * 3i64','віднімання мінуса':'t(1i64) - -t(2i64)','менше':'t(-1i64) < t(1i64)','більше-рівне':'t(-1i64) >= t(1i64)','мін<макс':f't({MN}) < t({MX})','літерал мін':'-9223372036854775808i64','u32->i64':'i64::from(4294967295u32)','u8->i64':'i64::from(255u8) - 256i64','макс*2':f't({MX}) * 2i64','мін*2':f't({MN}) * 2i64','пріоритет -%':'-t(7i64) % 4i64'}.items(): Q['i64 '+n]=m(p(e),I)
Q['i64 += від\'ємне']=m('let mut a = 1i64; a += -5i64; a -= -2i64;\n'+p('a'),I)
Q['i64 -= переповнення']=m(f'let mut a = {MN}; a -= t(1i64);\n'+p('a'),I)
Q['i64 масив']=m('let mut a = [-1i64; 3]; a[1usize] = t(-9i64); a[2usize] -= 4i64;\nprintln!("{} {} {}", a[0usize], a[1usize], a[2usize]);',I)
Q['i64 літерал завеликий']=m('let a = 9223372036854775808i64;\n'+p('a'))
Q['i64 + u64']=m('let a = 1i64; let b = 2u64;\n'+p('a + b'))
Q['i64::from(u64)']=m('let a = 18446744073709551615u64;\n'+p('i64::from(a)'))
Q['u64::from(i64)']=m('let a = -1i64;\n'+p('u64::from(a)'))
Q['-u64']=m('let a = 5u64;\n'+p('-a')); Q['-bool']=m(p('-true')); Q['-usize літ']=m('let a = -1usize;\n'+p('a'))
Q['i64 індекс']=m('let a = [1u32; 2]; let i = 0i64;\n'+p('a[i]')); Q['i64 стала від\'ємна']='const K: i64 = -5;\n'+m(p('K * 2i64'))
Q['i32']=m('let a = 5i32;\n'+p('a')); Q['мінус без суфікса у u32']=m('let a: u32 = -5;\n'+p('a'))
# записи в результаті, копія
f2='fn mk(a: i64, b: i64) -> P { return P { x: a, y: b }; }\n'
Q['запис повернуто']=m('let a = mk(1i64, 2i64); let b = mk(3i64, 4i64);\nprintln!("{} {} {} {}", a.x, a.y, b.x, b.y);',N+f2)
Q['запис через два виклики']=m('let a = w(7i64);\nprintln!("{} {}", a.x, a.y);',N+f2+'fn w(k: i64) -> P { let q = mk(k, k + 1i64); return q; }\n')
Q['поле від виклику']=m(p('mk(1i64, 2i64).y'),N+f2)
Q['присвоїти запис від виклику']=m('let mut a = mk(1i64, 2i64); a = mk(a.y, a.x);\nprintln!("{} {}", a.x, a.y);',N+f2)
Q['поміняти поля літералом']=m('let mut a = mk(1i64, 2i64); a = P { x: a.y, y: a.x };\nprintln!("{} {}", a.x, a.y);',N+f2)
Q['поміняти поля Copy']=m('let mut a = P { x: 1i64, y: 2i64 }; a = P { x: a.y, y: a.x };\nprintln!("{} {}", a.x, a.y);',C)
Q['копія незалежна']=m('let mut a = P { x: 1i64, y: 2i64 }; let b = a; a.x = 9i64;\nprintln!("{} {}", a.x, b.x);',C)
Q['копія з &mut']=m('let mut a = P { x: 1i64, y: 2i64 };\n'+p('h(&mut a)')+p('a.x'),C+'fn h(s: &mut P) -> i64 { let old = *s; s.x = 9i64; return old.x; }\n')
Q['запис через *']=m('let mut a = P { x: 1i64, y: 2i64 }; h(&mut a);\nprintln!("{} {}", a.x, a.y);',C+'fn h(s: &mut P) { *s = P { x: s.y, y: s.x }; }\n')
Q['рекурсія із записом']=m('let a = r(5i64);\nprintln!("{} {}", a.x, a.y);',N+'fn r(n: i64) -> P { if n == 0i64 { return P { x: 0i64, y: 1i64 }; } let q = r(n - 1i64); return P { x: q.y, y: q.x + q.y }; }\n')
B='struct B { a: [u8; 5], n: u32, k: u8, z: u64, }\n'
Q['запис із масивом повернуто']=m('let b = mk(3u8);\nprintln!("{} {} {} {}", b.a[4usize], b.n, b.k, b.z);',B+'fn mk(q: u8) -> B { return B { a: [q; 5], n: 7u32, k: q + 1u8, z: 18446744073709551615u64 }; }\n')
Q['return різних гілок']=m('let a = c(true); let b = c(false);\nprintln!("{} {}", a.x, b.x);',N+'fn c(f: bool) -> P { if f { return P { x: 1i64, y: 1i64 }; } return P { x: 2i64, y: 2i64 }; }\n')
Q['вкладений запис']=m('let mut o = O { p: P { x: 1i64, y: 2i64 }, k: 3u32 }; o.p.y = 8i64; let q = o.p;\nprintln!("{} {} {}", o.p.x, q.y, o.k);',C+'struct O { p: P, k: u32, }\n')
Q['порядок у полях результату']=m('let mut n = 0u32; let a = g(&mut n);\nprintln!("{} {} {}", a.a, a.b, n);','struct R { a: u32, b: u32, }\nfn s(n: &mut u32) -> u32 { *n += 1u32; return *n; }\nfn g(n: &mut u32) -> R { return R { b: s(n), a: s(n) }; }\n')
Q['запис без return']=m('let a = c(1i64);\n'+p('a.x'),N+'fn c(f: i64) -> P { if f == 0i64 { return P { x: 1i64, y: 1i64 }; } }\n')
Q['derive на не-Copy полі']=m('let o = O { p: P { x: 1i64, y: 2i64 } }; let q = o;\n'+p('o.p.x'),N+'#[derive(Clone, Copy)]\nstruct O { p: P, }\n')
Q['derive лише Copy']=m('let a = P { x: 1i64 }; let b = a;\n'+p('a.x + b.x'),'#[derive(Copy)]\nstruct P { x: i64, }\n')
Q['derive лише Clone']=m('let a = P { x: 1i64 }; let b = a;\n'+p('a.x + b.x'),'#[derive(Clone)]\nstruct P { x: i64, }\n')
Q['derive на fn']=m(p('1u32'),'#[derive(Clone, Copy)]\nfn f() {}\n'); Q['derive двічі']=m('let a = P { x: 1i64 };\n'+p('a.x'),'#[derive(Clone, Copy)]\n#[derive(Clone, Copy)]\nstruct P { x: i64, }\n')
Q['передано й ужито']=m(p('u(a)')+p('a.x'),N+f2+'fn u(s: P) -> i64 { return s.x; }\n').replace('main() {','main() { let a = mk(1i64, 2i64);')
Q['рух із &mut']=m('let mut a = mk(1i64, 2i64);\n'+p('h(&mut a)'),N+f2+'fn h(s: &mut P) -> i64 { let old = *s; return old.x; }\n')
Q['рух поля']=m('let o = O { p: mk(1i64, 2i64) }; let q = o.p;\n'+p('q.x + o.p.x'),N+f2+'struct O { p: P, }\n')
Q['рух у гілці']=m('let a = mk(1i64, 2i64); if t(1i64) == 1i64 { let b = a; }\n'+p('a.x'),I+N+f2)
Q['рух у циклі']=m('let a = mk(1i64, 2i64); let mut i = 0u32; while i < 2u32 { let b = a; i += 1u32; }\n'+p('i'),N+f2)
Q['return параметра &mut за значенням']=m('let mut a = mk(1i64, 2i64); let b = h(&mut a);\n'+p('b.x'),N+f2+'fn h(s: &mut P) -> P { return *s; }\n')
# &mut на число
sw='fn sw(a: &mut u32, b: &mut u32) { let t = *a; *a = *b; *b = t; }\n'
Q['обмін']=m('let mut x = 1u32; let mut y = 2u32; sw(&mut x, &mut y);\nprintln!("{} {}", x, y);',sw)
Q['обмін того самого']=m('let mut x = 1u32; sw(&mut x, &mut x);\n'+p('x'),sw)
Q['&mut елемент']=m('let mut a = [1u32; 3]; inc(&mut a[1usize]);\nprintln!("{} {}", a[0usize], a[1usize]);','fn inc(a: &mut u32) { *a += 1u32; }\n')
Q['&mut елемент поза межею']=m('let mut a = [1u32; 3]; inc(&mut a[k(3usize)]);\n'+p('a[0usize]'),'fn k(x: usize) -> usize { return x; }\nfn inc(a: &mut u32) { *a += 1u32; }\n')
Q['&mut поле u8']=m('let mut s = S { a: 1u8, b: 2u8, c: 3u8 }; inc(&mut s.b);\nprintln!("{} {} {}", s.a, s.b, s.c);','struct S { a: u8, b: u8, c: u8, }\nfn inc(a: &mut u8) { *a = 255u8; }\n')
Q['&mut u8 переповнення']=m('let mut s = 255u8; inc(&mut s);\n'+p('s'),'fn inc(a: &mut u8) { *a += 1u8; }\n')
Q['&mut bool']=m('let mut s = true; inc(&mut s);\n'+p('s'),'fn inc(a: &mut bool) { *a = !*a; }\n')
Q['&mut i64']=m('let mut s = 1i64; inc(&mut s);\n'+p('s'),'fn inc(a: &mut i64) { *a -= 5i64; *a = -*a; *a = *a * -3i64; }\n')
Q['&mut далі']=m('let mut s = 1u32; q(&mut s);\n'+p('s'),'fn inc(a: &mut u32) { *a += 1u32; }\nfn q(a: &mut u32) { inc(a); inc(a); }\n')
Q['&mut і значення разом']=m('let mut s = 1u32;\n'+p('q(&mut s, s)'),'fn q(a: &mut u32, b: u32) -> u32 { *a += 1u32; return *a * 10u32 + b; }\n')
Q['значення і &mut разом']=m('let mut s = 1u32;\n'+p('q(s, &mut s)'),'fn q(b: u32, a: &mut u32) -> u32 { *a += 1u32; return *a * 10u32 + b; }\n')
Q['&mut поля й запису']=m('let mut s = S { a: 1u32 }; q(&mut s, &mut s.a);\n'+p('s.a'),'struct S { a: u32, }\nfn q(s: &mut S, a: &mut u32) { s.a = 5u32; *a += 1u32; }\n')
Q['&mut двох полів']=m('let mut s = S { a: 1u32, b: 2u32 }; sw(&mut s.a, &mut s.b);\nprintln!("{} {}", s.a, s.b);',sw+'struct S { a: u32, b: u32, }\n')
Q['&mut двох елементів']=m('let mut s = [1u32, 2u32]; sw(&mut s[0usize], &mut s[1usize]);\n'+p('s[0usize]'),sw)
Q['&mut сталої']='const K: u32 = 1;\n'+m('inc(&mut K);\n'+p('K'),'fn inc(a: &mut u32) { *a += 1u32; }\n'); Q['&mut літерала']=m('inc(&mut 5u32);\n'+p('1u32'),'fn inc(a: &mut u32) { *a += 1u32; }\n')
Q['&mut параметра без mut']=m('q(1u32);','fn inc(a: &mut u32) { *a += 1u32; }\nfn q(a: u32) { inc(&mut a); }\n')
Q['*a масиву']=m('let mut a = [1u32; 2]; q(&mut a);\n'+p('a[1usize]'),'fn q(a: &mut [u32; 2]) { *a = [7u32; 2]; }\n')
# виведення типу
Q['виведення з порівняння']=m('let mut i = 0; let n = 3u8; while i < n { i += 1; }\n'+p('i'))
Q['виведення u8 переповнення']=m('let mut i = 250; let n = k(10u8); i += n;\n'+p('i'),'fn k(x: u8) -> u8 { return x; }\n')
Q['виведення з індексу']=m('let a = [5u32, 6u32]; let mut i = 0; i += 1;\n'+p('a[i]'))
Q['виведення з аргументу']=m('let i = 200; f(i);','fn f(x: u8) { println!("{}", x); }\n'); Q['виведення з аргументу завелике']=m('let i = 300; f(i);','fn f(x: u8) { println!("{}", x); }\n')
Q['виведення з return']=m(p('f()'),'fn f() -> u64 { let x = 4294967296; return x; }\n'); Q['виведення i64']=m('let mut x = -5; x += t(2i64);\n'+p('x'),I)
Q['виведення мінуса у u32']=m('let x = -5; f(x);','fn f(x: u32) { println!("{}", x); }\n'); Q['виведення через змінну']=m('let a = 1; let b = a; f(b);','fn f(x: u8) { println!("{}", x + 254u8); }\n')
Q['виведення після друку']=m('let mut a = 1;\n'+p('a')+'a += k(255u8);\n'+p('a'),'fn k(x: u8) -> u8 { return x; }\n'); Q['виведення в масиві']=m('let mut a = [0; 3]; a[1usize] = k(255u8); a[1usize] += 1;\n'+p('a[1usize]'),'fn k(x: u8) -> u8 { return x; }\n')
Q['виведення множення']=m('let a = 16; let b = k(16u8);\n'+p('a * b'),'fn k(x: u8) -> u8 { return x; }\n'); Q['виведення з поля']=m('let a = 255; let s = S { b: a };\n'+p('s.b')+p('a + 1'),'struct S { b: u8, }\n')
Q['виведення двох літералів']=m('let a = 200 + 100; let b: u8 = a;\n'+p('b')); Q['виведення bool']=m('let a = 1; let b: bool = a;\n'+p('b')); Q['тінь змінює тип']=m('let a = 300u32; let a = 5u8;\n'+p('a + 250u8')); Q['тінь у блоці']=m('let a = 1u32; if a == 1u32 { let a = 2u8;\n'+p('a')+'}\n'+p('a'))
Q['тінь бере старе']=m('let a = 1u32; let a = a + 1u32; let a = a * 10u32;\n'+p('a'))
# модулі
M='mod a { pub fn f() -> u32 { return g(); } fn g() -> u32 { return 1u32; } }\nmod b { pub fn h() -> u32 { return g(); } fn g() -> u32 { return 2u32; } }\n'
Q['однакові закриті імена']=m('println!("{} {} {}", f(), h(), g());',M+'use a::f;\nuse b::h;\nfn g() -> u32 { return 3u32; }\n')
Q['однакові сталі']=m('println!("{} {} {}", f(), h(), K);','mod a { const K: u32 = 1; pub fn f() -> u32 { return K; } }\nmod b { const K: u32 = 2; pub fn h() -> u32 { return K; } }\nuse a::f;\nuse b::h;\nconst K: u32 = 3;\n')
Q['однакові записи']=m('println!("{} {}", f(), h());','mod a { struct S { x: u32, } pub fn f() -> u32 { let s = S { x: 1u32 }; return s.x; } }\nmod b { struct S { y: u8, x: u32, } pub fn h() -> u32 { let s = S { y: 9u8, x: 2u32 }; return s.x; } }\nuse a::f;\nuse b::h;\n')
Q['use двічі']=m(p('f()'),M+'use a::f;\nuse a::f;\n'); Q['use збігається з fn']=m(p('f()'),M+'use a::f;\nfn f() -> u32 { return 9u32; }\n'); Q['use двох однакових']=m(p('f()'),'mod a { pub fn f() -> u32 { return 1u32; } }\nmod b { pub fn f() -> u32 { return 2u32; } }\nuse a::f;\nuse b::f;\n')
Q['use нижче']=m(p('f()'),M)+'use a::f;\n'; Q['модуль двічі']=m(p('f()'),'mod a { pub fn f() -> u32 { return 1u32; } }\nmod a { pub fn g() -> u32 { return 2u32; } }\nuse a::f;\n')
Q['закрите поле читати']=m('let s = mk();\n'+p('s.x'),'mod a { pub struct S { x: u32, } pub fn mk() -> S { return S { x: 5u32 }; } }\nuse a::mk;\n')
Q['закрите поле писати']=m('let mut s = mk(); s.x = 6u32;\n'+p('1u32'),'mod a { pub struct S { x: u32, } pub fn mk() -> S { return S { x: 5u32 }; } }\nuse a::mk;\n')
Q['закрите поле &mut']=m('let mut s = mk(); inc(&mut s.x);\n'+p('1u32'),'mod a { pub struct S { x: u32, } pub fn mk() -> S { return S { x: 5u32 }; } }\nuse a::mk;\nfn inc(a: &mut u32) { *a += 1u32; }\n')
Q['закрита стала']=m(p('K'),'mod a { const K: u32 = 1; }\nuse a::K;\n'); Q['закритий запис']=m(p('1u32'),'mod a { struct S { x: u32, } }\nuse a::S;\n'); Q['pub fn із закритим записом']=m('let s = f();\n'+p('1u32'),'mod a { struct S { x: u32, } pub fn f() -> S { return S { x: 1u32 }; } }\nuse a::f;\n')
Q['main у модулі']='mod a { pub fn main() { println!("m"); } }\n'+m(p('1u32')); Q['лише main у модулі']='mod a { pub fn main() { println!("m"); } }\n'; Q['модуль зветься як fn']=m(p('a()'),'mod a { }\nfn a() -> u32 { return 4u32; }\n')
Q['модуль у модулі']=m(p('1u32'),'mod a { mod b { pub fn f() {} } }\n')
# fn-параметр
Q['дві процедури']=m('println!("{} {}", ap(d, 5u32), ap(e, 5u32));',D); Q['передати далі']=m(p('tw(d, 5u32)'),D+'fn tw(f: fn(u32) -> u32, x: u32) -> u32 { return ap(f, ap(f, x)); }\n')
Q['ім\'я параметра як fn']=m(p('z(d, 5u32)'),D+'fn z(e: fn(u32) -> u32, x: u32) -> u32 { return e(x); }\n')
Q['fn без результату']=m('z(s);','fn s(x: u32) { println!("{}", x); }\nfn z(f: fn(u32)) { f(5u32); }\n'); Q['fn без параметрів']=m(p('z(s)'),'fn s() -> bool { return true; }\nfn z(f: fn() -> bool) -> bool { return f(); }\n')
Q['fn з &mut']=m('let mut x = 1u32; z(s, &mut x);\n'+p('x'),'fn s(x: &mut u32) { *x += 1u32; }\nfn z(f: fn(&mut u32), x: &mut u32) { f(x); f(x); }\n')
Q['fn із записом']=m(p('z(s)'),N+'fn s(a: P) -> P { return P { x: a.y, y: a.x }; }\nfn z(f: fn(P) -> P) -> i64 { let q = f(P { x: 1i64, y: 2i64 }); return q.x; }\n')
Q['fn з &mut замість &']=m('let mut a = P { x: 1i64, y: 2i64 };\nz(s, &a);\n'+p('a.x'),N+'fn s(a: &mut P) { a.x = 9i64; }\nfn z(f: fn(&P), a: &P) { f(a); }\n')
Q['fn інший результат']=m(p('ap(w, 1u32)'),D+'fn w(x: u32) -> u64 { return 18446744073709551615u64; }\n'); Q['fn більше параметрів']=m(p('ap(w, 1u32)'),D+'fn w(x: u32, y: u32) -> u32 { return y; }\n')
Q['fn інший запис']=m('z(s);','struct A { x: u32, }\nstruct B { x: u32, y: u32, }\nfn s(b: &B) -> u32 { return b.y; }\nfn z(f: fn(&A) -> u32) { let a = A { x: 1u32 }; println!("{}", f(&a)); }\n')
Q['fn інший масив']=m('z(s);','fn s(b: &[u32; 9]) -> u32 { return b[8usize]; }\nfn z(f: fn(&[u32; 1]) -> u32) { let a = [1u32; 1]; println!("{}", f(&a)); }\n')
Q['fn у println']=m(p('d'),D); Q['fn у дії']=m(p('ap(d + 1u32, 1u32)'),D); Q['fn == fn']=m(p('d == d'),D); Q['fn у let']=m('let f = d;\n'+p('f(2u32)'),D); Q['fn мало аргументів']=m(p('z(d)'),D+'fn z(f: fn(u32) -> u32) -> u32 { return f(); }\n'); Q['fn аргумент інший']=m(p('z(d)'),D+'fn z(f: fn(u32) -> u32) -> u32 { return f(5u8); }\n'); Q['fn з модуля']=m(p('ap(g, 4u32)'),D+'mod q { pub fn g(x: u32) -> u32 { return x + 100u32; } }\nuse q::g;\n')
Q['fn присвоєно параметрові']=m(p('z(d)'),D+'fn z(f: fn(u32) -> u32) -> u32 { f = e; return f(1u32); }\n'); Q['main параметром']=m('println!("{}", 1u32);','fn z(f: fn()) { f(); }\nfn y() { z(main); }\n')
Q['fn рекурсивна']=m(p('ap(fa, 5u32)'),D+'fn fa(n: u32) -> u32 { if n == 0u32 { return 1u32; } return n * ap(fa, n - 1u32); }\n'); Q['fn порядок аргументів']=m('let mut n = 0u32;\n'+p('z(w, &mut n)'),'fn s(n: &mut u32) -> u32 { *n += 1u32; return *n; }\nfn w(a: u32, b: u32) -> u32 { return a * 10u32 + b; }\nfn z(f: fn(u32, u32) -> u32, n: &mut u32) -> u32 { return f(s(n), s(n)); }\n')
# друга хвиля: те саме без унарного мінуса, якого compiler.anu 25.12.2026 ще не вмів
MN='(0i64 - 9223372036854775807i64 - 1i64)'
for n,e in {'ділення':'t((0i64 - 7i64)) / t(2i64)','остача':'t((0i64 - 7i64)) % t(2i64)','остача від від':'t(7i64) % t((0i64 - 2i64))','мін':MN,'макс+1':f't({MX}) + 1i64','мін-1':f't({MN}) - 1i64','мін*-1':f't({MN}) * t((0i64 - 1i64))','мін/-1':f't({MN}) / t((0i64 - 1i64))','мін%-1':f't({MN}) % t((0i64 - 1i64))','ділити на 0':'t(5i64) / t(0i64)','мінус змінна':'0i64 - t(5i64)','мінус мін':f'0i64 - t({MN})','подвійний мінус':'0i64 - (0i64 - t(5i64))','мінус дужки':'0i64 - (t(2i64) + 3i64)','мінус множення':'(0i64 - t(2i64)) * 3i64','віднімання мінуса':'t(1i64) - (0i64 - t(2i64))','менше':'t((0i64 - 1i64)) < t(1i64)','більше-рівне':'t((0i64 - 1i64)) >= t(1i64)','мін<макс':f't({MN}) < t({MX})','літерал мін':'0i64','u32->i64':'i64::from(4294967295u32)','u8->i64':'i64::from(255u8) - 256i64','макс*2':f't({MX}) * 2i64','мін*2':f't({MN}) * 2i64','пріоритет -%':'(0i64 - t(7i64)) % 4i64'}.items(): Q['i64 '+n]=m(p(e),I)
Q['i64 += від\'ємне']=m('let mut a = 1i64; a += (0i64 - 5i64); a -= (0i64 - 2i64);\n'+p('a'),I)
Q['i64 -= переповнення']=m(f'let mut a = {MN}; a -= t(1i64);\n'+p('a'),I)
Q['i64 масив']=m('let mut a = [(0i64 - 1i64); 3]; a[1usize] = t((0i64 - 9i64)); a[2usize] -= 4i64;\nprintln!("{} {} {}", a[0usize], a[1usize], a[2usize]);',I)

W='fn w(x: i64) -> i64 { return x; }\n'
for n,e in {'<':'<','<=':'<=','>':'>','>=':'>=','==':'==','!=':'!='}.items(): Q['i64 порівняння '+n]=m(p(f't({MN}) {e} t({MX})')+p(f't(0i64 - 1i64) {e} t(0i64)')+p(f't(0i64) {e} t(0i64 - 1i64)'),I)
Q['i64 порівняння в while']=m('let mut a = 0i64 - 3i64; while a < 2i64 { a += 1i64; if a == 0i64 { println!("z"); } }\n'+p('a'),I)
Q['i64 у записі й результаті']=m('let q = mk(0i64 - 5i64); println!("{} {}", q.a, q.b / 2i64);','struct R { k: u8, a: i64, b: i64, }\nfn mk(x: i64) -> R { return R { k: 1u8, a: x * 3i64, b: x }; }\n')
Q['i64 &mut']=m('let mut s = 1i64; inc(&mut s);\n'+p('s'),'fn inc(a: &mut i64) { *a -= 5i64; *a = *a / 3i64; }\n')
Q['i64 друк краю']=m('println!("[{}] [{}] [{}]", t('+MN+'), t(0i64 - 10i64), t(100i64));',I)
Q['u64 після i64']=m('let a = 0i64 - 7i64; let b = 18446744073709551615u64;\nprintln!("{} {} {}", b / 2u64, a / 2i64, b % 10u64);\n'+p('b > 1u64')+p('a > 1i64'))
Q['i64::from у дії']=m(p('i64::from(k(200u8)) - i64::from(q(4000000000u32))'),'fn k(x: u8) -> u8 { return x; }\nfn q(x: u32) -> u32 { return x; }\n')
Q['i64::from usize']=m('let a = 5usize;\n'+p('i64::from(a)')); Q['i64::from bool']=m(p('i64::from(true)')); Q['i64 + u32']=m('let a = 1i64; let b = 2u32;\n'+p('a + b')); Q['i64 += u64']=m('let mut a = 1i64; a += 2u64;\n'+p('a')); Q['i64 аргумент u64']=m(p('t(5u64)'),I); Q['i64 завеликий літерал у let']=m('let a: i64 = 9223372036854775808;\n'+p('a')); Q['i64 == u64']=m(p('5i64 == 5u64'))
f2='fn mk(a: i64, b: i64) -> P { return P { x: a, y: b }; }\n'
Q['запис аргументом-виклик']=m(p('u(mk(1i64, 2i64), mk(3i64, 4i64))'),N+f2+'fn u(a: P, b: P) -> i64 { return a.x * 1000i64 + a.y * 100i64 + b.x * 10i64 + b.y; }\n')
Q['запис значенням не змінює']=m('let a = P { x: 1i64, y: 2i64 };\n'+p('u(a)')+p('a.x'),C+'fn u(mut a: P) -> i64 { a.x = 9i64; return a.x; }\n')
Q['запис значенням, копія й &mut']=m('let mut a = P { x: 1i64, y: 2i64 };\n'+p('u(a, &mut a)')+p('a.x'),C+'fn u(b: P, a: &mut P) -> i64 { a.x = 9i64; return b.x; }\n')
Q['два результати в одній дії']=m('let a = mk(1i64, 2i64); let b = mk(a.y, a.x); let c = mk(b.x + a.x, b.y);\nprintln!("{} {} {} {}", a.x, b.x, c.x, c.y);',N+f2)
Q['результат у циклі']=m('let mut i = 0i64; let mut s = 0i64; while i < 5i64 { let a = mk(i, s); s += a.x + a.y; i += 1i64; }\n'+p('s'),N+f2)
Q['return параметра-запису']=m('let a = id(mk(4i64, 5i64));\nprintln!("{} {}", a.x, a.y);',N+f2+'fn id(a: P) -> P { return a; }\n')
Q['великий запис']=m('let a = mk(3u32); let b = mk(4u32);\nprintln!("{} {} {}", a.v[999usize], b.v[0usize], a.k);','struct G { v: [u32; 1000], k: u8, }\nfn mk(x: u32) -> G { return G { v: [x; 1000], k: 7u8 }; }\n')
Q['return полем посилання']=m('let mut a = P { x: 1i64, y: 2i64 }; let b = g(&mut a);\nprintln!("{} {}", a.x, b.x);',C+'fn g(a: &mut P) -> P { let q = P { x: a.x, y: a.y }; a.x = 7i64; return q; }\n')
for n,b in {'let порожнє потім ужито':'let mut i = 0; i += k(5u8);','виведення u8 межа':'let mut i = 255; i -= k(5u8);','виведення u8 друк':'let mut i = 250; i += k(5u8);','виведення u8 зупинка':'let mut i = 251; i += k(5u8);'}.items(): Q[n]=m(b+'\n'+p('i'),'fn k(x: u8) -> u8 { return x; }\n')
Q['виведення u64 велике']=m('let mut i = 4294967296; i += k(5u64);\n'+p('i'),'fn k(x: u64) -> u64 { return x; }\n')
Q['виведення тіні']=m('let mut i = 1; { }\ni += 1u8; let mut j = 300; j += 1u32;\nprintln!("{} {}", i, j);')
Q['виведення в while']=m('let mut i = 0; while i < 3u8 { i += 1; }\n'+p('i')); Q['виведення, внутрішня тінь']=m('let mut i = 0; if true { let mut i = 300u32; i += 1u32;\n'+p('i')+'}\ni += 255u8;\n'+p('i'))
Q['виведення, внутрішня тінь 2']=m('let mut i = 300; if true { let mut i = 0u8; i += 1u8;\n'+p('i')+'}\ni += 1u32;\n'+p('i'))
Q['виведення до і після']=m('let mut i = 0; let mut a = [0u8; 2]; a[i] = 5u8; i += 1; a[i] = 6u8;\nprintln!("{} {}", a[0usize], a[1usize]);')
Q['модуль: стала в довжині']=m('let a = mk();\n'+p('a.v[2usize]'),'mod z { pub const L: usize = 3; pub struct S { pub v: [u8; L], } pub fn mk() -> S { return S { v: [9u8; L] }; } }\nuse z::mk;\n')
Q['модуль: derive']=m('let a = mk(); let b = a;\nprintln!("{} {}", a.x, b.x);','mod z { #[derive(Clone, Copy)] pub struct S { pub x: u32, } pub fn mk() -> S { return S { x: 5u32 }; } }\nuse z::mk;\n')
Q['модуль: закрите поле &']=m(p('g(mk())'),'mod z { pub struct S { x: u32, } pub fn mk() -> S { return S { x: 5u32 }; } }\nuse z::S;\nuse z::mk;\nfn g(s: S) -> u32 { return s.x; }\n')
Q['модуль: pub(crate)']=m(p('f()'),'mod z { pub(crate) fn f() -> u32 { return 1u32; } }\nuse z::f;\n')
Q['модуль: зовнішня стала']=m(p('f()'),'const K: u32 = 5;\nmod z { pub fn f() -> u32 { return K; } }\nuse z::f;\n'); Q['модуль: зовнішній запис']=m(p('f()'),'struct S { x: u32, }\nmod z { pub fn f() -> u32 { let s = S { x: 1u32 }; return s.x; } }\nuse z::f;\n')
Q['модуль: імʼя з use і let']=m('let f = 7u32;\n'+p('f'),'mod z { pub fn f() -> u32 { return 1u32; } }\nuse z::f;\n')
Q['модуль: use сталої']=m('let a = [1u32; L];\n'+p('a[L - 1usize]'),'mod z { pub const L: usize = 3; }\nuse z::L;\n')
D=D
Q['fn: запис поруч']=m(p('z(d, P { x: 1i64, y: 2i64 }, 4u32)'),D+N+'fn z(f: fn(u32) -> u32, q: P, k: u32) -> u32 { if q.y == 2i64 { return f(k); } return 0u32; }\n')
Q['fn: останній параметр']=m(p('z(4u32, d)'),D+'fn z(k: u32, f: fn(u32) -> u32) -> u32 { return f(k) + f(k + 1u32); }\n'); Q['fn: два параметри']=m(p('z(d, e)'),D+'fn z(f: fn(u32) -> u32, g: fn(u32) -> u32) -> u32 { return f(g(10u32)) * 100u32 + g(f(10u32)); }\n')
Q['fn: переповнення всередині']=m(p('ap(d, 4000000000u32)'),D); Q['fn: u8 і bool']=m(p('z(o)'),'fn o(a: u8, b: bool, c: u64) -> bool { return b && c > 5u64 && a == 255u8; }\nfn z(f: fn(u8, bool, u64) -> bool) -> bool { return f(255u8, true, 4294967296u64); }\n')
Q['fn: імʼя тінить']=m('let d = 5u32;\n'+p('ap(d, 1u32)'),D); Q['fn: виклик тіні']=m('let d = 5u32;\n'+p('d(1u32)'),D); Q['fn: параметр друкують']=m(p('z(d)'),D+'fn z(f: fn(u32) -> u32) -> u32 { println!("{}", f); return 1u32; }\n'); Q['fn: повернути']=m(p('z(d)(2u32)'),D+'fn z(f: fn(u32) -> u32) -> fn(u32) -> u32 { return f; }\n'); Q['fn: у записі']=m('let s = S { f: d };\n'+p('1u32'),D+'struct S { f: fn(u32) -> u32, }\n'); Q['fn: у дії +']=m(p('z(d)'),D+'fn z(f: fn(u32) -> u32) -> u32 { return f + 1u32; }\n'); Q['fn: == ']=m(p('z(d)'),D+'fn z(f: fn(u32) -> u32) -> bool { return f == f; }\n'); Q['fn: як u64']=m(p('z(d)'),D+'fn z(f: fn(u32) -> u32) -> u64 { let q: u64 = f; return q; }\n')
Q['fn: читання значенням замість &mut']=m('let mut a = 1u32;\nz(s, a);','fn s(x: &mut u32) -> u32 { *x += 1u32; return *x; }\nfn z(f: fn(u32) -> u32, x: u32) { println!("{}", f(x)); }\n'); Q['fn: usize проти u64']=m(p('z(s)'),'fn s(x: usize) -> usize { return x; }\nfn z(f: fn(u64) -> u64) -> u64 { return f(5u64); }\n'); Q['fn: i64 проти u64']=m(p('z(s)'),'fn s(x: i64) -> i64 { return x; }\nfn z(f: fn(u64) -> u64) -> u64 { return f(18446744073709551615u64); }\n'); Q['fn: результат проти без']=m(p('1u32')+'z(d);',D+'fn z(f: fn(u32)) { f(5u32); }\n')
# третя хвиля: assert!, else if, вкладені масиви, великий usize, байтові літерали (думка web-pravo)
Q['assert хибна']=m('assert!(1u32 == 2u32);\n'+p('1u32')); Q['assert правдива']=m('assert!(1u32 == 1u32);\n'+p('1u32'))
Q['assert після друку']=m(p('7u32')+'let a = 3u32; assert!(a < 3u32);\n'+p('8u32')); Q['assert &&']=m('let a = 3u32; assert!(a > 1u32 && a < 5u32);\n'+p('a')); Q['assert у процедурі']=m(p('f(9u32)'),'fn f(x: u32) -> u32 { assert!(x < 5u32); return x; }\n')
E3='fn e(x: u32) -> u32 { if x == 1u32 { return 10u32; } else if x == 2u32 { return 20u32; } else if x == 3u32 { return 30u32; } else { return 40u32; } }\n'
Q['else if return']=m(p('e(1u32)')+p('e(2u32)')+p('e(3u32)')+p('e(4u32)'),E3)
Q['else if у while']=m('let mut i = 0u32; let mut r = 0u32; while i < 6u32 { if i == 1u32 { r += 1u32; } else if i == 2u32 { r += 10u32; } else if i > 4u32 { r += 100u32; } i += 1u32; }\n'+p('r'))
Q['else if без return на шляху']=m(p('f(5u32)'),'fn f(x: u32) -> u32 { if x == 1u32 { return 1u32; } else if x == 2u32 { return 2u32; } }\n')
Q['else if вкладений']=m('let a = 2u32; let b = 3u32;\nif a == 1u32 { println!("1"); } else if a == 2u32 { if b == 1u32 { println!("2"); } else if b == 3u32 { println!("3"); } } else { println!("4"); }')
Q['масив у масиві']=m('let mut a = [[0u32; 2]; 3]; a[1usize][1usize] = 7u32;\nprintln!("{} {} {}", a[1usize][1usize], a[2usize][0usize], a[0usize][1usize]);')
Q['масив у масиві u8']=m('let mut a = [[1u8; 3]; 2]; a[1usize][2usize] = 255u8; let b = a; a[1usize][2usize] = 0u8;\nprintln!("{} {}", a[1usize][2usize], b[1usize][2usize]);')
Q['масив у масиві, за межу всередині']=m('let a = [[1u32; 2]; 3]; let i = 2usize;\n'+p('a[0usize][i]')); Q['масив у масиві &mut']=m('let mut a = [[1u32; 2]; 3]; s(&mut a[1usize][0usize]);\n'+p('a[1usize][0usize]')+p('a[0usize][1usize]'),'fn s(x: &mut u32) { *x += 5u32; }\n')
Q['usize великий']=m('let a = 4294967296usize;\n'+p('a')+p('a * 2usize + 1usize')); Q['usize край']=m('let a = 18446744073709551615usize;\n'+p('a')); Q['usize переповнення']=m('let mut a = 18446744073709551615usize; a += 1usize;\n'+p('a')); Q['usize у масив через 2^32']=m('let a = [5u32; 4]; let i = 4294967296usize;\n'+p('a[i]')); Q['isize']=m('let b: isize = 5isize;\n'+p('b'))
Q['байт b\'a\'']=m("let c = b'a';\n"+p('c')); Q['байти b"abc"']=m('let s = b"abc";\nprintln!("{} {}", s[0usize], s[2usize]);'); Q['байт \\n і \\\\']=m("let c = b'\\n'; let d = b'\\\\'; let e = b'\\'';\nprintln!(\"{} {} {}\", c, d, e);"); Q['байт порівняння']=m("let c = 97u8;\n"+p("c == b'a'")+p("c < b'z'"))
def one(item):
    k,(name,text)=item; place=os.path.join(F,str(k)); os.mkdir(place)
    ref,why=core.build(text,place); code,out,err=core.run(COMP,text.encode(),timeout=60)
    mine=None
    if out.startswith(b'\x7fELF'):
        path=os.path.join(place,'ours'); open(path,'wb').write(out); os.chmod(path,0o755)
        try: d=subprocess.run(['wsl','--exec',fuzz.linux_path(path)],capture_output=True,timeout=20); mine=(d.stdout,d.returncode)
        except subprocess.TimeoutExpired: mine=(b'','20 s')
    if ref is None:
        e=re.search(r'error[^\n]*',why); return name,text,('ok' if mine is None else 'ПРОПУСТИВ'),f'{e.group(0)[:80] if e else why[:80]} | ours {mine}'
    if mine is None: return name,text,'ВІДМОВА',(err or out[:90].decode('utf8','replace')).strip()[:120] + f' код {code}'
    d=subprocess.run([ref],capture_output=True,timeout=20); want=(d.stdout.replace(b'\r\n',b'\n'),d.returncode)
    return name,text,('ok' if want==mine else 'РІЗНЕ'),f'rustc {want} | ours {mine}'
with tempfile.TemporaryDirectory() as F:
    COMP,msg=core.build(open(os.path.join(sys.argv[1],'compiler.anu'),encoding='utf8').read(),F)
    if not COMP: sys.exit(msg)
    with ThreadPoolExecutor(3) as ex: R=list(ex.map(one,enumerate(Q.items())))
from collections import Counter; print(len(R),Counter(r[2] for r in R))
for s in ('РІЗНЕ','ПРОПУСТИВ','ВІДМОВА'):
    for n,t,v,i in R:
        if v==s: print(f'{s} [{n}] {i}')
sys.exit(any(r[2] in ('РІЗНЕ', 'ПРОПУСТИВ') for r in R))
