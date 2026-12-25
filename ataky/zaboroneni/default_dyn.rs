// SPDX-License-Identifier: LicenseRef-VOLNOSTI
use std::any::Any;fn f<'a>(s:&'a str)->Box<dyn Any>{Box::new(s)} fn main(){}
