// SPDX-License-Identifier: LicenseRef-VOLNOSTI
use std::cell::Cell;fn main(){let mut a=[1,2];let s=Cell::from_mut(&mut a[..]).as_slice_of_cells();a[0]=5;s[0].set(1);}
