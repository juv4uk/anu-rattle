// SPDX-License-Identifier: LicenseRef-VOLNOSTI
struct R(u64);
impl R{ fn n(&mut self)->u64{ let mut x=self.0; x^=x<<13; x^=x>>7; x^=x<<17; self.0=x; x.wrapping_mul(0x2545F4914F6CDD1D) }
 fn b(&mut self,k:u64)->u64{ self.n()%k } }

use std::collections::*;
fn main(){ let mut r=R(99999999977);
 for i in 0..1500{ let n=r.b(14) as usize; let v:Vec<i32>=(0..n).map(|_|r.b(9) as i32-4).collect(); let k=r.b(5) as usize+1; let x=r.b(9) as i32-4;
  let mut a=v.clone(); a.sort(); println!("{} so {:?} {:?} {:?}",i,a,a.binary_search(&x).is_ok(),a.partition_point(|&q|q<x));
  let mut p:Vec<(i32,usize)>=v.iter().cloned().zip(0..).collect(); p.sort_by_key(|q|-q.0); println!("{} st {:?}",i,p); p.sort_by(|a,b|b.1.cmp(&a.1)); println!("{} s2 {:?}",i,p);
  a.dedup(); println!("{} dd {:?}",i,a);
  println!("{} ch {:?} {:?} {:?} {:?} {:?}",i,v.chunks(k).collect::<Vec<_>>(),v.rchunks(k).collect::<Vec<_>>(),v.windows(k).rev().collect::<Vec<_>>(),v.chunks_exact(k).remainder(),v.split(|&q|q==x).collect::<Vec<_>>());
  println!("{} cb {:?}",i,v.chunk_by(|a,b|a<=b).collect::<Vec<_>>());
  let mut b=v.clone(); if n>0{ b.rotate_left(k%n);} b.reverse(); println!("{} ro {:?}",i,b);
  println!("{} it {:?} {:?} {:?} {:?}",i,v.iter().step_by(k).rev().collect::<Vec<_>>(),v.iter().skip(k).take(3).collect::<Vec<_>>(),v.iter().rev().enumerate().skip_while(|q|q.0<2).collect::<Vec<_>>(),v.iter().zip(v.iter().skip(1)).map(|(a,b)|a*b).sum::<i32>());
  println!("{} mx {:?} {:?} {:?} {:?}",i,v.iter().enumerate().max_by_key(|q|q.1),v.iter().enumerate().min_by_key(|q|q.1),v.iter().position(|&q|q==x),v.iter().rposition(|&q|q==x));
  println!("{} fo {:?} {:?} {:?}",i,v.iter().try_fold(0i8,|a,&q|a.checked_add(q as i8*30)),v.iter().scan(0,|s,&q|{*s+=q;if *s>6{None}else{Some(*s)}}).collect::<Vec<_>>(),v.iter().map(|&q|if q==x{Err(q)}else{Ok(q)}).collect::<Result<Vec<_>,_>>());
  println!("{} pt {:?} {:?}",i,v.iter().partition::<Vec<i32>,_>(|q|**q>x),v.iter().flat_map(|&q|0..q).collect::<Vec<_>>());
  let mut pk=v.iter().peekable(); let mut o=vec![]; while let Some(q)=pk.next(){ if let Some(z)=pk.next_if(|z|**z==*q){o.push((*q,*z));} } println!("{} pk {:?}",i,o);
  let mut d:VecDeque<i32>=VecDeque::new(); for &q in &v{ if q%2==0{d.push_front(q)}else{d.push_back(q)} if q==x{d.pop_front();} } d.rotate_left(if d.is_empty(){0}else{k%d.len()}); d.truncate(8); println!("{} dq {:?} {:?} {:?}",i,d,d.iter().rev().collect::<Vec<_>>(),d.get(k)); let l=d.len(); if l>2{ d.insert(k%l,77); d.remove(1); d.swap(0,l-1);} println!("{} d2 {:?} {:?}",i,d.clone(),d.make_contiguous());
  let mut m:BTreeMap<i32,usize>=BTreeMap::new(); for (z,&q) in v.iter().enumerate(){ *m.entry(q).or_insert(0)+=z; } println!("{} bt {:?} {:#?} {:?} {:?}",i,m,m.range(x..).next(),m.range(..=x).next_back(),m.first_key_value()); let z=m.split_off(&x); println!("{} b2 {:?} {:?}",i,m,z); 
  let s1:BTreeSet<i32>=v.iter().cloned().collect(); let s2:BTreeSet<i32>=(0..k as i32).collect(); println!("{} bs {:?} {:?} {:?} {:?}",i,s1.union(&s2).collect::<Vec<_>>(),s1.difference(&s2).collect::<Vec<_>>(),&s1^&s2,(&s1) & (&s2));
  let mut h:BinaryHeap<i32>=v.iter().cloned().collect(); print!("{} bh {:?}",i,h.peek()); while let Some(q)=h.pop(){ print!(" {}",q); if q==x{h.push(-9);} if h.len()>30{break;} } println!();
  let mut e=v.clone(); let q:Vec<i32>=e.drain(..n/2).collect(); e.splice(0..0,[7,8]); e.extend_from_within(..1); e.retain(|&q|q!=x); println!("{} dr {:?} {:?} {:?}",i,q,e,e.iter().copied().reduce(|a,b|a-b));
  println!("{} cy {:?} {:?}",i,v.iter().cycle().take(if n==0{0}else{17}).collect::<Vec<_>>(),v.iter().chain([1,2].iter()).rev().nth(k));
  let mut hm:HashMap<i32,i32>=HashMap::new(); for &q in &v{ *hm.entry(q).or_default()+=1; } let mut hv:Vec<_>=hm.into_iter().collect(); hv.sort_unstable(); println!("{} hm {:?}",i,hv);
  if n>0{ let mut e=v.clone(); let (l,m,_)=e.select_nth_unstable(k%n); println!("{} sn {} {}",i,m,l.len()); }
  println!("{} cp {:?} {:?} {:?}",i,v.iter().cmp(b.iter()),v<b,v.iter().rev().is_sorted());
 }
}
