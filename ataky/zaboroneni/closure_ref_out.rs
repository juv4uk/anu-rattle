// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn main(){let mut v=vec![1];let mut f=||&mut v;let a=f();let b=f();a.push(1);b.push(2);}
