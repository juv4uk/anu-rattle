// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn f(g:for<'a> fn(&'a u8)->&'a u8){} fn k<'a>(x:&'a u8)->&'static u8{&1} fn b<'a>(x:&'static u8)->&'static u8{x} fn main(){f(k);f(b);}
