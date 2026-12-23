//! The closure certificate of SPEC 5, searched one input length at a time (SPEC 8).

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;
use std::thread;

use crate::cost::{mix, Cost, Lex};
use crate::grammar::{Grammar, Score};
use crate::scored::Scored;
use crate::with_dim;

#[derive(Debug, PartialEq, Eq)]
pub struct Closure {
    /// True: the map is finite-state. False: not settled by this cap.
    pub closed: bool,
    pub vectors: usize,
    pub by_length: Vec<usize>,
}

/// Numbers outgrew the packed format: start again with a wider one.
struct TooNarrow;

pub fn closure(g: &Grammar, score: &Score, cap: usize, threads: usize) -> Result<Closure, &'static str> {
    if g.states >= 1 << 16 {
        return Err("the grammar has 65536 states or more");
    }
    with_dim!(score.dim, D => {
        let m = Scored::<D>::new(g, score)?;
        search::<i32, D>(&m, cap, threads)
            .or_else(|_| search::<i64, D>(&m, cap, threads))
            .or_else(|_| search::<i128, D>(&m, cap, threads))
            .or_else(|_| search::<Lex<D>, D>(&m, cap, threads))
            .map_err(|_| "scores overflow 64 bits")
    })
}

/// Relative-cost vectors, stored one after another as (reachable state, cost) lists.
struct Vectors<C> {
    hashes: Vec<u64>,
    ends: Vec<usize>,
    states: Vec<u16>,
    costs: Vec<C>,
}

impl<C: Cost> Vectors<C> {
    fn new() -> Self {
        Vectors { hashes: vec![], ends: vec![], states: vec![], costs: vec![] }
    }

    fn len(&self) -> usize {
        self.ends.len()
    }

    fn get(&self, i: usize) -> (&[u16], &[C]) {
        let from = if i == 0 { 0 } else { self.ends[i - 1] };
        (&self.states[from..self.ends[i]], &self.costs[from..self.ends[i]])
    }

    fn push(&mut self, hash: u64, (states, costs): (&[u16], &[C])) {
        self.hashes.push(hash);
        self.states.extend_from_slice(states);
        self.costs.extend_from_slice(costs);
        self.ends.push(self.states.len());
    }

    fn clear(&mut self) {
        self.hashes.clear();
        self.ends.clear();
        self.states.clear();
        self.costs.clear();
    }
}

/// A set of vectors, with linear probing. slots: 0 if empty, else the vector's number + 1
/// in the low half and the high half of its hash in the high half.
struct Set<C> {
    all: Vectors<C>,
    slots: Vec<u64>,
}

const LOW: u64 = u32::MAX as u64;

impl<C: Cost> Set<C> {
    fn new() -> Self {
        Set { all: Vectors::new(), slots: vec![0; 16] }
    }

    /// The slot that holds this vector, or the empty slot where it belongs.
    fn find(&self, hash: u64, v: (&[u16], &[C])) -> usize {
        let mask = self.slots.len() - 1;
        let mut at = hash as usize & mask;
        while self.slots[at] != 0 {
            let slot = self.slots[at];
            if (slot ^ hash) & !LOW == 0 && self.all.get((slot & LOW) as usize - 1) == v {
                break;
            }
            at = (at + 1) & mask;
        }
        at
    }

    fn contains(&self, hash: u64, v: (&[u16], &[C])) -> bool {
        self.slots[self.find(hash, v)] != 0
    }

    fn insert(&mut self, hash: u64, v: (&[u16], &[C])) {
        let at = self.find(hash, v);
        if self.slots[at] != 0 {
            return;
        }
        self.all.push(hash, v);
        assert!(self.all.len() as u64 <= LOW, "2^32 vectors in one shard");
        self.slots[at] = hash & !LOW | self.all.len() as u64;
        if self.all.len() * 2 > self.slots.len() {
            let mask = self.slots.len() * 2 - 1;
            self.slots.clear();
            self.slots.resize(mask + 1, 0);
            for (i, &h) in self.all.hashes.iter().enumerate() {
                let mut at = h as usize & mask;
                while self.slots[at] != 0 {
                    at = (at + 1) & mask;
                }
                self.slots[at] = h & !LOW | (i as u64 + 1);
            }
        }
    }
}

