// SPDX-License-Identifier: LicenseRef-VOLNOSTI
trait T{fn f<'a>(&self,x:&'a str)->&'a str;}struct S;impl T for S{fn f<'a>(&self,x:&'static str)->&'a str{x}} fn main(){}
