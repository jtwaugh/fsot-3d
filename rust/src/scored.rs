//! A grammar under one score: composed arcs and pruning bounds (SPEC 5 and 8).

use crate::cost::{Cost, Lex};
use crate::grammar::{Grammar, Score};

pub struct Scored<const D: usize> {
    pub states: usize,
    pub inputs: usize,
    /// Cheapest epenthesis from the start state.
    pub start: Vec<Lex<D>>,
    /// arcs[input - 1][state] = [(next, cost)], epenthesis after the symbol included.
    pub arcs: Vec<Vec<Vec<(usize, Lex<D>)>>>,
    /// bound[p * states + q] of SPEC 5; INF where it is infinite or pruning is off.
    pub bound: Vec<Lex<D>>,
    pub prunes: bool,
    /// The largest number on a composed arc or in `start`, and in a finite bound.
    pub max_arc: i64,
    pub max_bound: i64,
}

fn largest<'a, const D: usize>(costs: impl Iterator<Item = &'a Lex<D>>) -> i64 {
    costs.filter(|c| **c != Lex::INF).flat_map(|c| c.0).map(i64::abs).max().unwrap_or(0)
}

impl<const D: usize> Scored<D> {
    pub fn new(g: &Grammar, score: &Score) -> Result<Self, &'static str> {
        let n = g.states;
        let zero = Lex([0; D]);
        // free[p][q]: cheapest epenthesis from p to q (Floyd-Warshall; costs are not negative).
        let mut free = vec![vec![Lex::INF; n]; n];
        for (q, row) in free.iter_mut().enumerate() {
            row[q] = zero;
        }
        let mut plain = vec![vec![vec![]; n]; g.inputs];
        let mut epenthesis = false;
        for a in &g.arcs {
            let c = Lex::<D>::encode(&score.of(&a.cost)?);
            if a.input == 0 {
                free[a.from][a.to] = free[a.from][a.to].min(c);
                epenthesis = true;
            } else {
                plain[a.input - 1][a.from].push((a.to, c));
            }
        }
        if epenthesis {
            for k in 0..n {
                let via = free[k].clone();
                for row in free.iter_mut().filter(|row| row[k] != Lex::INF) {
                    let head = row[k];
                    for (to, &tail) in row.iter_mut().zip(&via) {
                        if tail != Lex::INF {
                            *to = (*to).min(head.add(tail));
                        }
                    }
                }
            }
        }
        let mut best = vec![Lex::INF; n];
        for row in plain.iter_mut().flatten() {
            for &(mid, c) in row.iter() {
                if epenthesis {
                    for (to, &e) in free[mid].iter().enumerate().filter(|(_, e)| **e != Lex::INF) {
                        best[to] = best[to].min(c.add(e));
                    }
                } else {
                    best[mid] = best[mid].min(c);
                }
            }
            row.clear();
            for (to, c) in best.iter_mut().enumerate().filter(|(_, c)| **c != Lex::INF) {
                row.push((to, std::mem::replace(c, Lex::INF)));
            }
        }
        let start = free.swap_remove(0);
        let bound = if g.forbidden { vec![Lex::INF; n * n] } else { bounds(g, score)? };
        Ok(Scored {
            states: n,
            inputs: g.inputs,
            max_arc: largest(start.iter().chain(plain.iter().flatten().flatten().map(|(_, c)| c))),
            max_bound: largest(bound.iter()),
            prunes: bound.iter().any(|b| *b != Lex::INF),
            start,
            arcs: plain,
            bound,
        })
    }
}

/// bound[p * n + q]: the most that any output can cost from q beyond its cost from p.
fn bounds<const D: usize>(g: &Grammar, score: &Score) -> Result<Vec<Lex<D>>, &'static str> {
    let n = g.states;
    let mut rows = Vec::with_capacity(n);
    for row in &g.step {
        let mut out = Vec::with_capacity(row.len());
        for cell in row {
            let (to, mark) = cell.as_ref().ok_or("an output is forbidden but the grammar does not say so")?;
            out.push((*to, Lex::<D>::encode(&score.of(mark)?)));
        }
        rows.push(out);
    }
    let mut edges = Vec::with_capacity(n * n * rows[0].len());
    for p in 0..n {
        for q in 0..n {
            for ((p2, w), (q2, w2)) in rows[p].iter().zip(&rows[q]) {
                edges.push((p * n + q, p2 * n + q2, w2.sub(*w)));
            }
        }
    }
    let mut best = vec![Lex([0; D]); n * n];
    let mut settled = false;
    for _ in 0..n * n {
        settled = true;
        for &(a, b, w) in &edges {
            let v = w.add(best[b]);
            if v > best[a] {
                best[a] = v;
                settled = false;
            }
        }
        if settled {
            break;
        }
    }
    if !settled {
        // Still growing: drop every pair that can reach a growing pair.
        let mut bad = vec![false; n * n];
        for &(a, b, w) in &edges {
            bad[a] |= w.add(best[b]) > best[a];
        }
        let mut more = true;
        while more {
            more = false;
            for &(a, b, _) in &edges {
                if bad[b] && !bad[a] {
                    bad[a] = true;
                    more = true;
                }
            }
        }
        for (b, _) in best.iter_mut().zip(bad).filter(|(_, bad)| *bad) {
            *b = Lex::INF;
        }
    }
    Ok(best)
}
