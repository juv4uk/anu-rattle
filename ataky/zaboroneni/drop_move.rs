// SPDX-License-Identifier: LicenseRef-VOLNOSTI
struct S{a:String}impl Drop for S{fn drop(&mut self){}}fn main(){let s=S{a:"a".into()};let a=s.a;}
