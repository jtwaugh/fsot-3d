//! Results for one input word: `optimum` (SPEC 4) and `contenders` (SPEC 3).

use std::collections::{BTreeMap, BTreeSet, HashSet};

use crate::cost::{Cost, Lex};
use crate::grammar::{Arc, Grammar, Score};
use crate::with_dim;

type Output = Vec<usize>;

/// (score, all optimal outputs), or None if GEN is empty. Input symbols start at 1.
pub fn optimum(g: &Grammar, word: &[usize], score: &Score) -> Result<Option<(Vec<i64>, Vec<Output>)>, &'static str> {
    with_dim!(score.dim, D => best::<D>(g, word, score))
}

fn best<const D: usize>(
    g: &Grammar,
    word: &[usize],
    score: &Score,
) -> Result<Option<(Vec<i64>, Vec<Output>)>, &'static str> {
    let mut arcs: Vec<(&Arc, Lex<D>)> = vec![];
    for a in &g.arcs {
        arcs.push((a, Lex::encode(&score.of(&a.cost)?)));
    }
    let close = |cost: &mut Vec<Lex<D>>| loop {
        let mut changed = false;
        for (a, w) in arcs.iter().filter(|(a, _)| a.input == 0) {
            if cost[a.from] != Lex::INF && cost[a.from].add(*w) < cost[a.to] {
                cost[a.to] = cost[a.from].add(*w);
                changed = true;
            }
        }
        if !changed {
            break;
        }
    };
    let mut costs = vec![vec![Lex::INF; g.states]];
    costs[0][0] = Lex([0; D]);
    close(&mut costs[0]);
    for (k, &x) in word.iter().enumerate() {
        let mut next = vec![Lex::INF; g.states];
        for (a, w) in arcs.iter().filter(|(a, _)| a.input == x) {
            if costs[k][a.from] != Lex::INF {
                next[a.to] = next[a.to].min(costs[k][a.from].add(*w));
            }
        }
        close(&mut next);
        costs.push(next);
    }
    let low = *costs[word.len()].iter().min().expect("a grammar has a start state");
    if low == Lex::INF {
        return Ok(None);
    }
    let mut into = vec![vec![]; g.states];
    for (a, w) in &arcs {
        into[a.to].push((*a, *w));
    }
    // Walk back along tight arcs only; every such path is optimal. Outputs grow backwards.
    let ends = (0..g.states).filter(|&q| costs[word.len()][q] == low);
    let mut stack: Vec<(usize, usize, Output)> = ends.map(|q| (word.len(), q, vec![])).collect();
    let mut seen: HashSet<_> = stack.iter().cloned().collect();
    let mut outputs = BTreeSet::new();
    while let Some((k, q, tail)) = stack.pop() {
        if k == 0 && q == 0 {
            outputs.insert(tail.iter().rev().copied().collect());
        }
        for (a, w) in &into[q] {
            if a.input != 0 && (k == 0 || word[k - 1] != a.input) {
                continue;
            }
            let j = k - (a.input != 0) as usize;
            if costs[j][a.from] == Lex::INF || costs[j][a.from].add(*w) != costs[k][q] {
                continue;
            }
            let mut out = tail.clone();
            out.extend((a.output != 0).then_some(a.output));
            let item = (j, a.from, out);
            if seen.insert(item.clone()) {
                stack.push(item);
            }
        }
    }
    Ok(Some((low.0.to_vec(), outputs.into_iter().collect())))
}

pub type Cell = BTreeMap<Vec<i64>, BTreeSet<Output>>;

/// Recursive constraint demotion on (winner-preferring, loser-preferring) bitmasks.
fn rankable(mut ercs: Vec<(u64, u64)>) -> bool {
    while !ercs.is_empty() {
        let losers = ercs.iter().fold(0, |all, (_, l)| all | l);
        let before = ercs.len();
        ercs.retain(|(w, _)| w & !losers == 0);
        if ercs.len() == before {
            return false;
        }
    }
    true
}

fn erc(a: &[i64], b: &[i64]) -> (u64, u64) {
    a.iter().zip(b).enumerate().fold((0, 0), |(w, l), (i, (x, y))| (w | ((x < y) as u64) << i, l | ((x > y) as u64) << i))
}

/// Keeps the profiles that are optimal under at least one ranking.
fn prune(cell: &mut Cell) {
    let all: Vec<&Vec<i64>> = cell.keys().collect();
    // q beats p everywhere iff p has no constraint in its favour.
    let pareto: Vec<_> = all.iter().filter(|p| !all.iter().any(|q| q != *p && erc(p, q).0 == 0)).collect();
    let keep: HashSet<Vec<i64>> = pareto
        .iter()
        .filter(|p| rankable(pareto.iter().filter(|q| *q != *p).map(|q| erc(p, q)).collect()))
        .map(|p| p.to_vec())
        .collect();
    cell.retain(|p, _| keep.contains(p));
}

/// Adds the candidates of `from`, extended along `arc`, to `to`. True if `to` changed.
fn extend(to: &mut Cell, from: &Cell, arc: &Arc) -> bool {
    let old = to.clone();
    for (p, outs) in from {
        let profile = p.iter().zip(&arc.cost).map(|(x, y)| x + y).collect();
        to.entry(profile).or_default().extend(outs.iter().map(|o| {
            let mut o = o.clone();
            o.extend((arc.output != 0).then_some(arc.output));
            o
        }));
    }
    prune(to);
    *to != old
}

/// {profile: outputs} for every candidate optimal under some ranking.
pub fn contenders(g: &Grammar, word: &[usize]) -> Result<Cell, &'static str> {
    if g.constraints > 64 {
        return Err("more than 64 constraints");
    }
    let mut arcs = vec![vec![]; g.states];
    for a in &g.arcs {
        arcs[a.from].push(a);
    }
    let close = |cells: &mut Vec<Cell>| {
        let mut todo: BTreeSet<usize> = (0..cells.len()).filter(|&q| !cells[q].is_empty()).collect();
        while let Some(q) = todo.pop_first() {
            for a in arcs[q].iter().filter(|a| a.input == 0) {
                let from = cells[q].clone();
                if extend(&mut cells[a.to], &from, a) {
                    todo.insert(a.to);
                }
            }
        }
    };
    let mut cells = vec![Cell::new(); g.states];
    cells[0].insert(vec![0; g.constraints], BTreeSet::from([vec![]]));
    close(&mut cells);
    for &x in word {
        let mut next = vec![Cell::new(); g.states];
        for (cell, arcs) in cells.iter().zip(&arcs) {
            for a in arcs.iter().filter(|a| a.input == x) {
                extend(&mut next[a.to], cell, a);
            }
        }
        cells = next;
        close(&mut cells);
    }
    let mut total = Cell::new();
    for (p, outs) in cells.into_iter().flatten() {
        total.entry(p).or_default().extend(outs);
    }
    prune(&mut total);
    Ok(total)
}
