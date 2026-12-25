// SPDX-License-Identifier: LicenseRef-VOLNOSTI
use std::rc::Rc;fn s<T:Send>(t:T){}async fn y(){}async fn f(){let r=Rc::new(1);y().await;println!("{}",r);}fn main(){s(f());}
