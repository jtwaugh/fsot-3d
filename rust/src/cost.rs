//! Scores as machine numbers (SPEC 8). A score is a list of integers compared lexicographically.

use std::fmt::Debug;

pub trait Cost: Copy + Ord + Send + Sync + Debug {
    /// Unreachable. Larger than any score, and INF + INF does not overflow.
    const INF: Self;
    /// The largest absolute value one number may have when a score holds `d` of them.
    fn limit(d: usize) -> i64;
    fn encode(xs: &[i64]) -> Self;
    fn add(self, other: Self) -> Self;
    fn sub(self, other: Self) -> Self;
    fn hash(self) -> u64;
}

macro_rules! packed {
    ($t:ty, $hash:expr) => {
        impl Cost for $t {
            const INF: Self = 1 << (<$t>::BITS - 3);
            fn limit(d: usize) -> i64 {
                let width = (<$t>::BITS as usize - 4) / d;
                if width < 3 { 0 } else { 1i64 << (width - 2).min(60) }
            }
            fn encode(xs: &[i64]) -> Self {
                let width = (<$t>::BITS as usize - 4) / xs.len();
                xs.iter().fold(0, |v, &x| (v << width) + x as $t)
            }
            #[inline(always)]
            fn add(self, other: Self) -> Self {
                self + other
            }
            #[inline(always)]
            fn sub(self, other: Self) -> Self {
                self - other
            }
            #[inline(always)]
            fn hash(self) -> u64 {
                $hash(self)
            }
        }
    };
}
packed!(i32, |x: i32| x as u32 as u64);
packed!(i64, |x: i64| x as u64);
packed!(i128, |x: i128| x as u64 ^ ((x >> 64) as u64).rotate_left(32));

/// One 64-bit integer per number: slower, but only astronomically long inputs overflow it.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Debug)]
pub struct Lex<const D: usize>(pub [i64; D]);

impl<const D: usize> Cost for Lex<D> {
    const INF: Self = Lex([1 << 61; D]);
    fn limit(_: usize) -> i64 {
        1 << 60
    }
    fn encode(xs: &[i64]) -> Self {
        Lex(xs.try_into().expect("score length"))
    }
    #[inline(always)]
    fn add(mut self, other: Self) -> Self {
        for (x, y) in self.0.iter_mut().zip(other.0) {
            *x += y;
        }
        self
    }
    #[inline(always)]
    fn sub(mut self, other: Self) -> Self {
        for (x, y) in self.0.iter_mut().zip(other.0) {
            *x -= y;
        }
        self
    }
    fn hash(self) -> u64 {
        self.0.iter().fold(0, |h, &x| mix(h, x as u64))
    }
}

#[inline(always)]
pub fn mix(h: u64, x: u64) -> u64 {
    let wide = ((h ^ x) as u128 ^ 0x9E37_79B9_7F4A_7C15).wrapping_mul(0xD6E8_FEB8_6659_FD93_A076_1D64_78BD_642F);
    (wide as u64) ^ (wide >> 64) as u64
}

/// Runs `$body` with the constant `$D` set to `$d`; an error above 16.
#[macro_export]
macro_rules! with_dim {
    ($d:expr, $D:ident => $body:expr) => {
        $crate::with_dim!(@ $d, $D, $body, 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16)
    };
    (@ $d:expr, $D:ident, $body:expr, $($k:literal)*) => {
        match $d {
            $($k => { const $D: usize = $k; $body })*
            _ => Err("a score must have 1 to 16 numbers"),
        }
    };
}

#[cfg(test)]
mod tests {
    use super::*;

    fn check<C: Cost>(d: usize) {
        let m = C::limit(d);
        if m == 0 {
            return;
        }
        let mut seed = 7u64;
        let mut draw = || -> Vec<i64> {
            (0..d)
                .map(|_| {
                    seed = mix(seed, 1);
                    [-m, -m + 1, -1, 0, 0, 0, 1, m - 1, m][seed as usize % 9]
                })
                .collect()
        };
        for _ in 0..20_000 {
            let (a, b) = (draw(), draw());
            assert_eq!(C::encode(&a).cmp(&C::encode(&b)), a.cmp(&b), "{a:?} {b:?}");
            assert!(C::encode(&a) < C::INF);
            let sum: Vec<i64> = a.iter().zip(&b).map(|(x, y)| x + y).collect();
            if sum.iter().all(|x| x.abs() <= m) {
                assert_eq!(C::encode(&a).add(C::encode(&b)), C::encode(&sum));
            }
        }
    }

    #[test]
    fn packing_keeps_order_and_sums_up_to_the_limit() {
        for d in 1..=16 {
            check::<i32>(d);
            check::<i64>(d);
            check::<i128>(d);
        }
        check::<Lex<3>>(3);
    }
}
