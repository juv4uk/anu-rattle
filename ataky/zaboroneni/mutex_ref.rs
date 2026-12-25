// SPDX-License-Identifier: LicenseRef-VOLNOSTI
use std::sync::Mutex;fn f(m:&Mutex<Vec<u8>>)->&u8{let g=m.lock().unwrap();&g[0]} fn main(){}
