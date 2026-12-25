// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn f<'a>(s:&'a str)->Box<dyn Fn()->usize>{Box::new(move||s.len())} fn main(){}
