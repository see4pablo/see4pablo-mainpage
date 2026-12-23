"""Test and benchmark runner for the Learning page.

Runs in the browser (Pyodide, inside a Web Worker) and in plain CPython:

    python learning/py/harness.py --self-test          # every reference passes its own tests
    python learning/py/harness.py --self-test --bench  # ...and benchmarks each reference

Each algorithm lives in ``algos/<id>.py`` and defines:

    NAME          symbol the user must define (function or class)
    ARG_NAMES     names used to describe a test case's arguments
    EXPECTED      expected complexity: "log n", "n", "n log n" or "n^2"
    BENCH_SIZES   input sizes for the complexity measurement
    FIXED_CASES   list of argument tuples (edge cases)
    random_case(rng)        -> argument tuple (small, for correctness)
    bench_case(rng, n)      -> argument tuple of size n
    optional run(impl, args)              -> result to compare (default: impl(*args))
    optional check(args, expected, got)   -> (ok, message)   (default: equality)
    optional bench(impl, args)            -> runs the timed workload (default: impl(*args))

and the reference solution between ``# --- solution ---`` and ``# --- end solution ---``.
"""

import contextlib
import importlib
import io
import json
import linecache
import math
import os
import random
import re
import sys
import time
import traceback

SOL_FILE = "<solution>"
MAX_STDOUT = 8000
REPR_MAX = 140
MAX_RANDOM_FAILURES = 5

EXPONENTS = {"log n": 0.15, "n": 1.0, "n log n": 1.12, "n^2": 2.0}
BIG_O = {"log n": "O(log n)", "n": "O(n)", "n log n": "O(n log n)", "n^2": "O(n²)"}


class _CappedIO(io.StringIO):
    def write(self, s):
        room = MAX_STDOUT - self.tell()
        if room > 0:
            super().write(s[:room])
        return len(s)


def _copy(x):
    """Fast deep copy for the plain data used as test input."""
    if isinstance(x, list):
        return [_copy(e) for e in x]
    if isinstance(x, tuple):
        return tuple(_copy(e) for e in x)
    if isinstance(x, dict):
        return {k: _copy(v) for k, v in x.items()}
    return x


def _short(x):
    try:
        r = repr(x)
    except Exception as e:  # user objects with a broken __repr__
        r = f"<unprintable {type(x).__name__}: {e}>"
    return r if len(r) <= REPR_MAX else r[: REPR_MAX - 1] + "…"


def _describe(mod, args):
    names = getattr(mod, "ARG_NAMES", None)
    if names and len(names) == len(args):
        return ", ".join(f"{n}={_short(v)}" for n, v in zip(names, args))
    return _short(args)


def _fmt_exc(e):
    if isinstance(e, SyntaxError) and e.filename == SOL_FILE:
        line = (e.text or "").rstrip()
        return f"SyntaxError: {e.msg} (line {e.lineno})" + (f"\n    {line}" if line else "")
    frames = [f for f in traceback.extract_tb(e.__traceback__) if f.filename == SOL_FILE]
    lines = [f"line {f.lineno}, in {f.name}: {(f.line or '').strip()}" for f in frames[-3:]]
    lines.append(f"{type(e).__name__}: {e}")
    return "\n".join(lines)


def load(algo_id):
    return importlib.import_module(f"algos.{algo_id}")


def compile_user(src, name):
    linecache.cache[SOL_FILE] = (len(src), None, src.splitlines(True), SOL_FILE)
    ns = {"__name__": "solution"}
    exec(compile(src, SOL_FILE, "exec"), ns)
    if name not in ns:
        raise NameError(f"your code must define `{name}`")
    return ns[name]


def _run(mod, impl, args):
    args = _copy(args)
    if hasattr(mod, "run"):
        return mod.run(impl, args)
    return impl(*args)


def _check(mod, args, expected, got):
    if hasattr(mod, "check"):
        return mod.check(args, expected, got)
    return got == expected, ""


def run_tests(algo_id, src, seed=None, n_random=25):
    mod = load(algo_id)
    seed = random.randrange(10**6) if seed is None else int(seed)
    out = {"seed": seed, "cases": [], "passed": 0, "total": 0, "error": None,
           "stdout": "", "random_hidden": 0}
    cap = _CappedIO()
    with contextlib.redirect_stdout(cap):
        try:
            impl = compile_user(src, mod.NAME)
        except Exception as e:
            out["error"] = _fmt_exc(e)
            out["stdout"] = cap.getvalue()
            return out
        ref = getattr(mod, mod.NAME)
        rng = random.Random(seed)
        cases = [("fixed", c) for c in mod.FIXED_CASES]
        cases += [("random", mod.random_case(rng)) for _ in range(n_random)]
        random_failures = 0
        for kind, args in cases:
            expected = _run(mod, ref, args)
            entry = {"kind": kind, "input": _describe(mod, args),
                     "expected": _short(expected), "got": "", "ok": False, "msg": ""}
            try:
                got = _run(mod, impl, args)
                entry["got"] = _short(got)
                ok, msg = _check(mod, args, expected, got)
                entry["ok"], entry["msg"] = bool(ok), msg
            except Exception as e:
                entry["msg"] = _fmt_exc(e)
            out["total"] += 1
            out["passed"] += entry["ok"]
            if kind == "random" and entry["ok"]:
                out["random_hidden"] += 1  # passing random cases are only counted
                continue
            if kind == "random":
                random_failures += 1
                if random_failures > MAX_RANDOM_FAILURES:
                    continue
            out["cases"].append(entry)
    out["stdout"] = cap.getvalue()
    return out


