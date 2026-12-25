// SPDX-License-Identifier: LicenseRef-VOLNOSTI
use std::pin::Pin;use std::marker::PhantomPinned;fn f(p:Pin<&mut PhantomPinned>)->&mut PhantomPinned{p.get_mut()} fn main(){}
