// SPDX-License-Identifier: LicenseRef-VOLNOSTI
use std::cell::Cell;fn f<'a>(c:&Cell<&'static str>,s:&'a str){let d:&Cell<&'a str>=c;d.set(s);} fn main(){}
