// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn main(){let mut o:Option<&i32>=None;std::thread::scope(|s|{let x=1;s.spawn(||{println!("{}",x)});});}
