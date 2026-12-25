// SPDX-License-Identifier: LicenseRef-VOLNOSTI
struct S<'a>{r:&'a mut u8}fn f<'a,'b>(s:&'b S<'a>)->&'a mut u8{&mut *s.r} fn main(){}
