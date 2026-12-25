// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn main(){let mut v=vec![1,2];let a=&mut v[0];let b=&mut v[1];*a=1;*b=2;*a=3;}
