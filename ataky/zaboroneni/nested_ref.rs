// SPDX-License-Identifier: LicenseRef-VOLNOSTI
static U:&&()=&&();fn f<'a,'b,T:?Sized>(_:&'a &'b (),v:&'b T)->&'a T{v} fn g<'c,'d,T:?Sized>(x:&'c T)->&'d T{let h:fn(_,&'c T)->&'d T=f;h(U,x)} fn main(){let r;{let s=String::from("abcdefgh");r=g::<str>(&s);}println!("{}",r);}
