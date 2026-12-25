// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn main(){let mut x=Some(String::from("a"));match x{Some(ref s) if {x=None;true}=>println!("{}",s),_=>{}}}
