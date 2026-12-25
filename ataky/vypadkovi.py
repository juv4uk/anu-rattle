# SPDX-License-Identifier: LicenseRef-VOLNOSTI
"""Випадкові програми: дробові числа, цілі до 128 розрядів, цикли, масиви.

    vypadkovi.py зерно_від зерно_до тека
"""
import random,sys
I=['i8','u8','i16','u16','i32','u32','i64','u64','i128','u128','usize']; F=['f32','f64']; T=I+F+['bool']
BIT=dict(i8=8,u8=8,i16=16,u16=16,i32=32,u32=32,i64=64,u64=64,i128=128,u128=128,usize=64)
class G:
  def __init__(s,seed): s.r=random.Random(seed); s.fns=[]
  def lit(s,t):
    r=s.r
    if t=='bool': return r.choice(['true','false'])
    if t in F: return r.choice(['0.0','-0.0','1.0','0.1','-2.5','1e10','3.0e-5','0.5','7.0','255.5','-1e30','16777217.0'])+t
    b=BIT[t]; lo,hi=(-(1<<b-1),(1<<b-1)-1) if t[0]=='i' else (0,(1<<b)-1)
    v=r.choice([0,1,2,3,7,hi,lo,hi-1,hi//2,hi//3,r.randint(lo,hi),r.randint(0,min(hi,100)),-1 if lo else 5])
    return f'({v}{t})'
  def ex(s,t,vs,d):
    r=s.r; c=[v for v,u,m in vs if u==t]
    if d<=0 or r.random()<.12: return r.choice(c) if c and r.random()<.8 else s.lit(t)
    e=lambda u=t:s.ex(u,vs,d-1); k=r.random()
    if k<.08: return f'(if {e("bool")} {{{e()}}} else {{{e()}}})'
    if k<.13: 
      u=r.choice(I); return f'(match {e(u)} {{{s.lit(u).strip("()")} => {e()}, z if z > {s.lit(u)} => {e()}, _ => {e()}}})'
    if k<.17 and s.fns:
      q=[f for f in s.fns if f[2]==t]
      if q: f=r.choice(q); return f'{f[0]}({", ".join(e(u) for u in f[1])})'
    if k<.20: return f'{{let q = {e()}; let w = {e()}; {"q" if t=="bool" else r.choice(["q","w"])}}}'
    if t=='bool':
      if r.random()<.3: return f'({e()} {r.choice(["&&","||","^","==","!="])} {e()})'
      if r.random()<.1: return f'(!{e()})'
      u=r.choice(I+F); return f'({e(u)} {r.choice(["<","<=",">",">=","==","!="])} {e(u)})'
    if t in F:
      if r.random()<.6: return f'({e()} {r.choice("+-*/")} {e()})'
      if r.random()<.2: return f'({e(r.choice(I))} as {t})'
      if r.random()<.2: return f'({e(F[1-F.index(t)])} as {t})'
      a=r.choice(['abs','sqrt','floor','trunc','ceil','neg','ma','rem']); 
      if a=='neg': return f'(-{e()})'
      if a=='rem': return f'({e()} % {e()})'
      if a=='ma': return f'{e()}.mul_add({e()}, {e()})'
      return f'{e()}.{a}()'
    if r.random()<.45: return f'{e()}.wrapping_{r.choice(["add","sub","mul"])}({e()})'
    if r.random()<.25: return f'({e()} {r.choice("&|^")} {e()})'
    if r.random()<.25: return f'{e()}.{r.choice(["wrapping_shl","wrapping_shr","rotate_left","rotate_right"])}({e("u32")})'
    if r.random()<.3: return f'({e(r.choice(T))} as {t})'
    if r.random()<.3: return f'{e()}.checked_{r.choice(["div","rem"])}({e()}).unwrap_or({e()})'
    if r.random()<.3: return f'(!{e()})'
    if r.random()<.4: return f'({e()}.{r.choice(["count_ones","leading_zeros","trailing_zeros"])}() as {t})'
    return f'{e()}.{r.choice(["saturating_add","saturating_sub","min","max","saturating_mul","wrapping_div_euclid" if False else "max"])}({e()})'
  def st(s,vs,ars,d,out,ind,loop):
    r=s.r; mu=[v for v in vs if v[2]]; p='  '*ind; k=r.random()
    if k<.25 or not mu:
      t=r.choice(T); n=f'v{s.n}'; s.n+=1; out.append(f'{p}let mut {n}: {t} = {s.ex(t,vs,3)};'); vs.append((n,t,True))
    elif k<.5:
      v,t,_=r.choice(mu); out.append(f'{p}{v} = {s.ex(t,vs,3)};')
    elif k<.65:
      a,t,n=r.choice(ars); out.append(f'{p}{a}[({s.ex("usize",vs,2)}) % {n}] = {s.ex(t,vs,2)};')
    elif k<.75 and d:
      out.append(f'{p}if {s.ex("bool",vs,2)} {{'); s.bl(vs,ars,d-1,out,ind+1,loop); out.append(p+'} else {'); s.bl(vs,ars,d-1,out,ind+1,loop); out.append(p+'}')
    elif k<.95 and d:
      i=f'i{s.n}'; s.n+=1; a,t,n=r.choice(ars); m=r.choice([n,n,r.randint(1,9)])
      out.append(f'{p}for {i} in {r.choice(["0..%dusize"%m,"(0..%dusize).rev()"%m,"0..=%dusize"%(m-1)])} {{')
      v2=vs+[(i,'usize',False)]
      if r.random()<.7:
        b,u,q=r.choice(ars); off=r.randint(0,q-1); v2.append((f'{b}[({i} + {off}) % {q}]',u,False))
        out.append(f'{p}  {a}[{i} % {n}] = {s.ex(t,v2,2)};')
      s.bl(v2,ars,d-1,out,ind+1,True); out.append(p+'}')
    elif loop and r.random()<.5: out.append(f'{p}if {s.ex("bool",vs,2)} {{ {r.choice(["break","continue"])}; }}')
  def bl(s,vs,ars,d,out,ind,loop):
    vs=list(vs)
    for _ in range(s.r.randint(1,4)): s.st(vs,ars,d,out,ind,loop)
  def fn(s,i):
    r=s.r; s.n=0; ps=[r.choice(T) for _ in range(r.randint(1,4))]; t=r.choice(T); out=[f'{r.choice(["","#[inline(never)] ","#[inline] "])}fn f{i}({", ".join(f"p{j}: {u}" for j,u in enumerate(ps))}) -> {t} {{']
    vs=[(f'p{j}',u,False) for j,u in enumerate(ps)]; ars=[]
    for j in range(r.randint(1,3)):
      u=r.choice(T); n=r.choice([1,4,8,17,33]); out.append(f'  let mut a{j}: [{u}; {n}] = [{s.ex(u,vs,1)}; {n}];'); ars.append((f'a{j}',u,n)); vs.append((f'a{j}[{r.randrange(n)}]',u,False))
    for _ in range(r.randint(3,8)): s.st(vs,ars,2,out,1,False)
    out.append('  let mut h = 0u64;')
    for a,u,n in ars: out.append(f'  for x in {a}.iter() {{ h = h.wrapping_mul(31).wrapping_add({hh("*x",u)}); }}')
    out.append(f'  println!("f{i} {{:x}}", h);'); out.append(f'  {s.ex(t,vs,3)}'); out.append('}')
    s.fns.append((f'f{i}',ps,t)); return '\n'.join(out)
def hh(x,u):
  if u=='bool': return f'{x} as u64'
  if u=='f32': return f'(if ({x}).is_nan() {{ 7 }} else {{ ({x}).to_bits() as u64 }})'
  if u=='f64': return f'(if ({x}).is_nan() {{ 7 }} else {{ ({x}).to_bits() }})'
  return f'({x}) as u64'
def prog(seed,n=25):
  g=G(seed); o=[g.fn(i) for i in range(n)]; m=['fn main() {']
  for f,ps,t in g.fns:
    for _ in range(3): m.append(f'  {{ let r = {f}({", ".join("std::hint::black_box("+g.lit(u)+")" for u in ps)}); println!("{f} = {{:x}}", {hh("r",t)}); }}')
  return '#![allow(warnings, arithmetic_overflow, unconditional_panic)]\n'+'\n'.join(o)+'\n'+'\n'.join(m)+'\n}\n'
if __name__=='__main__':
  a,b,d=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
  for s in range(a,b): open(f'{d}/v{s}.rs','w',newline='\n').write(prog(s))