/// `Scored` in the number format C, laid out for the inner loop.
struct Tables<C> {
    n: usize,
    inputs: usize,
    /// arcs[ends[row]..ends[row + 1]] for row = input * n + state.
    ends: Vec<usize>,
    arcs: Vec<(u32, C)>,
    bound: Vec<C>,
    prunes: bool,
}

impl<C: Cost> Tables<C> {
    fn new<const D: usize>(m: &Scored<D>) -> Self {
        let code = |c: &Lex<D>| if *c == Lex::INF { C::INF } else { C::encode(&c.0) };
        let (mut ends, mut arcs) = (vec![0], vec![]);
        for row in m.arcs.iter().flatten() {
            arcs.extend(row.iter().map(|(to, c)| (*to as u32, code(c))));
            ends.push(arcs.len());
        }
        let bound = m.bound.iter().map(code).collect();
        Tables { n: m.states, inputs: m.inputs, ends, arcs, bound, prunes: m.prunes }
    }
}

/// One thread's working space.
struct Work<C> {
    /// The cheapest cost found for each state; INF except where `reached` has a bit.
    dense: Vec<C>,
    reached: Vec<u64>,
    states: Vec<u16>,
    costs: Vec<C>,
    /// New vectors, by shard.
    found: Vec<Vectors<C>>,
}

impl<C: Cost> Work<C> {
    fn new(n: usize, shards: usize) -> Self {
        let found = (0..shards).map(|_| Vectors::new()).collect();
        Work { dense: vec![C::INF; n], reached: vec![0; n.div_ceil(64)], states: vec![], costs: vec![], found }
    }

    #[inline(always)]
    fn reach(&mut self, to: usize, c: C) {
        self.reached[to / 64] |= 1 << (to % 64);
        self.dense[to] = self.dense[to].min(c);
    }

    /// Prunes and normalizes `dense` into (states, costs), and empties it. Returns the hash.
    fn finish(&mut self, t: &Tables<C>) -> u64 {
        self.states.clear();
        self.costs.clear();
        let mut low = C::INF;
        for (i, &word) in self.reached.iter().enumerate() {
            let mut left = word;
            while left != 0 {
                let p = i * 64 + left.trailing_zeros() as usize;
                left &= left - 1;
                let c = self.dense[p];
                if t.prunes {
                    let row = &t.bound[p * t.n..(p + 1) * t.n];
                    let beaten = |hit, (d, b): (&C, &C)| hit | (d.add(*b) < c);
                    if self.dense.iter().zip(row).fold(false, beaten) {
                        continue;
                    }
                }
                low = low.min(c);
                self.states.push(p as u16);
                self.costs.push(c);
            }
        }
        if t.prunes {
            self.dense.fill(C::INF);
        } else {
            self.states.iter().for_each(|&q| self.dense[q as usize] = C::INF);
        }
        self.reached.fill(0);
        let mut hash = self.states.len() as u64;
        for (q, c) in self.states.iter().zip(&mut self.costs) {
            *c = c.sub(low);
            hash = mix(hash, c.hash() ^ (*q as u64) << 48);
        }
        hash
    }

    /// Finds every successor of a vector that is not in `seen` yet.
    fn expand(&mut self, t: &Tables<C>, seen: &[Set<C>], (states, costs): (&[u16], &[C])) {
        for a in 0..t.inputs {
            for (&q, &c) in states.iter().zip(costs) {
                let row = a * t.n + q as usize;
                for &(to, w) in &t.arcs[t.ends[row]..t.ends[row + 1]] {
                    self.reach(to as usize, c.add(w));
                }
            }
            let hash = self.finish(t);
            let v = (&self.states[..], &self.costs[..]);
            let shard = shard_of(hash, seen.len());
            if !seen[shard].contains(hash, v) {
                self.found[shard].push(hash, v);
            }
        }
    }
}

fn shard_of(hash: u64, shards: usize) -> usize {
    ((hash >> 32) as usize * shards) >> 32
}

const CHUNK: usize = 64; // vectors one thread takes at a time
const BATCH: usize = 1 << 18; // successors computed before duplicates are removed
const SMALL: usize = 1 << 12; // successors not worth starting threads for

