// SPDX-License-Identifier: LicenseRef-VOLNOSTI
trait L{type I<'a> where Self:'a;fn n<'a>(&'a mut self)->Self::I<'a>;}struct W(Vec<u8>);impl L for W{type I<'a>=&'a mut u8;fn n<'a>(&'a mut self)->&'a mut u8{&mut self.0[0]}}fn main(){let mut w=W(vec![1]);let a=w.n();let b=w.n();*a=1;*b=2;}
