// SPDX-License-Identifier: LicenseRef-VOLNOSTI
trait O{type T;} impl<X> O for X{type T=X;} fn f<'a,'b>(x:&'a str)-><&'b str as O>::T{x} fn main(){}
