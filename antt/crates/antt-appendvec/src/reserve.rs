// Copyright 2026 Anthropic PBC
// SPDX-License-Identifier: Apache-2.0

//! The reservation under an [`AppendVec`](crate::AppendVec): `cap` bytes of address space
//! mapped `PROT_NONE` — committed nowhere, charged against no overcommit limit in any Linux
//! mode or on macOS — and made readable-writable in chunks, by the writer, as the written
//! prefix approaches the writable frontier. A too-small
//! address-space limit (`ulimit -v`) shows HERE, at reservation, as an error the caller reports
//! and exits on; nothing faults later on that account.

use std::ptr::NonNull;
use std::sync::atomic::{AtomicUsize, Ordering};

/// How much of the reservation is made writable at a time: large enough that the system call
/// is rare (one per 64 MiB written), small enough that commit charge tracks use.
const CHUNK: usize = 64 << 20;

/// True only under Miri (`cargo miri` alone sets `cfg(miri)`), which checks the crate's `unsafe`
/// against Rust's aliasing and memory models (docs/parallelism.md, "Tested how"). Miri models an
/// anonymous mapping only as readable and writable, and has no `mprotect`; so under it a
/// reservation is mapped accessible at once and [`Region::ensure_writable`] only moves the
/// frontier. `false` in every other build, where its two uses fold away — and harmless were it
/// ever true of one.
const MIRI: bool = cfg!(miri);

/// Why a reservation failed.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum ReserveError {
    /// `mmap` refused: usually the process's address-space limit (`RLIMIT_AS`, `ulimit -v`) is
    /// below what was asked; `errno` says.
    Refused { bytes: usize, errno: i32 },
    /// The operating system refused to commit more pages to an existing reservation.
    CommitRefused { bytes: usize, errno: i32 },
    /// the sizes asked for overflow the address computations
    TooLarge,
    /// the owner could not put in what it puts into every new reservation: a table was sized too
    /// small, the operating system would not commit the memory, or the owner met another limit of
    /// its own on the way. No function of this crate returns it: the owner does.
    NoRoom,
}

impl std::fmt::Display for ReserveError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match *self {
            ReserveError::Refused { bytes, errno } => {
                if bytes >= 1 << 30 {
                    write!(
                        f,
                        "cannot reserve {:.1} GiB",
                        bytes as f64 / (1u64 << 30) as f64
                    )?;
                } else {
                    write!(f, "cannot reserve {} MiB", bytes.div_ceil(1 << 20))?;
                }
                write!(
                    f,
                    " of address space: {}{}",
                    std::io::Error::from_raw_os_error(errno),
                    if is_memory_error(errno) {
                        " — the process or system memory limit is the usual cause"
                    } else {
                        ""
                    }
                )
            }
            ReserveError::CommitRefused { bytes, errno } => write!(
                f,
                "cannot commit {} MiB for an interner index: {} — the system's commit limit under \
                 strict overcommit accounting, or a memory limit on the process, is the usual cause",
                bytes.div_ceil(1 << 20),
                std::io::Error::from_raw_os_error(errno)
            ),
            ReserveError::TooLarge => write!(
                f,
                "a table size does not fit: more than 2147483647 entries (term ids and offsets \
                 are 32-bit), or a byte size that overflows"
            ),
            ReserveError::NoRoom => write!(
                f,
                "there is no room for the kernel's built-in definitions: a table is sized too small, \
                 the operating system would not commit its memory, or the thread's stack budget is \
                 all but spent"
            ),
        }
    }
}

impl std::error::Error for ReserveError {}

/// The process's address-space limit, in bytes, if the host exposes a finite per-process
/// limit. Windows has no equivalent of Unix RLIMIT_AS, so returns None there.
#[cfg(unix)]
pub fn address_space_limit() -> Option<usize> {
    let mut rl = libc::rlimit {
        rlim_cur: 0,
        rlim_max: 0,
    };
    // SAFETY: getrlimit only writes the rlimit struct passed to it; RLIMIT_AS exists on every
    // unix this builds for.
    let rc = unsafe { libc::getrlimit(libc::RLIMIT_AS, &mut rl) };
    if rc != 0 || rl.rlim_cur == libc::RLIM_INFINITY {
        return None;
    }
    usize::try_from(rl.rlim_cur).ok()
}

#[cfg(windows)]
pub fn address_space_limit() -> Option<usize> {
    None
}

/// One anonymous private mapping: `len` bytes (whole pages) from `start`, of which the first
/// `writable` (a multiple of `CHUNK`, or `len`) are `PROT_READ | PROT_WRITE` and the rest
/// `PROT_NONE` (under Miri all of it is accessible: see `MIRI`). Unmapped on drop.
pub(crate) struct Region {
    start: NonNull<u8>,
    len: usize,
    /// bytes from `start` that are readable and writable; only grows; advanced by the one
    /// writer (ensure_writable takes &self because the Region sits in the shared AppendVec, but
    /// only the Writer calls it — a relaxed atomic is enough for its own later reads, and
    /// readers never consult it: they stay below the published length, which is below it)
    writable: AtomicUsize,
}

