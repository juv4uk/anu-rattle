// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn main(){let x:u64=unsafe{std::mem::transmute(1u32)};println!("{}",x);}