def _slope(points):
    xs = [math.log(n) for n, _ in points]
    ys = [math.log(max(t, 1e-9)) for _, t in points]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den else 0.0


def _looks_like(k):
    if k < 0.5:
        return "O(log n) or better"
    if k < 1.45:
        return "O(n) / O(n log n)"
    if k < 2.5:
        return "O(n²)"
    return "O(n³) or worse"


MIN_BLOCK = 0.02  # browser clocks are coarse: time blocks of at least 20 ms


def _time_block(mod, impl, args, k):
    """Seconds per call, averaged over k calls (inputs copied outside the timer)."""
    copy = getattr(mod, "BENCH_COPY", True)
    inputs = [_copy(args) if copy else args for _ in range(k)]
    call = getattr(mod, "bench", None) or (lambda f, a: f(*a))
    t0 = time.perf_counter()
    for a in inputs:
        call(impl, a)
    return (time.perf_counter() - t0) / k


def _time_once(mod, impl, args):
    first = _time_block(mod, impl, args, 1)
    k = 1 if first >= MIN_BLOCK else min(1000, math.ceil(MIN_BLOCK / max(first, 1e-5)))
    best, total = (first if k == 1 else math.inf), first
    for _ in range(5):
        if total >= 0.3:
            break
        dt = _time_block(mod, impl, args, k)
        best, total = min(best, dt), total + dt * k
    return best


def measure(algo_id, src, seed=None, progress=None, budget=4.0):
    mod = load(algo_id)
    tests = run_tests(algo_id, src, seed=seed, n_random=10)
    out = {"expected": BIG_O[mod.EXPECTED], "points": [], "slope": None,
           "verdict": None, "kind": None, "note": None, "stdout": tests["stdout"]}
    if tests["error"] or tests["passed"] != tests["total"]:
        out["kind"] = "err"
        out["verdict"] = (tests["error"] or
                          f"Tests fail ({tests['passed']}/{tests['total']}). Fix them before measuring.")
        return out
    rng = random.Random(tests["seed"])
    points = []
    sink = _CappedIO()  # prints during timing are discarded
    with contextlib.redirect_stdout(sink):
        impl = compile_user(src, mod.NAME)
        for n in mod.BENCH_SIZES:
            if points:
                n0, t0 = points[-1]
                k = _slope(points[-2:]) if len(points) >= 2 else 2.0
                if t0 * (n / n0) ** max(k, 1.0) > budget:
                    out["note"] = f"Stopped before n={n}: predicted to take over {budget:g}s."
                    break
            args = mod.bench_case(rng, n)
            try:
                t = _time_once(mod, impl, args)
            except RecursionError:
                out["note"] = (f"RecursionError at n={n}: recursion goes as deep as the input. "
                               "Make it iterative or keep the depth logarithmic.")
                break
            except Exception as e:
                out["note"] = f"Error at n={n}: {_fmt_exc(e)}"
                break
            points.append((n, t))
            if progress is not None:
                progress(json.dumps({"n": n, "t": t}))
            if t > budget:
                break
    out["points"] = [{"n": n, "t": t} for n, t in points]
    if len(points) < 2:
        out["kind"] = "err" if out["note"] else "warn"
        out["verdict"] = out["note"] or "Not enough data points to estimate the growth rate."
        out["note"] = None
        return out
    k = _slope(points)
    e = EXPONENTS[mod.EXPECTED]
    out["slope"] = round(k, 2)
    if k > e + 0.45:
        out["kind"] = "err"
        out["verdict"] = (f"≈ n^{k:.2f}, looks like {_looks_like(k)} — slower than the "
                          f"expected {BIG_O[mod.EXPECTED]}.")
    elif mod.EXPECTED == "n^2" and k < 1.5:
        out["kind"] = "warn"
        out["verdict"] = (f"≈ n^{k:.2f}, faster than O(n²). Correct output, but this does not "
                          "look like the algorithm asked for (built-in sorted()?).")
    else:
        out["kind"] = "ok"
        out["verdict"] = f"≈ n^{k:.2f} — consistent with {BIG_O[mod.EXPECTED]}."
    return out


def run_tests_json(algo_id, src, seed=None):
    return json.dumps(run_tests(algo_id, src, seed))


def measure_json(algo_id, src, seed=None, progress=None):
    return json.dumps(measure(algo_id, src, seed, progress))


SOLUTION_RE = re.compile(r"# --- solution ---\n(.*?)# --- end solution ---", re.S)


def solution_source(path):
    with open(path, encoding="utf-8") as f:
        return SOLUTION_RE.search(f.read()).group(1)


def _self_test(bench):
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    algo_dir = os.path.join(here, "algos")
    ok = True
    for fname in sorted(os.listdir(algo_dir)):
        if not fname.endswith(".py") or fname.startswith("_"):
            continue
        algo_id = fname[:-3]
        src = solution_source(os.path.join(algo_dir, fname))
        r = run_tests(algo_id, src, seed=1)
        good = r["error"] is None and r["passed"] == r["total"]
        ok &= good
        print(f"{'PASS' if good else 'FAIL'} {algo_id}: {r['passed']}/{r['total']} {r['error'] or ''}")
        if not good:
            for c in r["cases"]:
                if not c["ok"]:
                    print("   ", c)
        if bench:
            m = measure(algo_id, src, seed=1)
            pts = ", ".join(f"{p['n']}:{p['t'] * 1000:.1f}ms" for p in m["points"])
            print(f"     [{m['kind']}] {m['verdict']} {m['note'] or ''}\n     {pts}")
    return ok


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(0 if _self_test("--bench" in sys.argv) else 1)
    print(__doc__)