impl Region {
    /// Reserve `bytes` (rounded up to whole pages) aligned to at least `align`.
    pub(crate) fn reserve(bytes: usize, align: usize) -> Result<Region, ReserveError> {
        let page = page_size();
        assert!(
            align <= page,
            "alignment {align} above the page size {page}: mmap cannot guarantee it"
        );
        // ensure_writable advances the frontier by whole CHUNKs and mprotect wants page-aligned
        // addresses (it returns EINVAL otherwise — every later push would be refused, no UB)
        assert_eq!(CHUNK % page, 0, "CHUNK is not a whole number of pages");
        // at least one page, a whole number of pages
        let len = bytes
            .max(1)
            .checked_add(page - 1)
            .ok_or(ReserveError::TooLarge)?
            / page
            * page;
        // offsets into one allocation must fit an isize (`ptr::add`, `slice::from_raw_parts`); a
        // 64-bit mmap refuses such a size anyway, a 32-bit one might not
        if len > isize::MAX as usize {
            return Err(ReserveError::TooLarge);
        }
        #[cfg(unix)]
        let access = if MIRI {
            libc::PROT_READ | libc::PROT_WRITE
        } else {
            libc::PROT_NONE
        };
        // SAFETY: an anonymous private mapping at an address of the kernel's choosing, with no
        // access rights, so touching it before ensure_writable faults (which is the point) —
        // except under Miri, where it is accessible at once (see MIRI). It aliases nothing. The
        // arguments are valid for mmap(2).
        #[cfg(unix)]
        let p = unsafe {
            libc::mmap(
                std::ptr::null_mut(),
                len,
                access,
                libc::MAP_PRIVATE | libc::MAP_ANONYMOUS,
                -1,
                0,
            )
        };
        #[cfg(unix)]
        if p == libc::MAP_FAILED {
            return Err(ReserveError::Refused {
                bytes: len,
                errno: errno(),
            });
        }

        #[cfg(windows)]
        let p = unsafe { windows::reserve(len, MIRI) };
        #[cfg(windows)]
        if p.is_null() {
            return Err(ReserveError::Refused {
                bytes: len,
                errno: errno(),
            });
        }

        let start = NonNull::new(p.cast::<u8>()).expect("reservation returned null");
        Ok(Region {
            start,
            len,
            writable: AtomicUsize::new(0),
        })
    }

    pub(crate) fn start(&self) -> NonNull<u8> {
        self.start
    }

    /// Make at least the first `upto` bytes writable (no-op if they already are). Called by the
    /// one writer before it writes below `upto`. `Err(errno)` if the system will not commit
    /// more (strict overcommit accounting, or a resident-memory limit).
    #[inline]
    pub(crate) fn ensure_writable(&self, upto: usize) -> Result<(), i32> {
        let have = self.writable.load(Ordering::Relaxed);
        if upto <= have {
            return Ok(());
        }
        // (checked only past the early return, which most calls take; that return needs no check, since
        // `have` never exceeds `len`)
        assert!(
            upto <= self.len,
            "asked to make bytes writable past the reservation's end"
        );
        // advance by whole chunks, never past the reservation
        let want = upto.div_ceil(CHUNK).saturating_mul(CHUNK).min(self.len);
        if !MIRI {
            // SAFETY: [start + have, start + want) lies inside this mapping (want <= len), is
            // page-aligned at both ends (have and want are multiples of CHUNK or equal len, all
            // multiples of the page size), and making our own anonymous pages accessible affects
            // no other memory.
            #[cfg(unix)]
            {
                let r = unsafe {
                    libc::mprotect(
                        self.start.as_ptr().add(have).cast(),
                        want - have,
                        libc::PROT_READ | libc::PROT_WRITE,
                    )
                };
                if r != 0 {
                    return Err(errno());
                }
            }
            #[cfg(windows)]
            {
                // SAFETY: `have <= want <= self.len`, so this offset remains within the
                // reservation owned by this Region.
                let commit_start = unsafe { self.start.as_ptr().add(have) };
                windows::commit(commit_start.cast(), want - have)?;
            }
        }
        self.writable.store(want, Ordering::Relaxed);
        Ok(())
    }
}

