//! What `src/fsot/native.py` calls. Every message is a list of i64.
//!
//! Replies start with a status: 0 and the result, or 1 and an error text, one byte per number.

use std::panic::{catch_unwind, AssertUnwindSafe};
use std::slice;

use crate::grammar::{Arc, Grammar, Score};
use crate::{closure, words};

type Reply = Result<Vec<i64>, &'static str>;

struct Reader<'a>(&'a [i64]);

impl Reader<'_> {
    fn take(&mut self, n: usize) -> Vec<i64> {
        let (head, tail) = self.0.split_at(n);
        self.0 = tail;
        head.to_vec()
    }
    fn int(&mut self) -> i64 {
        self.take(1)[0]
    }
    fn size(&mut self) -> usize {
        usize::try_from(self.int()).expect("a size is not negative")
    }
    fn score(&mut self, constraints: usize) -> Score {
        let dim = self.size();
        Score { dim, weights: (0..constraints).map(|_| self.take(dim)).collect() }
    }
}

/// constraints, states, inputs, outputs, forbidden, arcs;
/// states x outputs x (next or -1, profile); arcs x (from, input, to, output, profile).
fn read_grammar(r: &mut Reader) -> Grammar {
    let (constraints, states, inputs, outputs) = (r.size(), r.size(), r.size(), r.size());
    let (forbidden, arcs) = (r.size() != 0, r.size());
    let mut cell = || {
        let (to, profile) = (r.int(), r.take(constraints));
        usize::try_from(to).ok().map(|to| (to, profile))
    };
    let step = (0..states).map(|_| (0..outputs).map(|_| cell()).collect()).collect();
    let mut arc =
        || Arc { from: r.size(), input: r.size(), to: r.size(), output: r.size(), cost: r.take(constraints) };
    let arcs = (0..arcs).map(|_| arc()).collect();
    Grammar { constraints, states, inputs, step, arcs, forbidden }
}

fn put_outputs<'a>(reply: &mut Vec<i64>, outputs: impl ExactSizeIterator<Item = &'a Vec<usize>>) {
    reply.push(outputs.len() as i64);
    for o in outputs {
        reply.push(o.len() as i64);
        reply.extend(o.iter().map(|&x| x as i64));
    }
}

/// Request: 0, cap, threads, score | 1, score, word | 2, word.
fn answer(g: &Grammar, r: &mut Reader) -> Reply {
    match r.int() {
        0 => {
            let (cap, threads) = (r.size(), r.size());
            let c = closure::closure(g, &r.score(g.constraints), cap, threads)?;
            let mut reply = vec![c.closed as i64, c.vectors as i64];
            reply.extend(c.by_length.iter().map(|&x| x as i64));
            Ok(reply)
        }
        1 => {
            let score = r.score(g.constraints);
            let word: Vec<usize> = r.0.iter().map(|&x| x as usize).collect();
            let Some((low, outputs)) = words::optimum(g, &word, &score)? else { return Ok(vec![]) };
            let mut reply = low;
            put_outputs(&mut reply, outputs.iter());
            Ok(reply)
        }
        2 => {
            let word: Vec<usize> = r.0.iter().map(|&x| x as usize).collect();
            let mut reply = vec![];
            for (profile, outputs) in words::contenders(g, &word)? {
                reply.extend(profile);
                put_outputs(&mut reply, outputs.iter());
            }
            Ok(reply)
        }
        _ => Err("unknown request"),
    }
}

/// # Safety
/// `data` points to `len` numbers in the layout of `read_grammar`. Null if they are malformed.
#[no_mangle]
pub unsafe extern "C" fn fsot_grammar(data: *const i64, len: usize) -> *mut Grammar {
    let mut r = Reader(slice::from_raw_parts(data, len));
    match catch_unwind(AssertUnwindSafe(|| read_grammar(&mut r))) {
        Ok(g) => Box::into_raw(Box::new(g)),
        Err(_) => std::ptr::null_mut(),
    }
}

/// # Safety
/// `g` comes from `fsot_grammar` and is not used again.
#[no_mangle]
pub unsafe extern "C" fn fsot_grammar_free(g: *mut Grammar) {
    drop(Box::from_raw(g));
}

/// # Safety
/// `g` comes from `fsot_grammar`; `data` points to `len` numbers in the layout of `answer`.
#[no_mangle]
pub unsafe extern "C" fn fsot_ask(g: *const Grammar, data: *const i64, len: usize) -> *mut Vec<i64> {
    let mut r = Reader(slice::from_raw_parts(data, len));
    let g = &*g;
    let reply = catch_unwind(AssertUnwindSafe(|| answer(g, &mut r))).unwrap_or(Err("the Rust engine panicked"));
    Box::into_raw(Box::new(match reply {
        Ok(mut xs) => {
            xs.insert(0, 0);
            xs
        }
        Err(e) => std::iter::once(1).chain(e.bytes().map(i64::from)).collect(),
    }))
}

/// # Safety
/// `reply` comes from `fsot_ask`.
#[no_mangle]
pub unsafe extern "C" fn fsot_reply_len(reply: *const Vec<i64>) -> usize {
    (*reply).len()
}

/// # Safety
/// `reply` comes from `fsot_ask`.
#[no_mangle]
pub unsafe extern "C" fn fsot_reply_data(reply: *const Vec<i64>) -> *const i64 {
    (*reply).as_ptr()
}

/// # Safety
/// `reply` comes from `fsot_ask` and is not used again.
#[no_mangle]
pub unsafe extern "C" fn fsot_reply_free(reply: *mut Vec<i64>) {
    drop(Box::from_raw(reply));
}
