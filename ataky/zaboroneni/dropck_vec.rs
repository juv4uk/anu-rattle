// SPDX-License-Identifier: LicenseRef-VOLNOSTI
struct D<'a>(&'a String);impl<'a> Drop for D<'a>{fn drop(&mut self){println!("{}",self.0);}}fn main(){let mut v=vec![];let s=String::from("x");v.push(D(&s));}