impl Drop for Region {
    fn drop(&mut self) {
        // SAFETY: start/len are exactly the mapping reserve made; it is unmapped once, here,
        // when the last owner (the AppendVec, dropped after every Reader and the Writer, which
        // hold Arcs to it) goes.
        #[cfg(unix)]
        let r = unsafe { libc::munmap(self.start.as_ptr().cast(), self.len) };
        #[cfg(windows)]
        let r = unsafe { windows::release(self.start.as_ptr().cast()) };
        debug_assert_eq!(r, 0, "reservation release failed: OS error {}", errno());
    }
}

#[cfg(unix)]
fn page_size() -> usize {
    // SAFETY: sysconf has no preconditions.
    let p = unsafe { libc::sysconf(libc::_SC_PAGESIZE) };
    usize::try_from(p).ok().filter(|&p| p > 0).unwrap_or(4096)
}

#[cfg(windows)]
fn page_size() -> usize {
    windows::page_size()
}

#[cfg(unix)]
fn errno() -> i32 {
    std::io::Error::last_os_error().raw_os_error().unwrap_or(0)
}

#[cfg(windows)]
fn errno() -> i32 {
    windows::last_error()
}

#[cfg(unix)]
fn is_memory_error(code: i32) -> bool {
    code == libc::ENOMEM
}

#[cfg(windows)]
fn is_memory_error(code: i32) -> bool {
    windows::is_memory_error(code)
}

#[cfg(windows)]
mod windows {
    use std::ffi::c_void;
    use std::mem::MaybeUninit;
    use std::ptr::null_mut;

    const MEM_COMMIT: u32 = 0x1000;
    const MEM_RESERVE: u32 = 0x2000;
    const MEM_RELEASE: u32 = 0x8000;
    const PAGE_NOACCESS: u32 = 0x01;
    const PAGE_READWRITE: u32 = 0x04;
    const ERROR_NOT_ENOUGH_MEMORY: i32 = 8;
    const ERROR_OUTOFMEMORY: i32 = 14;
    const ERROR_COMMITMENT_LIMIT: i32 = 1455;

    #[repr(C)]
    struct SystemInfo {
        oem_id: u32,
        page_size: u32,
        minimum_application_address: *mut c_void,
        maximum_application_address: *mut c_void,
        active_processor_mask: usize,
        number_of_processors: u32,
        processor_type: u32,
        allocation_granularity: u32,
        processor_level: u16,
        processor_revision: u16,
    }

    #[link(name = "kernel32")]
    unsafe extern "system" {
        fn VirtualAlloc(
            address: *mut c_void,
            size: usize,
            allocation_type: u32,
            protection: u32,
        ) -> *mut c_void;
        fn VirtualFree(address: *mut c_void, size: usize, free_type: u32) -> i32;
        fn GetLastError() -> u32;
        fn GetSystemInfo(info: *mut SystemInfo);
    }

    /// Reserve inaccessible address space. Under Miri, commit the whole region at once.
    pub unsafe fn reserve(size: usize, miri: bool) -> *mut c_void {
        let flags = MEM_RESERVE | if miri { MEM_COMMIT } else { 0 };
        let protection = if miri { PAGE_READWRITE } else { PAGE_NOACCESS };
        // SAFETY: the caller validates the size; Windows chooses a page-aligned, non-overlapping
        // address range and does not expose it until it is committed.
        unsafe { VirtualAlloc(null_mut(), size, flags, protection) }
    }

    /// Commit a page-aligned range inside the reservation as readable and writable.
    pub fn commit(address: *mut c_void, size: usize) -> Result<(), i32> {
        // SAFETY: the caller supplies a page-aligned subrange of a reservation returned above.
        let result = unsafe { VirtualAlloc(address, size, MEM_COMMIT, PAGE_READWRITE) };
        if result.is_null() {
            Err(last_error())
        } else if result != address {
            Err(487) // ERROR_INVALID_ADDRESS
        } else {
            Ok(())
        }
    }

    /// Release the entire reservation (MEM_RELEASE requires its original base address).
    pub unsafe fn release(address: *mut c_void) -> i32 {
        // SAFETY: the Region passes the original base address of its live reservation.
        unsafe { VirtualFree(address, 0, MEM_RELEASE) }
    }

    pub fn page_size() -> usize {
        let mut info = MaybeUninit::<SystemInfo>::uninit();
        // SAFETY: GetSystemInfo initializes every field of SYSTEM_INFO.
        unsafe {
            GetSystemInfo(info.as_mut_ptr());
            usize::try_from(info.assume_init().page_size)
                .ok()
                .filter(|&size| size > 0)
                .unwrap_or(4096)
        }
    }

    pub fn last_error() -> i32 {
        // SAFETY: GetLastError has no arguments or preconditions.
        unsafe { GetLastError() as i32 }
    }

    pub fn is_memory_error(code: i32) -> bool {
        matches!(
            code,
            ERROR_NOT_ENOUGH_MEMORY | ERROR_OUTOFMEMORY | ERROR_COMMITMENT_LIMIT
        )
    }
}
