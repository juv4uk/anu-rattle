// SPDX-License-Identifier: LicenseRef-VOLNOSTI
use std::sync::Mutex;static M:Mutex<u8>=Mutex::new(1);fn main(){let g=M.lock().unwrap();std::thread::spawn(move||drop(g));}
