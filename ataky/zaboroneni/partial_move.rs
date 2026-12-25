// SPDX-License-Identifier: LicenseRef-VOLNOSTI
struct S{a:String,b:String}fn main(){let s=S{a:"a".into(),b:"b".into()};drop(s.a);let t=s;}
