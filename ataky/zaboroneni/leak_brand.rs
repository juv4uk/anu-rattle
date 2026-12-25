// SPDX-License-Identifier: LicenseRef-VOLNOSTI
fn b<'a>(f:impl FnOnce(&'a u8)->&'static u8)->&'static u8{let x=1;f(&x)} fn main(){}
