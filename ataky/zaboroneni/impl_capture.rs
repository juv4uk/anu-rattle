// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn f<'a>(x:&'a mut u8)->impl Sized{x} fn main(){let mut a=1;let p=f(&mut a);a=2;let q=p;}
