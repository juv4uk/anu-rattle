// SPDX-License-Identifier: LicenseRef-VOLNOSTI
struct R(u64);
impl R{ fn n(&mut self)->u64{ let mut x=self.0; x^=x<<13; x^=x>>7; x^=x<<17; self.0=x; x.wrapping_mul(0x2545F4914F6CDD1D) }
 fn b(&mut self,k:u64)->u64{ self.n()%k } }

fn g(r:&mut R)->String{ let p=['a','b','A','ß','İ','ı','ﬁ','Σ','σ','ς','і','Ї','ґ','🍒','\u{301}','\u{0}','\n','\r','\t',' ','\u{a0}','\u{2003}','\u{3000}','0','9','٣','½','Ⅷ','中','"','\'','\\','{','}',',','-','.','\u{200b}','\u{feff}','\u{e000}','\u{10ffff}','ǆ','ŉ','ΐ','\u{85}','\u{1f}','\u{7f}','\u{ad}','é','क','्','ष','𐐷','ა','Ა','ꮝ']; let n=r.b(9); (0..n).map(|_| p[r.b(p.len() as u64) as usize]).collect() }
fn main(){ let mut r=R(424242424242);
 for i in 0..5000{ let a=g(&mut r); let b=g(&mut r); let c=a.chars().nth(r.b(4) as usize).unwrap_or('a');
  println!("{} db {:?} {} {}",i,a,a.escape_default(),a.escape_unicode());
  println!("{} ca {:?} {:?} {:?} {:?}",i,a.to_uppercase(),a.to_lowercase(),a.to_ascii_uppercase(),a.eq_ignore_ascii_case(&b));
  println!("{} tr {:?} {:?} {:?} {:?}",i,a.trim(),a.trim_start(),a.trim_end(),a.trim_matches(c));
  println!("{} sp {:?} {:?} {:?} {:?} {:?}",i,a.split(c).collect::<Vec<_>>(),a.rsplit(c).collect::<Vec<_>>(),a.splitn(2,c).collect::<Vec<_>>(),a.split_terminator(c).collect::<Vec<_>>(),a.split_inclusive(c).collect::<Vec<_>>());
  println!("{} sw {:?} {:?} {:?} {:?}",i,a.split_whitespace().collect::<Vec<_>>(),a.lines().collect::<Vec<_>>(),a.split_once(c),a.rsplit_once(c));
  let h=a.repeat(3)+&b; println!("{} fi {:?} {:?} {:?} {} {}",i,h.find(b.as_str()),h.rfind(&a),h.find(char::is_numeric),h.replace(b.as_str(),"<>"),h.replacen(c,"!",2));
  println!("{} mi {:?} {:?}",i,h.match_indices(a.as_str()).collect::<Vec<_>>(),h.rmatch_indices(a.as_str()).collect::<Vec<_>>());
  println!("{} ci {:?} {:?} {:?}",i,a.char_indices().rev().collect::<Vec<_>>(),a.bytes().collect::<Vec<u8>>(),a.encode_utf16().collect::<Vec<u16>>());
  println!("{} pd {:>10}| {:<10}| {:^10}| {:*^12.3}| {:.2}|",i,a,a,a,a,a);
  println!("{} co {:?} {} {}",i,a.cmp(&b),a.starts_with(b.as_str()),a.contains(c));
  let mut y:Vec<u8>=h.bytes().collect(); if !y.is_empty(){ let k=r.b(y.len() as u64) as usize; y[k]^=1<<r.b(8);} println!("{} lo {:?} {:?}",i,String::from_utf8_lossy(&y),std::str::from_utf8(&y).map_err(|e|(e.valid_up_to(),e.error_len())));
  let u:Vec<u16>=(0..5).map(|_| if r.b(2)==0{0xD800+r.b(2048) as u16}else{r.b(65536) as u16}).collect(); println!("{} u6 {:?} {:?}",i,String::from_utf16(&u).is_ok(),String::from_utf16_lossy(&u));
  let mut m=a.clone(); let q:Vec<usize>=(0..=a.len()).filter(|&k|a.is_char_boundary(k)).collect(); let k=q[r.b(q.len() as u64) as usize]; m.insert_str(k,&b); println!("{} in {:?}",i,m); m.retain(|z|z!=c); println!("{} re {:?} {:?}",i,m.clone(),m.pop());
 }
 let mut h:u64=0; for u in 0..0x110000u32{ if let Some(c)=char::from_u32(u){ let mut z=0u64; for (k,v) in [c.is_alphabetic(),c.is_numeric(),c.is_alphanumeric(),c.is_whitespace(),c.is_control(),c.is_uppercase(),c.is_lowercase(),c.is_ascii_punctuation(),c.is_ascii_graphic()].iter().enumerate(){ if *v{z|=1<<k;} } for q in c.to_uppercase(){z=z.wrapping_mul(1000003)^q as u64;} for q in c.to_lowercase(){z=z.wrapping_mul(1000003)^q as u64;} for q in format!("{:?}",c).chars(){z=z.wrapping_mul(1000003)^q as u64;} h=h.wrapping_mul(1000033)^z; if u%256==255{ println!("U {:x} {:x}",u,h); h=0; } } }
}
