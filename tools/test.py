"""Run every test in tests/, several classes at a time. Tests of one class share a process, and so their setup.

python3 tools/test.py                 all of them, leaving two cores free
python3 tools/test.py --part 2/3      every third class, starting at the second; parts 1 to 3 cover them all
python3 tools/test.py --list          print the names and run nothing

Tests are found, not listed here, so a new one cannot be left out."""
import argparse
import io
import os
import sys
import time
import unittest
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

TESTS = str(Path(__file__).resolve().parent.parent / "tests")


def names(suite):
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            yield from names(t)
        else:
            yield t.id()


def discover():
    loader = unittest.TestLoader()
    found = list(names(loader.discover(TESTS)))
    if loader.errors:
        sys.exit("\n".join(loader.errors))
    return found


def run(chosen):
    if TESTS not in sys.path:
        sys.path.insert(0, TESTS)
    out, start = io.StringIO(), time.perf_counter()
    result = unittest.TextTestRunner(out, verbosity=0).run(unittest.defaultTestLoader.loadTestsFromNames(chosen))
    status = "FAIL" if not result.wasSuccessful() or result.testsRun != len(chosen) else "ok"
    return status, len(result.skipped), time.perf_counter() - start, out.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--part", default="1/1", metavar="K/N")
    p.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 1) - 2))
    p.add_argument("--list", action="store_true")
    a = p.parse_args()
    k, n = map(int, a.part.split("/"))
    if not 1 <= k <= n:
        p.error("--part K/N needs 1 <= K <= N")
    found = discover()
    classes = {}
    for name in found:
        classes.setdefault(name.rpartition(".")[0], []).append(name)
    # Big classes first, so that none is left running alone at the end.
    chosen = sorted(classes.values(), key=len, reverse=True)[k - 1::n]
    if a.list:
        print("\n".join(name for c in chosen for name in c))
        return
    if not chosen:
        sys.exit("no tests found")
    start, failed, skipped = time.perf_counter(), 0, 0
    with ProcessPoolExecutor(a.jobs) as pool:
        futures = {pool.submit(run, c): c for c in chosen}
        for f in as_completed(futures):
            status, skips, seconds, text = f.result()
            c = futures[f]
            failed += status == "FAIL"
            skipped += skips
            print(f"{status:4} {seconds:6.1f}s  {c[0].rpartition('.')[0]}  {len(c)} tests"
                  + (f", {skips} skipped" if skips else ""), flush=True)
            if status == "FAIL":
                print(text, flush=True)
    print(f"part {k}/{n}: {sum(map(len, chosen))} of {len(found)} tests in {time.perf_counter() - start:.0f}s, "
          f"{failed} classes failed, {skipped} tests skipped")
    sys.exit(failed > 0)


if __name__ == "__main__":
    main()
