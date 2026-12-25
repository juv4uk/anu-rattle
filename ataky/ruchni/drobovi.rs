// SPDX-License-Identifier: LicenseRef-VOLNOSTI
struct R(u64);
impl R{ fn n(&mut self)->u64{ let mut x=self.0; x^=x<<13; x^=x>>7; x^=x<<17; self.0=x; x.wrapping_mul(0x2545F4914F6CDD1D) }
 fn b(&mut self,k:u64)->u64{ self.n()%k } }

fn f(r:&mut R)->f64{ match r.b(8){0=>f64::from_bits(r.n()),1=>r.b(1000) as f64/8.0,2=>-(r.b(100000) as f64)/1000.0,3=>f64::from_bits(r.b(100)),4=>[0.0,-0.0,1.0,f64::MAX,f64::MIN_POSITIVE,f64::INFINITY,f64::NEG_INFINITY,f64::NAN,0.5,1.5,2.5,-0.5,-2.5,4503599627370497.5,9007199254740993.0,1e23,5e-324][r.b(17) as usize],5=>(r.n() as i64) as f64,6=>(r.b(1<<53) as f64)*2f64.powi(r.b(60) as i32-30),_=>f64::from_bits(0x3ff0000000000000+r.b(5000))}}
fn s(x:f64)->String{ if x.is_nan(){"nan".to_string()} else {format!("{:016x}",x.to_bits())}}
fn s4(x:f32)->String{ if x.is_nan(){"nan".to_string()} else {format!("{:08x}",x.to_bits())}}
fn main(){ let mut r=R(88172645463325252);
 for i in 0..6000{ let a=f(&mut r); let b=f(&mut r); let c=f(&mut r);
  println!("{} ar {} {} {} {} {} {}",i,s(a+b),s(a-b),s(a*b),s(a/b),s(a%b),s(a.mul_add(b,c)));
  println!("{} rn {} {} {} {} {} {}",i,s(a.floor()),s(a.ceil()),s(a.round()),s(a.trunc()),s(a.fract()),s(a.round_ties_even()));
  println!("{} mm {} {} {} {} {} {}",i,s(if a==b{0.0}else{a.min(b)}),s(if a==b{0.0}else{a.max(b)}),s(a.abs()),s(a.sqrt()),s(a.signum()),s(a.copysign(b)));
  println!("{} ci {} {} {} {} {} {} {} {}",i,a as i8,a as u8,a as i32,a as u32,a as i64,a as u64,a as i128,a as u128);
  println!("{} f4 {} {} {} {}",i,s4(a as f32),s4(a as f32*b as f32),s4(a as f32/b as f32),s((a as f32) as f64));
  println!("{} fm {} {:?} {:e} {:E}",i,a,a,a,a);
  println!("{} fp {:.0} {:.1} {:.5} {:+.2} {:12.3}| {:<12.2}| {:^+14.1}| {:08.2} {:.3e}",i,a,a,a,a,a,a,a,a,a);
  println!("{} g4 {} {:?} {:e} {:.4}",i,a as f32,a as f32,a as f32,a as f32);
  println!("{} cm {:?} {:?} {} {} {}",i,a.partial_cmp(&b),if a.is_nan()||b.is_nan(){None}else{Some(a.total_cmp(&b))},a<b,a>=b,a!=b);
  let t=format!("{}",a); println!("{} pa {} {}",i,match t.parse::<f64>(){Ok(v)=>s(v),Err(e)=>format!("{:?}",e)},match t.parse::<f32>(){Ok(v)=>s4(v),Err(e)=>format!("{:?}",e)});
  println!("{} de {} {} {}",i,s(a.div_euclid(b)),s(a.rem_euclid(b)),s(a.recip()));
  println!("{} cl {:?} {} {} {}",i,a.classify(),a.is_sign_negative(),s(a.next_up()),s(a.next_down()));
 }
 for t in ["1","1.","0.1",".5",".","","+1","-","1e","1e5","1E-5","inf","-Inf","infinity","NaN","nan","1_0","0x1"," 1","1 ","1e400","1e-400","4.9e-324","2.4703282292062327e-324","2.4703282292062328e-324","9007199254740993","9007199254740992.99999999999999999","179769313486231580793728971405301e277","1.7976931348623159e308","123456789012345678901234567890","0.000000000000000000000000000001","1e+5","1e+","--1","+-1","1.0e0001","16777217","3.4028236e38","1.1754942e-38","1e99999999999999999999","0e99999999999999999999"]{
  println!("{:?} {} {}",t,match t.parse::<f64>(){Ok(v)=>s(v),Err(e)=>format!("{} {:?}",e,e)},match t.parse::<f32>(){Ok(v)=>s4(v),Err(e)=>format!("{}",e)}); }
}
