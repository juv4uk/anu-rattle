// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn f<'a>(g:fn(&'static str))->fn(&'a str){g} fn main(){}
