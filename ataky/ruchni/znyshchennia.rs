// SPDX-License-Identifier: LicenseRef-VOLNOSTI
use std::cell::RefCell; use std::rc::{Rc,Weak}; use std::fmt;
#[derive(Debug)] struct D(&'static str,u32); impl Drop for D{fn drop(&mut self){ println!("drop {} {}",self.0,self.1);}}
fn mk(s:&'static str,n:u32)->D{ println!("make {} {}",s,n); D(s,n)}
struct P{a:D,b:D,c:Option<D>} enum E{X(D,D),Y{p:D,q:D},Z}
fn early(k:u32)->Option<u32>{ let _a=mk("e",1); let b=mk("e",2); if k==0{return None;} let c=mk("e",3); if k==1{drop(b);return Some(1);} let d=[mk("arr",0),mk("arr",1),c]; if k==2{ let [x,..]=d; let _=x.1; return Some(2);} let _q=(b,d); Some(3)}
fn q(k:u32)->Result<u32,D>{ let _g=mk("g",k); let v=(if k%2==0{Ok::<D,D>(mk("ok",k))}else{Err(mk("err",k))})?; Ok(v.1) }
fn tail()->usize{ let x=RefCell::new(vec![1,2]); let n=x.borrow().len(); n }
fn id(d:&D)->&D{d} fn tmp(){ println!("t {}",id(&mk("tmp",1)).1+id(&mk("tmp",2)).1); let r=&mk("ext",1); let _=mk("under",1); let _u=mk("named",1); match mk("scrut",1).1{1=>println!("arm"),_=>{}} if let Some(x)=Some(mk("iflet",1)).as_ref(){println!("in {}",x.1)} else {println!("no")} println!("after"); while let Some(_)=(if r.1==9{Some(mk("w",1))}else{None}){} println!("end {}",r.1);}
struct N{n:u32,p:RefCell<Weak<N>>,k:RefCell<Vec<Rc<N>>>} impl Drop for N{fn drop(&mut self){println!("N{}",self.n)}}
struct F; impl fmt::Display for F{fn fmt(&self,f:&mut fmt::Formatter)->fmt::Result{ let _x=mk("fmt",0); write!(f,"F{}",f.width().unwrap_or(0))}}
fn main(){ for k in 0..4{println!("== {} {:?}",k,early(k));} for k in 0..4{println!("== q{} {:?}",k,q(k));} tmp(); println!("{}",tail());
 {let p=P{b:mk("b",1),a:mk("a",1),c:Some(mk("c",1))}; let P{a,..}=p; println!("moved {}",a.1);} println!("--");
 {let mut p=P{a:mk("a",2),b:mk("b",2),c:None}; p.a=mk("a",3); p.c=Some(mk("c",3)); let z=p.b; println!("z {}",z.1); p.b=mk("b",4);} println!("--");
 for e in [E::X(mk("x",1),mk("x",2)),E::Y{q:mk("q",1),p:mk("p",1)},E::Z]{ match e{E::X(a,_)=>println!("X {}",a.1),E::Y{p,..}=>println!("Y {}",p.1),E::Z=>println!("Z")} println!("next");}
 {let r=Rc::new(N{n:0,p:RefCell::new(Weak::new()),k:RefCell::new(vec![])}); for i in 1..4{let c=Rc::new(N{n:i,p:RefCell::new(Rc::downgrade(&r)),k:RefCell::new(vec![])}); r.k.borrow_mut().push(c.clone()); println!("{} {} {}",Rc::strong_count(&c),Rc::weak_count(&r),c.p.borrow().upgrade().map(|x|x.n).unwrap());} r.k.borrow_mut().remove(1); println!("rem");}
 {let a=mk("cl",1); let b=mk("cl",2); let f=move||{println!("in {}",a.1); let _y=b;}; println!("pre"); f(); println!("post");} {let a=mk("cl",3); let f=||a.1+1; println!("{}",f()); drop(a);}
 {let v=vec![mk("v",0),mk("v",1),mk("v",2),mk("v",3)]; let mut it=v.into_iter(); it.next(); it.next_back(); println!("half");} {let mut v=vec![mk("t",0),mk("t",1),mk("t",2)]; v.truncate(1); println!("tr"); v.insert(0,mk("t",9)); v.swap_remove(0); println!("sr"); v.clear(); println!("cl");}
 {let b:Box<dyn Fn()->u32>={let d=mk("dyn",5); Box::new(move||d.1)}; println!("{}",b());} println!("{:>5}|{}",F,F); {let x=mk("sh",1); let x=D("sh2",x.1+1); let _x=x;} let (_a,_)=(mk("tu",1),mk("tu",2)); println!("last"); 
 {let _l='o: loop{ let _a=mk("lp",1); for i in 0..3{ let _b=mk("lp2",i); if i==1{ break 'o mk("brk",i);} else {continue;} } };println!("broke");} { let mut s=mk("asg",1); s=mk("asg",2); let _=&s; let _k=std::mem::replace(&mut s,mk("asg",3)); } { let o=Some(mk("let",1)); let Some(x)=o else {return}; println!("{}",x.1);} { let c=if true{mk("ife",1)}else{mk("ife",2)}.1; println!("{}",c);} mk("stmt",1); println!("fin"); }
