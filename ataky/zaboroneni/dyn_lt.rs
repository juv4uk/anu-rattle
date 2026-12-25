// SPDX-License-Identifier: LicenseRef-VOLNOSTI
trait A{fn g(&self)->&str;}impl A for &str{fn g(&self)->&str{self}}fn f<'a>(s:&'a str)->Box<dyn A+'static>{Box::new(s)} fn main(){}
