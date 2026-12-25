// SPDX-License-Identifier: LicenseRef-VOLNOSTI
trait T<'a,'b>{fn f(x:&'a u8)->&'b u8;}struct S;impl<'a,'b> T<'a,'b> for S where &'b &'a u8:Sized{fn f(x:&'a u8)->&'b u8{x}} fn main(){}
