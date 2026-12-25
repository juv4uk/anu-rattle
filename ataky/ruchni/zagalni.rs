// SPDX-License-Identifier: LicenseRef-VOLNOSTI
use std::{fmt::Debug,collections::*,rc::*,cell::*,ops::*,borrow::Cow,cmp::Reverse};
#[repr(C)] #[derive(Debug,Clone,Copy,PartialEq,PartialOrd,Default)] struct P{a:u8,b:u64,c:u16,d:f32}
#[derive(Debug,Clone,PartialEq,Eq,Hash,PartialOrd,Ord)] enum E{A,B(u8),C{x:i64,y:String},D(Box<E>),F([u16;3])}
trait Sh{ const K:u32; type O:Debug; fn go(&self)->Self::O; fn dflt(&self)->String{format!("{}:{:?}",Self::K,self.go())} }
impl Sh for u8{const K:u32=1;type O=u16;fn go(&self)->u16{*self as u16*3}} impl<T:Sh> Sh for Vec<T>{const K:u32=10;type O=Vec<T::O>;fn go(&self)->Vec<T::O>{self.iter().map(|x|x.go()).collect()}} impl<A:Sh,B:Sh> Sh for (A,B){const K:u32=31;type O=(B::O,A::O);fn go(&self)->Self::O{(self.1.go(),self.0.go())}}
trait Dy{fn n(&self)->u32;fn up(&mut self){} fn bx(self:Box<Self>)->u32{0}} impl Dy for u32{fn n(&self)->u32{*self}fn up(&mut self){*self+=1}fn bx(self:Box<Self>)->u32{*self*2}} impl Dy for P{fn n(&self)->u32{self.c as u32}} struct Z; impl Dy for Z{fn n(&self)->u32{9}}
struct M<const N:usize>([[i64;N];N]); impl<const N:usize> Mul for &M<N>{type Output=M<N>;fn mul(self,o:&M<N>)->M<N>{let mut r=[[0i64;N];N];for i in 0..N{for j in 0..N{for k in 0..N{r[i][j]=r[i][j].wrapping_add(self.0[i][k].wrapping_mul(o.0[k][j]));}}}M(r)}}
struct It<I:Iterator>{i:std::iter::Peekable<I>} impl<I:Iterator> Iterator for It<I> where I::Item:PartialEq+Copy{type Item=(I::Item,usize);fn next(&mut self)->Option<Self::Item>{let a=self.i.next()?;let mut n=1;while self.i.peek()==Some(&a){self.i.next();n+=1;}Some((a,n))}}
struct Node{v:i32,p:RefCell<Weak<Node>>,k:RefCell<Vec<Rc<Node>>>} impl Drop for Node{fn drop(&mut self){println!("drop {}",self.v)}}
fn comp(fs:Vec<Box<dyn Fn(i64)->i64>>)->impl Fn(i64)->i64{move|x|fs.iter().rev().fold(x,|a,f|f(a))}
fn cow(s:&str)->Cow<str>{if s.contains('a'){Cow::Owned(s.replace('a',"b"))}else{Cow::Borrowed(s)}}
fn pars(s:&str)->Result<i64,Box<dyn std::error::Error>>{let mut t=0;for p in s.split(','){let v:i64=p.trim().parse()?;t+=v;}if t<0{return Err("neg".into())}Ok(t)}
fn main(){
 println!("{} {} {} {}",size_of::<P>(),size_of::<Option<Box<u8>>>(),align_of::<P>(),size_of::<u128>());
 println!("{}",(vec![1u8,2],(3u8,vec![(4u8,5u8)])).dflt());
 let mut v:Vec<Box<dyn Dy>>=vec![Box::new(7u32),Box::new(P{c:300,..Default::default()}),Box::new(Z)]; for x in v.iter_mut(){x.up()} println!("{:?}",v.iter().map(|x|x.n()).collect::<Vec<_>>()); println!("{}",v.into_iter().map(|x|x.bx()).sum::<u32>());
 let mut m=M([[1,1,0],[2,0,3],[-1,5,7]]);for _ in 0..70{m=&m*&M([[1,1,0],[2,0,3],[-1,5,7]]);}println!("{:?}",m.0);
 println!("{:?}",It{i:"aaabccdddd".chars().peekable()}.collect::<Vec<_>>());
 {let r=Rc::new(Node{v:1,p:Default::default(),k:Default::default()});for i in 2..5{let c=Rc::new(Node{v:i,p:RefCell::new(Rc::downgrade(&r)),k:Default::default()});r.k.borrow_mut().push(c);}let k=r.k.borrow()[1].clone();println!("{} {} {}",Rc::weak_count(&r),k.p.borrow().upgrade().unwrap().v,Rc::strong_count(&k));drop(r);println!("{}",k.p.borrow().upgrade().is_none());}
 println!("{}",comp(vec![Box::new(|x|x*3),Box::new(move|x|x-7),Box::new(i64::abs)])(-20)); println!("{} {}",cow("cat"),cow("dog")); for s in["1, 2,3","4,x","-9","","9223372036854775808"]{println!("{:?}",pars(s).map_err(|e|e.to_string()))}
 let mut es=vec![E::F([3,1,2]),E::D(Box::new(E::B(4))),E::C{x:-5,y:"q".into()},E::B(200),E::A,E::B(4),E::C{x:-5,y:"p".into()},E::D(Box::new(E::A))];es.sort();println!("{:#?}",es);es.sort_by_key(|e|Reverse(format!("{:?}",e).len()));println!("{:?}",es);
 let mut bt=BTreeMap::new();let mut hm=HashMap::new();let mut x=12345u64;for i in 0..5000u64{x=x.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);let k=(x>>40)%700;if x>>63==0{bt.insert(k,i);hm.insert(k,i);}else{assert_eq!(bt.remove(&k),hm.remove(&k));}}
 println!("{} {:?} {:?}",bt.len()==hm.len(),bt.range(100..).next(),bt.range(..=600).next_back());let a=bt.split_off(&350);println!("{} {} {:?}",a.len(),bt.len(),a.first_key_value());
 let mut h:BinaryHeap<_>=a.iter().map(|(k,v)|(v%97,*k)).collect();print!("{:?} ",h.peek());while h.len()>3{h.pop();}println!("{:?}",h.into_sorted_vec());
 'o:for i in 0..{let q=loop{if i%7==3{break i*2}if i>40{break 'o}continue 'o};let [a,..,b]=[q,1,2,q+1];let(c@1..=60|c@80)=a else{println!("else {}",a);break};println!("{} {}",b,c);}
 let w:[u32;5]=std::array::from_fn(|i|(i*i)as u32);if let [a,m@..,z]=&w{println!("{} {:?} {}",a,m,z)} println!("{:?}",w.iter().zip(w.iter().skip(1)).map(|(a,b)|b-a).scan(0,|s,x|{*s+=x;Some(*s)}).collect::<VecDeque<_>>());
 println!("{:?}",(1..=4).flat_map(|a|(a..=4).map(move|b|(a,b))).filter(|(a,b)|(a*b)%2==0).rev().step_by(2).collect::<Vec<_>>());
 println!("{:>8.3}|{:<+6}|{:^#10x}|{:08.2}|{:e}|{:?}|{:5}|{:#?}",3.14159,7,255,-2.5,1234.5f32,1e21,true,(1,"a\n"));
}