fn search<C: Cost, const D: usize>(m: &Scored<D>, cap: usize, threads: usize) -> Result<Closure, TooNarrow> {
    let fits = |length: usize| {
        let most = (length as i64 + 1).checked_mul(m.max_arc).and_then(|x| x.checked_add(m.max_bound));
        most.is_some_and(|x| x <= C::limit(D))
    };
    if !fits(0) {
        return Err(TooNarrow);
    }
    let (cap, threads) = (cap.max(1), threads.max(1));
    let t = Tables::<C>::new(m);
    let shards = if threads == 1 { 1 } else { 8 * threads };
    let mut seen: Vec<Set<C>> = (0..shards).map(|_| Set::new()).collect();
    let mut work: Vec<Work<C>> = (0..threads).map(|_| Work::new(t.n, shards)).collect();
    let w = &mut work[0];
    for (to, c) in m.start.iter().enumerate().filter(|(_, c)| **c != Lex::INF) {
        w.reach(to, C::encode(&c.0));
    }
    let hash = w.finish(&t);
    seen[shard_of(hash, shards)].insert(hash, (&w.states, &w.costs));

    let (mut total, mut by_length, mut done) = (1, vec![1], vec![0; shards]);
    let batch = (BATCH / t.inputs.max(1)).max(CHUNK).div_ceil(CHUNK);
    loop {
        // The vectors first reached at the last length, in chunks (shard, from, to).
        let mut chunks = vec![];
        for (s, (set, from)) in seen.iter().zip(&mut done).enumerate() {
            let to = set.all.len();
            chunks.extend((*from..to).step_by(CHUNK).map(|i| (s, i, to.min(i + CHUNK))));
            *from = to;
        }
        let before = total;
        if !chunks.is_empty() && !fits(by_length.len()) {
            return Err(TooNarrow);
        }
        for part in chunks.chunks(batch) {
            let successors: usize = part.iter().map(|(_, from, to)| (to - from) * t.inputs).sum();
            let used = if successors < SMALL { 1 } else { threads };
            expand_all(&t, &seen, &mut work[..used], part);
            merge_all(&mut seen, &mut work[..used]);
            total = seen.iter().map(|s| s.all.len()).sum();
            if total > cap {
                if cap > before {
                    by_length.push(cap - before);
                }
                return Ok(Closure { closed: false, vectors: cap, by_length });
            }
        }
        if total == before {
            return Ok(Closure { closed: true, vectors: total, by_length });
        }
        by_length.push(total - before);
    }
}

fn expand_all<C: Cost>(t: &Tables<C>, seen: &[Set<C>], work: &mut [Work<C>], chunks: &[(usize, usize, usize)]) {
    let next = AtomicUsize::new(0);
    let run = |w: &mut Work<C>| {
        while let Some(&(s, from, to)) = chunks.get(next.fetch_add(1, Ordering::Relaxed)) {
            for i in from..to {
                w.expand(t, seen, seen[s].all.get(i));
            }
        }
    };
    if let [only] = work {
        return run(only);
    }
    thread::scope(|scope| {
        for w in work {
            scope.spawn(|| run(w));
        }
    });
}

/// Moves what the threads found into `seen`. Each shard is handled by one thread.
fn merge_all<C: Cost>(seen: &mut [Set<C>], work: &mut [Work<C>]) {
    let merge = |s: usize, set: &mut Set<C>, work: &[Work<C>]| {
        for found in work.iter().map(|w| &w.found[s]) {
            for i in 0..found.len() {
                set.insert(found.hashes[i], found.get(i));
            }
        }
    };
    if work.len() == 1 {
        seen.iter_mut().enumerate().for_each(|(s, set)| merge(s, set, work));
    } else {
        let (shared, todo) = (&*work, Mutex::new(seen.iter_mut().enumerate()));
        thread::scope(|scope| {
            for _ in 0..shared.len() {
                scope.spawn(|| loop {
                    let next = todo.lock().unwrap().next();
                    let Some((s, set)) = next else { break };
                    merge(s, set, shared);
                });
            }
        });
    }
    work.iter_mut().flat_map(|w| &mut w.found).for_each(Vectors::clear);
}
