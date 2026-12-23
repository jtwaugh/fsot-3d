"""The Rust engine (SPEC 8), with the arguments and results of the Python one.

Build it with: cargo build --release --manifest-path rust/Cargo.toml
Importing this module raises ImportError if the library is missing or older than its source.
"""

import ctypes
import os
import sys
import weakref
from array import array
from itertools import islice
from pathlib import Path

from .rational import Closure

_RUST = Path(__file__).resolve().parents[2] / "rust"
_FILE = {"darwin": "libfsot.dylib", "win32": "fsot.dll"}.get(sys.platform, "libfsot.so")


def _load():
    path = _RUST / "target" / "release" / _FILE
    sources = [_RUST / "Cargo.toml", *(p for p in (_RUST / "src").glob("*.rs"))]
    if not path.exists() or path.stat().st_mtime < max(p.stat().st_mtime for p in sources):
        raise ImportError(f"{path} is missing or out of date: cargo build --release --manifest-path rust/Cargo.toml")
    lib, ptr, size = ctypes.CDLL(str(path)), ctypes.c_void_p, ctypes.c_size_t
    for name, args, result in (
        ("fsot_grammar", (ptr, size), ptr),
        ("fsot_grammar_free", (ptr,), None),
        ("fsot_ask", (ptr, ptr, size), ptr),
        ("fsot_reply_len", (ptr,), size),
        ("fsot_reply_data", (ptr,), ptr),
        ("fsot_reply_free", (ptr,), None),
    ):
        f = getattr(lib, name)
        f.argtypes, f.restype = args, result
    return lib


_lib = _load()
_handles = {}  # id(grammar) -> pointer, freed with the grammar


def _handle(g):
    if id(g) in _handles:
        return _handles[id(g)]
    inputs = {a: i for i, a in enumerate(("", *g.inputs))}
    outputs = {o: i for i, o in enumerate(("", *g.outputs))}
    arcs = [
        (q, inputs[i], to, outputs[o], *cost)
        for q, row in enumerate(g.arcs)
        for i, found in row.items()
        for to, o, cost in found
    ]
    data = array("q", (len(g.names), len(g.step), len(g.inputs), len(g.outputs), bool(g.forbidden), len(arcs)))
    blank = (-1, *(0 for _ in g.names))
    for row in g.step:
        for o in g.outputs:
            data.extend(blank if row[o] is None else (row[o][0], *row[o][1]))
    for arc in arcs:
        data.extend(arc)
    pointer = _lib.fsot_grammar(data.buffer_info()[0], len(data))
    if not pointer:
        raise ValueError("the Rust engine could not read the grammar")
    _handles[id(g)] = pointer
    weakref.finalize(g, lambda key: _lib.fsot_grammar_free(_handles.pop(key)), id(g))
    return pointer


def _ask(g, *request):
    data = array("q", request)
    reply = _lib.fsot_ask(_handle(g), data.buffer_info()[0], len(data))
    try:
        status, *numbers = (ctypes.c_int64 * _lib.fsot_reply_len(reply)).from_address(_lib.fsot_reply_data(reply))
    finally:
        _lib.fsot_reply_free(reply)
    if status:
        raise ValueError(bytes(numbers).decode())
    return numbers


def _score(g, score):
    """The score as numbers: its length, then its value on one violation of each constraint."""
    k = len(g.names)
    units = [score(tuple(int(i == j) for j in range(k))) for i in range(k)]
    if any(x < 0 for unit in units for x in unit):
        raise ValueError("the Rust engine needs a score without negative numbers")
    mixed = tuple(range(2, k + 2))
    if score(mixed) != tuple(sum(m * x for m, x in zip(mixed, column)) for column in zip(*units)):
        raise ValueError("the Rust engine needs a score that is linear in the violations")
    return (len(units[0]), *(x for unit in units for x in unit))


def _word(g, word):
    """Input symbols as numbers; one that GEN cannot read gets a number without arcs."""
    ids = {a: i + 1 for i, a in enumerate(g.inputs)}
    return [ids.get(a, len(ids) + 1) for a in word]


def _outputs(g, numbers):
    """Reads one set of outputs from an iterator of numbers."""
    return {"".join(g.outputs[x - 1] for x in islice(numbers, next(numbers))) for _ in range(next(numbers))}


def closure(g, score, cap=2000, threads=None):
    closed, vectors, *by_length = _ask(g, 0, cap, threads or os.cpu_count() or 1, *_score(g, score))
    return Closure(bool(closed), vectors, by_length)


def optimum(g, word, score):
    numbers = _score(g, score)
    reply = _ask(g, 1, *numbers, *_word(g, word))
    if not reply:
        return None, set()
    return tuple(reply[: numbers[0]]), _outputs(g, iter(reply[numbers[0] :]))


def contenders(g, word):
    reply, table, k = iter(_ask(g, 2, *_word(g, word))), {}, len(g.names)
    while profile := tuple(islice(reply, k)):
        table[profile] = _outputs(g, reply)
    return table
