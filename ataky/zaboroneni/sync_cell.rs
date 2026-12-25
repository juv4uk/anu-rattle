// SPDX-License-Identifier: LicenseRef-VOLNOSTI
use std::cell::Cell;use std::sync::Arc;fn main(){let r=Arc::new(Cell::new(1));let q=r.clone();std::thread::spawn(move||q.set(2));}
