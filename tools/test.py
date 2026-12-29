"""Run every test in tests/, several at a time. A class with a setUpClass runs in one process, so its setup runs once.

python3 tools/test.py                 all of them, leaving two cores free
python3 tools/test.py --part 2/3      every third job, starting at the second; parts 1 to 3 cover them all
python3 tools/test.py Bemba           only the tests with this in their name; several words mean any of them
python3 tools/test.py --list          print the names and run nothing

Tests are found, not listed here, so a new one cannot be left out. How long each job took is kept in
build/test-times.json, only to start the slowest first next time."""
import argparse
import io
import json
import os
import sys
import time
import unittest
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = str(ROOT / "tests")
TIMES = ROOT / "build" / "test-times.json"


def cases(suite):
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            yield from cases(t)
        else:
            yield t


def discover():
    """{job: names of its tests}. A job is one test, or a whole class if the class has its own setup."""
    loader = unittest.TestLoader()
    jobs = {}
    for t in cases(loader.discover(TESTS)):
        shared = type(t).setUpClass.__func__ is not unittest.TestCase.setUpClass.__func__
        jobs.setdefault(t.id().rpartition(".")[0] if shared else t.id(), []).append(t.id())
    if loader.errors:
        sys.exit("\n".join(loader.errors))
    return jobs


def recorded():
    try:
        return json.loads(TIMES.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def record(times):
    TIMES.parent.mkdir(exist_ok=True)
    new = TIMES.with_suffix(f".{os.getpid()}")
    new.write_text(json.dumps(recorded() | times, indent=1, sort_keys=True), encoding="utf-8")
    new.replace(TIMES)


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
    p.add_argument("words", nargs="*", metavar="WORD")
    a = p.parse_args()
    k, n = map(int, a.part.split("/"))
    if not 1 <= k <= n:
        p.error("--part K/N needs 1 <= K <= N")
    jobs = discover()
    total = sum(map(len, jobs.values()))
    if a.words:
        jobs = {j: [t for t in ts if any(w in t for w in a.words)] for j, ts in jobs.items()}
    # The parts must not depend on the recorded times, which differ between machines.
    chosen = [j for j in sorted(jobs, key=lambda j: (-len(jobs[j]), j)) if jobs[j]][k - 1::n]
    if a.list:
        print("\n".join(name for j in chosen for name in jobs[j]))
        return
    if not chosen:
        sys.exit("no tests found")
    times = recorded()
    chosen.sort(key=lambda j: -times.get(j, float("inf")))  # a new job may be slow, so it goes first
    start, failed, skipped, took = time.perf_counter(), 0, 0, {}
    with ProcessPoolExecutor(a.jobs) as pool:
        futures = {pool.submit(run, jobs[j]): j for j in chosen}
        for f in as_completed(futures):
            status, skips, seconds, text = f.result()
            j = futures[f]
            took[j] = round(seconds, 2)
            failed += status == "FAIL"
            skipped += skips
            print(f"{status:4} {seconds:6.1f}s  {j}" + (f"  {len(jobs[j])} tests" if len(jobs[j]) > 1 else "")
                  + (f", {skips} skipped" if skips else ""), flush=True)
            if status == "FAIL":
                print(text, flush=True)
    if not a.words:
        record(took)
    print(f"part {k}/{n}: {sum(len(jobs[j]) for j in chosen)} of {total} tests in {time.perf_counter() - start:.0f}s, "
          f"{failed} jobs failed, {skipped} tests skipped")
    sys.exit(failed > 0)


if __name__ == "__main__":
    main()
