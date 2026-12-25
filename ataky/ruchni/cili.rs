// SPDX-License-Identifier: LicenseRef-VOLNOSTI
struct R(u64);
impl R{ fn n(&mut self)->u64{ let mut x=self.0; x^=x<<13; x^=x>>7; x^=x<<17; self.0=x; x.wrapping_mul(0x2545F4914F6CDD1D) }
 fn b(&mut self,k:u64)->u64{ self.n()%k } }

fn w(r:&mut R)->u128{ match r.b(6){0=>0,1=>1,2=>u128::MAX,3=>r.b(300) as u128,4=>1u128<<r.b(128),_=>((r.n() as u128)<<64)|r.n() as u128}}
fn t_u8(r:&mut R){ for i in 0..700{ let a=w(r) as u8; let b=w(r) as u8; let k=r.b(200) as u32; let e=r.b(9) as u32;
println!("{} u8 wr {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.wrapping_add(b),a.wrapping_sub(b),a.wrapping_mul(b),a.wrapping_neg(),a.wrapping_shl(k),a.wrapping_shr(k),a.wrapping_pow(e));
println!("{} u8 ch {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_add(b),a.checked_sub(b),a.checked_mul(b),a.checked_div(b),a.checked_rem(b),a.checked_neg(),a.checked_shl(k),a.checked_shr(k),a.checked_pow(e),a.checked_div_euclid(b),a.checked_rem_euclid(b));
println!("{} u8 ov {:?} {:?} {:?} {:?} {:?}",i,a.overflowing_add(b),a.overflowing_sub(b),a.overflowing_mul(b),a.overflowing_shl(k),a.overflowing_pow(e));
println!("{} u8 sa {:?} {:?} {:?} {:?}",i,a.saturating_add(b),a.saturating_sub(b),a.saturating_mul(b),a.saturating_pow(e));
println!("{} u8 bi {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.leading_zeros(),a.trailing_zeros(),a.count_ones(),a.leading_ones(),a.trailing_ones(),a.rotate_left(k),a.rotate_right(k),a.swap_bytes(),a.reverse_bits(),!a,a&b,a|b,a^b);
println!("{} u8 lg {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_ilog2(),a.checked_ilog10(),a.checked_ilog(u8::from_str_radix("7",10).unwrap()),a.abs_diff(b),a.to_be_bytes(),a.to_le_bytes());
println!("{} u8 u  {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.is_power_of_two(),a.checked_next_power_of_two(),a.isqrt(),a.midpoint(b),if b!=0{a.div_ceil(b)}else{0},a.checked_next_multiple_of(b),a.checked_add_signed(b as i8));
println!("{} u8 ca {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a as u8,a as u16,a as u32,a as u64,a as u128,a as i8,a as i16,a as i32,a as i64,a as i128,a as f32,a as f64);
println!("{} u8 cm {:?} {:?} {:?} {:?}",i,a.cmp(&b),a<b,a.min(b),a.max(b));
println!("{} u8 tf {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,u8::try_from(a).ok(),u16::try_from(a).ok(),u32::try_from(a).ok(),u64::try_from(a).ok(),u128::try_from(a).ok(),i8::try_from(a).ok(),i16::try_from(a).ok(),i32::try_from(a).ok(),i64::try_from(a).ok(),i128::try_from(a).ok());
let x=r.b(35) as u32+2; let x=if x>36{36}else{x};
println!("{} fm {} {:x} {:X} {:o} {:b} {:e} {:#x} {:#010b} {:+} {:>45}| {:<45}| {:^45}| {:*^9}| {:050} {:#050x}",i,a,a,a,a,a,a,a,a,a,a,a,a,a,a,a);
let q=format!("{}",b); println!("{} pr {:?} {:?} {:?}",i,q.parse::<u8>(),u8::from_str_radix(&q,x),u8::from_str_radix(&format!("{:x}",a),16));
}}
fn t_u16(r:&mut R){ for i in 0..700{ let a=w(r) as u16; let b=w(r) as u16; let k=r.b(200) as u32; let e=r.b(9) as u32;
println!("{} u16 wr {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.wrapping_add(b),a.wrapping_sub(b),a.wrapping_mul(b),a.wrapping_neg(),a.wrapping_shl(k),a.wrapping_shr(k),a.wrapping_pow(e));
println!("{} u16 ch {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_add(b),a.checked_sub(b),a.checked_mul(b),a.checked_div(b),a.checked_rem(b),a.checked_neg(),a.checked_shl(k),a.checked_shr(k),a.checked_pow(e),a.checked_div_euclid(b),a.checked_rem_euclid(b));
println!("{} u16 ov {:?} {:?} {:?} {:?} {:?}",i,a.overflowing_add(b),a.overflowing_sub(b),a.overflowing_mul(b),a.overflowing_shl(k),a.overflowing_pow(e));
println!("{} u16 sa {:?} {:?} {:?} {:?}",i,a.saturating_add(b),a.saturating_sub(b),a.saturating_mul(b),a.saturating_pow(e));
println!("{} u16 bi {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.leading_zeros(),a.trailing_zeros(),a.count_ones(),a.leading_ones(),a.trailing_ones(),a.rotate_left(k),a.rotate_right(k),a.swap_bytes(),a.reverse_bits(),!a,a&b,a|b,a^b);
println!("{} u16 lg {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_ilog2(),a.checked_ilog10(),a.checked_ilog(u16::from_str_radix("7",10).unwrap()),a.abs_diff(b),a.to_be_bytes(),a.to_le_bytes());
println!("{} u16 u  {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.is_power_of_two(),a.checked_next_power_of_two(),a.isqrt(),a.midpoint(b),if b!=0{a.div_ceil(b)}else{0},a.checked_next_multiple_of(b),a.checked_add_signed(b as i16));
println!("{} u16 ca {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a as u8,a as u16,a as u32,a as u64,a as u128,a as i8,a as i16,a as i32,a as i64,a as i128,a as f32,a as f64);
println!("{} u16 cm {:?} {:?} {:?} {:?}",i,a.cmp(&b),a<b,a.min(b),a.max(b));
println!("{} u16 tf {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,u8::try_from(a).ok(),u16::try_from(a).ok(),u32::try_from(a).ok(),u64::try_from(a).ok(),u128::try_from(a).ok(),i8::try_from(a).ok(),i16::try_from(a).ok(),i32::try_from(a).ok(),i64::try_from(a).ok(),i128::try_from(a).ok());
let x=r.b(35) as u32+2; let x=if x>36{36}else{x};
println!("{} fm {} {:x} {:X} {:o} {:b} {:e} {:#x} {:#010b} {:+} {:>45}| {:<45}| {:^45}| {:*^9}| {:050} {:#050x}",i,a,a,a,a,a,a,a,a,a,a,a,a,a,a,a);
let q=format!("{}",b); println!("{} pr {:?} {:?} {:?}",i,q.parse::<u16>(),u16::from_str_radix(&q,x),u16::from_str_radix(&format!("{:x}",a),16));
}}
fn t_u32(r:&mut R){ for i in 0..700{ let a=w(r) as u32; let b=w(r) as u32; let k=r.b(200) as u32; let e=r.b(9) as u32;
println!("{} u32 wr {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.wrapping_add(b),a.wrapping_sub(b),a.wrapping_mul(b),a.wrapping_neg(),a.wrapping_shl(k),a.wrapping_shr(k),a.wrapping_pow(e));
println!("{} u32 ch {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_add(b),a.checked_sub(b),a.checked_mul(b),a.checked_div(b),a.checked_rem(b),a.checked_neg(),a.checked_shl(k),a.checked_shr(k),a.checked_pow(e),a.checked_div_euclid(b),a.checked_rem_euclid(b));
println!("{} u32 ov {:?} {:?} {:?} {:?} {:?}",i,a.overflowing_add(b),a.overflowing_sub(b),a.overflowing_mul(b),a.overflowing_shl(k),a.overflowing_pow(e));
println!("{} u32 sa {:?} {:?} {:?} {:?}",i,a.saturating_add(b),a.saturating_sub(b),a.saturating_mul(b),a.saturating_pow(e));
println!("{} u32 bi {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.leading_zeros(),a.trailing_zeros(),a.count_ones(),a.leading_ones(),a.trailing_ones(),a.rotate_left(k),a.rotate_right(k),a.swap_bytes(),a.reverse_bits(),!a,a&b,a|b,a^b);
println!("{} u32 lg {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_ilog2(),a.checked_ilog10(),a.checked_ilog(u32::from_str_radix("7",10).unwrap()),a.abs_diff(b),a.to_be_bytes(),a.to_le_bytes());
println!("{} u32 u  {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.is_power_of_two(),a.checked_next_power_of_two(),a.isqrt(),a.midpoint(b),if b!=0{a.div_ceil(b)}else{0},a.checked_next_multiple_of(b),a.checked_add_signed(b as i32));
println!("{} u32 ca {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a as u8,a as u16,a as u32,a as u64,a as u128,a as i8,a as i16,a as i32,a as i64,a as i128,a as f32,a as f64);
println!("{} u32 cm {:?} {:?} {:?} {:?}",i,a.cmp(&b),a<b,a.min(b),a.max(b));
println!("{} u32 tf {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,u8::try_from(a).ok(),u16::try_from(a).ok(),u32::try_from(a).ok(),u64::try_from(a).ok(),u128::try_from(a).ok(),i8::try_from(a).ok(),i16::try_from(a).ok(),i32::try_from(a).ok(),i64::try_from(a).ok(),i128::try_from(a).ok());
let x=r.b(35) as u32+2; let x=if x>36{36}else{x};
println!("{} fm {} {:x} {:X} {:o} {:b} {:e} {:#x} {:#010b} {:+} {:>45}| {:<45}| {:^45}| {:*^9}| {:050} {:#050x}",i,a,a,a,a,a,a,a,a,a,a,a,a,a,a,a);
let q=format!("{}",b); println!("{} pr {:?} {:?} {:?}",i,q.parse::<u32>(),u32::from_str_radix(&q,x),u32::from_str_radix(&format!("{:x}",a),16));
}}
fn t_u64(r:&mut R){ for i in 0..700{ let a=w(r) as u64; let b=w(r) as u64; let k=r.b(200) as u32; let e=r.b(9) as u32;
println!("{} u64 wr {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.wrapping_add(b),a.wrapping_sub(b),a.wrapping_mul(b),a.wrapping_neg(),a.wrapping_shl(k),a.wrapping_shr(k),a.wrapping_pow(e));
println!("{} u64 ch {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_add(b),a.checked_sub(b),a.checked_mul(b),a.checked_div(b),a.checked_rem(b),a.checked_neg(),a.checked_shl(k),a.checked_shr(k),a.checked_pow(e),a.checked_div_euclid(b),a.checked_rem_euclid(b));
println!("{} u64 ov {:?} {:?} {:?} {:?} {:?}",i,a.overflowing_add(b),a.overflowing_sub(b),a.overflowing_mul(b),a.overflowing_shl(k),a.overflowing_pow(e));
println!("{} u64 sa {:?} {:?} {:?} {:?}",i,a.saturating_add(b),a.saturating_sub(b),a.saturating_mul(b),a.saturating_pow(e));
println!("{} u64 bi {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.leading_zeros(),a.trailing_zeros(),a.count_ones(),a.leading_ones(),a.trailing_ones(),a.rotate_left(k),a.rotate_right(k),a.swap_bytes(),a.reverse_bits(),!a,a&b,a|b,a^b);
println!("{} u64 lg {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_ilog2(),a.checked_ilog10(),a.checked_ilog(u64::from_str_radix("7",10).unwrap()),a.abs_diff(b),a.to_be_bytes(),a.to_le_bytes());
println!("{} u64 u  {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.is_power_of_two(),a.checked_next_power_of_two(),a.isqrt(),a.midpoint(b),if b!=0{a.div_ceil(b)}else{0},a.checked_next_multiple_of(b),a.checked_add_signed(b as i64));
println!("{} u64 ca {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a as u8,a as u16,a as u32,a as u64,a as u128,a as i8,a as i16,a as i32,a as i64,a as i128,a as f32,a as f64);
println!("{} u64 cm {:?} {:?} {:?} {:?}",i,a.cmp(&b),a<b,a.min(b),a.max(b));
println!("{} u64 tf {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,u8::try_from(a).ok(),u16::try_from(a).ok(),u32::try_from(a).ok(),u64::try_from(a).ok(),u128::try_from(a).ok(),i8::try_from(a).ok(),i16::try_from(a).ok(),i32::try_from(a).ok(),i64::try_from(a).ok(),i128::try_from(a).ok());
let x=r.b(35) as u32+2; let x=if x>36{36}else{x};
println!("{} fm {} {:x} {:X} {:o} {:b} {:e} {:#x} {:#010b} {:+} {:>45}| {:<45}| {:^45}| {:*^9}| {:050} {:#050x}",i,a,a,a,a,a,a,a,a,a,a,a,a,a,a,a);
let q=format!("{}",b); println!("{} pr {:?} {:?} {:?}",i,q.parse::<u64>(),u64::from_str_radix(&q,x),u64::from_str_radix(&format!("{:x}",a),16));
}}
fn t_u128(r:&mut R){ for i in 0..700{ let a=w(r) as u128; let b=w(r) as u128; let k=r.b(200) as u32; let e=r.b(9) as u32;
println!("{} u128 wr {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.wrapping_add(b),a.wrapping_sub(b),a.wrapping_mul(b),a.wrapping_neg(),a.wrapping_shl(k),a.wrapping_shr(k),a.wrapping_pow(e));
println!("{} u128 ch {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_add(b),a.checked_sub(b),a.checked_mul(b),a.checked_div(b),a.checked_rem(b),a.checked_neg(),a.checked_shl(k),a.checked_shr(k),a.checked_pow(e),a.checked_div_euclid(b),a.checked_rem_euclid(b));
println!("{} u128 ov {:?} {:?} {:?} {:?} {:?}",i,a.overflowing_add(b),a.overflowing_sub(b),a.overflowing_mul(b),a.overflowing_shl(k),a.overflowing_pow(e));
println!("{} u128 sa {:?} {:?} {:?} {:?}",i,a.saturating_add(b),a.saturating_sub(b),a.saturating_mul(b),a.saturating_pow(e));
println!("{} u128 bi {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.leading_zeros(),a.trailing_zeros(),a.count_ones(),a.leading_ones(),a.trailing_ones(),a.rotate_left(k),a.rotate_right(k),a.swap_bytes(),a.reverse_bits(),!a,a&b,a|b,a^b);
println!("{} u128 lg {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_ilog2(),a.checked_ilog10(),a.checked_ilog(u128::from_str_radix("7",10).unwrap()),a.abs_diff(b),a.to_be_bytes(),a.to_le_bytes());
println!("{} u128 u  {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.is_power_of_two(),a.checked_next_power_of_two(),a.isqrt(),a.midpoint(b),if b!=0{a.div_ceil(b)}else{0},a.checked_next_multiple_of(b),a.checked_add_signed(b as i128));
println!("{} u128 ca {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a as u8,a as u16,a as u32,a as u64,a as u128,a as i8,a as i16,a as i32,a as i64,a as i128,a as f32,a as f64);
println!("{} u128 cm {:?} {:?} {:?} {:?}",i,a.cmp(&b),a<b,a.min(b),a.max(b));
println!("{} u128 tf {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,u8::try_from(a).ok(),u16::try_from(a).ok(),u32::try_from(a).ok(),u64::try_from(a).ok(),u128::try_from(a).ok(),i8::try_from(a).ok(),i16::try_from(a).ok(),i32::try_from(a).ok(),i64::try_from(a).ok(),i128::try_from(a).ok());
let x=r.b(35) as u32+2; let x=if x>36{36}else{x};
println!("{} fm {} {:x} {:X} {:o} {:b} {:e} {:#x} {:#010b} {:+} {:>45}| {:<45}| {:^45}| {:*^9}| {:050} {:#050x}",i,a,a,a,a,a,a,a,a,a,a,a,a,a,a,a);
let q=format!("{}",b); println!("{} pr {:?} {:?} {:?}",i,q.parse::<u128>(),u128::from_str_radix(&q,x),u128::from_str_radix(&format!("{:x}",a),16));
}}
fn t_i8(r:&mut R){ for i in 0..700{ let a=w(r) as i8; let b=w(r) as i8; let k=r.b(200) as u32; let e=r.b(9) as u32;
println!("{} i8 wr {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.wrapping_add(b),a.wrapping_sub(b),a.wrapping_mul(b),a.wrapping_neg(),a.wrapping_shl(k),a.wrapping_shr(k),a.wrapping_pow(e));
println!("{} i8 ch {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_add(b),a.checked_sub(b),a.checked_mul(b),a.checked_div(b),a.checked_rem(b),a.checked_neg(),a.checked_shl(k),a.checked_shr(k),a.checked_pow(e),a.checked_div_euclid(b),a.checked_rem_euclid(b));
println!("{} i8 ov {:?} {:?} {:?} {:?} {:?}",i,a.overflowing_add(b),a.overflowing_sub(b),a.overflowing_mul(b),a.overflowing_shl(k),a.overflowing_pow(e));
println!("{} i8 sa {:?} {:?} {:?} {:?}",i,a.saturating_add(b),a.saturating_sub(b),a.saturating_mul(b),a.saturating_pow(e));
println!("{} i8 bi {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.leading_zeros(),a.trailing_zeros(),a.count_ones(),a.leading_ones(),a.trailing_ones(),a.rotate_left(k),a.rotate_right(k),a.swap_bytes(),a.reverse_bits(),!a,a&b,a|b,a^b);
println!("{} i8 lg {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_ilog2(),a.checked_ilog10(),a.checked_ilog(i8::from_str_radix("7",10).unwrap()),a.abs_diff(b),a.to_be_bytes(),a.to_le_bytes());
println!("{} i8 i  {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_abs(),a.unsigned_abs(),a.signum(),a.is_negative(),a.checked_isqrt(),a.wrapping_abs(),a.checked_add_unsigned(b as u8),a.saturating_abs());
println!("{} i8 ca {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a as u8,a as u16,a as u32,a as u64,a as u128,a as i8,a as i16,a as i32,a as i64,a as i128,a as f32,a as f64);
println!("{} i8 cm {:?} {:?} {:?} {:?}",i,a.cmp(&b),a<b,a.min(b),a.max(b));
println!("{} i8 tf {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,u8::try_from(a).ok(),u16::try_from(a).ok(),u32::try_from(a).ok(),u64::try_from(a).ok(),u128::try_from(a).ok(),i8::try_from(a).ok(),i16::try_from(a).ok(),i32::try_from(a).ok(),i64::try_from(a).ok(),i128::try_from(a).ok());
let x=r.b(35) as u32+2; let x=if x>36{36}else{x};
println!("{} fm {} {:x} {:X} {:o} {:b} {:e} {:#x} {:#010b} {:+} {:>45}| {:<45}| {:^45}| {:*^9}| {:050} {:#050x}",i,a,a,a,a,a,a,a,a,a,a,a,a,a,a,a);
let q=format!("{}",b); println!("{} pr {:?} {:?} {:?}",i,q.parse::<i8>(),i8::from_str_radix(&q,x),i8::from_str_radix(&format!("{:x}",a),16));
}}
fn t_i16(r:&mut R){ for i in 0..700{ let a=w(r) as i16; let b=w(r) as i16; let k=r.b(200) as u32; let e=r.b(9) as u32;
println!("{} i16 wr {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.wrapping_add(b),a.wrapping_sub(b),a.wrapping_mul(b),a.wrapping_neg(),a.wrapping_shl(k),a.wrapping_shr(k),a.wrapping_pow(e));
println!("{} i16 ch {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_add(b),a.checked_sub(b),a.checked_mul(b),a.checked_div(b),a.checked_rem(b),a.checked_neg(),a.checked_shl(k),a.checked_shr(k),a.checked_pow(e),a.checked_div_euclid(b),a.checked_rem_euclid(b));
println!("{} i16 ov {:?} {:?} {:?} {:?} {:?}",i,a.overflowing_add(b),a.overflowing_sub(b),a.overflowing_mul(b),a.overflowing_shl(k),a.overflowing_pow(e));
println!("{} i16 sa {:?} {:?} {:?} {:?}",i,a.saturating_add(b),a.saturating_sub(b),a.saturating_mul(b),a.saturating_pow(e));
println!("{} i16 bi {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.leading_zeros(),a.trailing_zeros(),a.count_ones(),a.leading_ones(),a.trailing_ones(),a.rotate_left(k),a.rotate_right(k),a.swap_bytes(),a.reverse_bits(),!a,a&b,a|b,a^b);
println!("{} i16 lg {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_ilog2(),a.checked_ilog10(),a.checked_ilog(i16::from_str_radix("7",10).unwrap()),a.abs_diff(b),a.to_be_bytes(),a.to_le_bytes());
println!("{} i16 i  {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_abs(),a.unsigned_abs(),a.signum(),a.is_negative(),a.checked_isqrt(),a.wrapping_abs(),a.checked_add_unsigned(b as u16),a.saturating_abs());
println!("{} i16 ca {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a as u8,a as u16,a as u32,a as u64,a as u128,a as i8,a as i16,a as i32,a as i64,a as i128,a as f32,a as f64);
println!("{} i16 cm {:?} {:?} {:?} {:?}",i,a.cmp(&b),a<b,a.min(b),a.max(b));
println!("{} i16 tf {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,u8::try_from(a).ok(),u16::try_from(a).ok(),u32::try_from(a).ok(),u64::try_from(a).ok(),u128::try_from(a).ok(),i8::try_from(a).ok(),i16::try_from(a).ok(),i32::try_from(a).ok(),i64::try_from(a).ok(),i128::try_from(a).ok());
let x=r.b(35) as u32+2; let x=if x>36{36}else{x};
println!("{} fm {} {:x} {:X} {:o} {:b} {:e} {:#x} {:#010b} {:+} {:>45}| {:<45}| {:^45}| {:*^9}| {:050} {:#050x}",i,a,a,a,a,a,a,a,a,a,a,a,a,a,a,a);
let q=format!("{}",b); println!("{} pr {:?} {:?} {:?}",i,q.parse::<i16>(),i16::from_str_radix(&q,x),i16::from_str_radix(&format!("{:x}",a),16));
}}
fn t_i32(r:&mut R){ for i in 0..700{ let a=w(r) as i32; let b=w(r) as i32; let k=r.b(200) as u32; let e=r.b(9) as u32;
println!("{} i32 wr {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.wrapping_add(b),a.wrapping_sub(b),a.wrapping_mul(b),a.wrapping_neg(),a.wrapping_shl(k),a.wrapping_shr(k),a.wrapping_pow(e));
println!("{} i32 ch {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_add(b),a.checked_sub(b),a.checked_mul(b),a.checked_div(b),a.checked_rem(b),a.checked_neg(),a.checked_shl(k),a.checked_shr(k),a.checked_pow(e),a.checked_div_euclid(b),a.checked_rem_euclid(b));
println!("{} i32 ov {:?} {:?} {:?} {:?} {:?}",i,a.overflowing_add(b),a.overflowing_sub(b),a.overflowing_mul(b),a.overflowing_shl(k),a.overflowing_pow(e));
println!("{} i32 sa {:?} {:?} {:?} {:?}",i,a.saturating_add(b),a.saturating_sub(b),a.saturating_mul(b),a.saturating_pow(e));
println!("{} i32 bi {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.leading_zeros(),a.trailing_zeros(),a.count_ones(),a.leading_ones(),a.trailing_ones(),a.rotate_left(k),a.rotate_right(k),a.swap_bytes(),a.reverse_bits(),!a,a&b,a|b,a^b);
println!("{} i32 lg {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_ilog2(),a.checked_ilog10(),a.checked_ilog(i32::from_str_radix("7",10).unwrap()),a.abs_diff(b),a.to_be_bytes(),a.to_le_bytes());
println!("{} i32 i  {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_abs(),a.unsigned_abs(),a.signum(),a.is_negative(),a.checked_isqrt(),a.wrapping_abs(),a.checked_add_unsigned(b as u32),a.saturating_abs());
println!("{} i32 ca {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a as u8,a as u16,a as u32,a as u64,a as u128,a as i8,a as i16,a as i32,a as i64,a as i128,a as f32,a as f64);
println!("{} i32 cm {:?} {:?} {:?} {:?}",i,a.cmp(&b),a<b,a.min(b),a.max(b));
println!("{} i32 tf {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,u8::try_from(a).ok(),u16::try_from(a).ok(),u32::try_from(a).ok(),u64::try_from(a).ok(),u128::try_from(a).ok(),i8::try_from(a).ok(),i16::try_from(a).ok(),i32::try_from(a).ok(),i64::try_from(a).ok(),i128::try_from(a).ok());
let x=r.b(35) as u32+2; let x=if x>36{36}else{x};
println!("{} fm {} {:x} {:X} {:o} {:b} {:e} {:#x} {:#010b} {:+} {:>45}| {:<45}| {:^45}| {:*^9}| {:050} {:#050x}",i,a,a,a,a,a,a,a,a,a,a,a,a,a,a,a);
let q=format!("{}",b); println!("{} pr {:?} {:?} {:?}",i,q.parse::<i32>(),i32::from_str_radix(&q,x),i32::from_str_radix(&format!("{:x}",a),16));
}}
fn t_i64(r:&mut R){ for i in 0..700{ let a=w(r) as i64; let b=w(r) as i64; let k=r.b(200) as u32; let e=r.b(9) as u32;
println!("{} i64 wr {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.wrapping_add(b),a.wrapping_sub(b),a.wrapping_mul(b),a.wrapping_neg(),a.wrapping_shl(k),a.wrapping_shr(k),a.wrapping_pow(e));
println!("{} i64 ch {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_add(b),a.checked_sub(b),a.checked_mul(b),a.checked_div(b),a.checked_rem(b),a.checked_neg(),a.checked_shl(k),a.checked_shr(k),a.checked_pow(e),a.checked_div_euclid(b),a.checked_rem_euclid(b));
println!("{} i64 ov {:?} {:?} {:?} {:?} {:?}",i,a.overflowing_add(b),a.overflowing_sub(b),a.overflowing_mul(b),a.overflowing_shl(k),a.overflowing_pow(e));
println!("{} i64 sa {:?} {:?} {:?} {:?}",i,a.saturating_add(b),a.saturating_sub(b),a.saturating_mul(b),a.saturating_pow(e));
println!("{} i64 bi {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.leading_zeros(),a.trailing_zeros(),a.count_ones(),a.leading_ones(),a.trailing_ones(),a.rotate_left(k),a.rotate_right(k),a.swap_bytes(),a.reverse_bits(),!a,a&b,a|b,a^b);
println!("{} i64 lg {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_ilog2(),a.checked_ilog10(),a.checked_ilog(i64::from_str_radix("7",10).unwrap()),a.abs_diff(b),a.to_be_bytes(),a.to_le_bytes());
println!("{} i64 i  {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_abs(),a.unsigned_abs(),a.signum(),a.is_negative(),a.checked_isqrt(),a.wrapping_abs(),a.checked_add_unsigned(b as u64),a.saturating_abs());
println!("{} i64 ca {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a as u8,a as u16,a as u32,a as u64,a as u128,a as i8,a as i16,a as i32,a as i64,a as i128,a as f32,a as f64);
println!("{} i64 cm {:?} {:?} {:?} {:?}",i,a.cmp(&b),a<b,a.min(b),a.max(b));
println!("{} i64 tf {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,u8::try_from(a).ok(),u16::try_from(a).ok(),u32::try_from(a).ok(),u64::try_from(a).ok(),u128::try_from(a).ok(),i8::try_from(a).ok(),i16::try_from(a).ok(),i32::try_from(a).ok(),i64::try_from(a).ok(),i128::try_from(a).ok());
let x=r.b(35) as u32+2; let x=if x>36{36}else{x};
println!("{} fm {} {:x} {:X} {:o} {:b} {:e} {:#x} {:#010b} {:+} {:>45}| {:<45}| {:^45}| {:*^9}| {:050} {:#050x}",i,a,a,a,a,a,a,a,a,a,a,a,a,a,a,a);
let q=format!("{}",b); println!("{} pr {:?} {:?} {:?}",i,q.parse::<i64>(),i64::from_str_radix(&q,x),i64::from_str_radix(&format!("{:x}",a),16));
}}
fn t_i128(r:&mut R){ for i in 0..700{ let a=w(r) as i128; let b=w(r) as i128; let k=r.b(200) as u32; let e=r.b(9) as u32;
println!("{} i128 wr {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.wrapping_add(b),a.wrapping_sub(b),a.wrapping_mul(b),a.wrapping_neg(),a.wrapping_shl(k),a.wrapping_shr(k),a.wrapping_pow(e));
println!("{} i128 ch {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_add(b),a.checked_sub(b),a.checked_mul(b),a.checked_div(b),a.checked_rem(b),a.checked_neg(),a.checked_shl(k),a.checked_shr(k),a.checked_pow(e),a.checked_div_euclid(b),a.checked_rem_euclid(b));
println!("{} i128 ov {:?} {:?} {:?} {:?} {:?}",i,a.overflowing_add(b),a.overflowing_sub(b),a.overflowing_mul(b),a.overflowing_shl(k),a.overflowing_pow(e));
println!("{} i128 sa {:?} {:?} {:?} {:?}",i,a.saturating_add(b),a.saturating_sub(b),a.saturating_mul(b),a.saturating_pow(e));
println!("{} i128 bi {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.leading_zeros(),a.trailing_zeros(),a.count_ones(),a.leading_ones(),a.trailing_ones(),a.rotate_left(k),a.rotate_right(k),a.swap_bytes(),a.reverse_bits(),!a,a&b,a|b,a^b);
println!("{} i128 lg {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_ilog2(),a.checked_ilog10(),a.checked_ilog(i128::from_str_radix("7",10).unwrap()),a.abs_diff(b),a.to_be_bytes(),a.to_le_bytes());
println!("{} i128 i  {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a.checked_abs(),a.unsigned_abs(),a.signum(),a.is_negative(),a.checked_isqrt(),a.wrapping_abs(),a.checked_add_unsigned(b as u128),a.saturating_abs());
println!("{} i128 ca {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,a as u8,a as u16,a as u32,a as u64,a as u128,a as i8,a as i16,a as i32,a as i64,a as i128,a as f32,a as f64);
println!("{} i128 cm {:?} {:?} {:?} {:?}",i,a.cmp(&b),a<b,a.min(b),a.max(b));
println!("{} i128 tf {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?} {:?}",i,u8::try_from(a).ok(),u16::try_from(a).ok(),u32::try_from(a).ok(),u64::try_from(a).ok(),u128::try_from(a).ok(),i8::try_from(a).ok(),i16::try_from(a).ok(),i32::try_from(a).ok(),i64::try_from(a).ok(),i128::try_from(a).ok());
let x=r.b(35) as u32+2; let x=if x>36{36}else{x};
println!("{} fm {} {:x} {:X} {:o} {:b} {:e} {:#x} {:#010b} {:+} {:>45}| {:<45}| {:^45}| {:*^9}| {:050} {:#050x}",i,a,a,a,a,a,a,a,a,a,a,a,a,a,a,a);
let q=format!("{}",b); println!("{} pr {:?} {:?} {:?}",i,q.parse::<i128>(),i128::from_str_radix(&q,x),i128::from_str_radix(&format!("{:x}",a),16));
}}
fn main(){ let mut r=R(1234567891); t_u8(&mut r);t_u16(&mut r);t_u32(&mut r);t_u64(&mut r);t_u128(&mut r);t_i8(&mut r);t_i16(&mut r);t_i32(&mut r);t_i64(&mut r);t_i128(&mut r); for t in ["","+","-","+5","-5","-0","256","00000000000000000000000000000000000000000001","１","1_0"," 1"]{ println!("{:?} {:?} {:?} {:?}",t,t.parse::<u8>(),t.parse::<i8>(),t.parse::<u128>()); }}