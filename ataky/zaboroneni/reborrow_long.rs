// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn f<'a,'b>(s:&'b mut &'a mut u8)->&'a mut u8{&mut **s} fn main(){}
