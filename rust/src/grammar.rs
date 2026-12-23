//! Compiled grammars (SPEC 1-2), handed over by Python, and linear scores.

/// Symbol 0 is the empty string; segment i is symbol i + 1. State 0 is the start.
#[derive(Clone, Debug)]
pub struct Arc {
    pub from: usize,
    pub input: usize,
    pub to: usize,
    pub output: usize,
    pub cost: Vec<i64>,
}

pub struct Grammar {
    pub constraints: usize,
    pub states: usize,
    pub inputs: usize,
    /// step[state][output symbol - 1] = (next, markedness profile), or None if forbidden.
    pub step: Vec<Vec<Option<(usize, Vec<i64>)>>>,
    pub arcs: Vec<Arc>,
    pub forbidden: bool,
}

/// A linear score: weights[constraint] is what one violation adds to each number of the score.
pub struct Score {
    pub weights: Vec<Vec<i64>>,
    pub dim: usize,
}

impl Score {
    pub fn of(&self, profile: &[i64]) -> Result<Vec<i64>, &'static str> {
        let mut out = vec![0i64; self.dim];
        for (row, &x) in self.weights.iter().zip(profile) {
            for (o, &w) in out.iter_mut().zip(row) {
                let v = w.checked_mul(x).and_then(|v| o.checked_add(v)).filter(|v| v.abs() < 1 << 40);
                *o = v.ok_or("a score on one arc is 2^40 or more")?;
            }
        }
        Ok(out)
    }
}
