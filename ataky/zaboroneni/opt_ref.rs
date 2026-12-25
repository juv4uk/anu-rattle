// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn f(o:&mut Option<String>)->&str{if let Some(s)=o{return s;}*o=None;*o=Some(String::new());o.as_mut().unwrap()} fn main(){let mut o=Some(String::from("a"));let r=f(&mut o);o=None;println!("{}",r);}
