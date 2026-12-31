"""Primary verifier runner and C++ search driver."""
import sys

sys.dont_write_bytecode = True

import csv
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from release_guard import (
    python_subprocess_flags,
    require,
    require_int,
    require_str,
    run_guard_selftest,
)

REPO_ROOT = SCRIPT_DIR.parent


def run(t: object) -> list[object]:
    """Run ./search for a single (family, n, k) job and verify via verify.py."""
    if type(t) is not tuple or len(t) != 3:
        raise ValueError("job tuple must be (family, n, k)")
    kind, n, k = t
    kind_s = require_str(kind, "family", non_empty=True, max_len=1)
    n_int = require_int(n, "n", lo=2, hi=100_000)
    k_int = require_int(k, "k", lo=0, hi=100_000)
    require(kind_s in ("P", "M"), "family must be P or M")

    p = f"{kind_s}{n_int}_{k_int}.csv"
    args = [kind_s, str(n_int), str(k_int)]
    a = sp.run(["./search", *args, "5000000", "87"], capture_output=True, text=True)
    if a.returncode == 0:
        Path(p).write_text(a.stdout, encoding="utf-8")
        out = sp.check_output(
            [sys.executable, *python_subprocess_flags(), "verify.py", *args, "3", p],
            text=True,
        ).strip()
    elif a.returncode == 1:
        if Path(p).exists() and Path(p).stat().st_size == 0:
            Path(p).unlink()
        out = "UNKNOWN"
    else:
        raise ValueError(a.stderr.strip() or "search process failed")
    print(t, a.stderr.strip(), out, flush=True)
    return [kind_s, n_int, k_int, 5000000, 87, a.stderr.strip(), out]


def run_search_suite() -> None:
    """Execute the primary bounded search suite when ./search is present in cwd."""
    require(Path("./search").is_file(), "compiled ./search binary not found in working directory")
    jobs = [("M", n, 0) for n in range(4, 21, 2)] + [
        ("P", n, k) for n in range(3, 17) if n != 4 for k in range(1, (n - 1) // 2 + 1)
    ]
    with ThreadPoolExecutor(4) as pool, open("runs.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["family", "n", "k", "budget", "seed", "search", "verification"])
        w.writerows(pool.map(run, jobs))


def run_selftest() -> None:
    """Run comprehensive self-tests across all verifier modules and release integrity."""
    import audit
    import lift
    import lower_audit
    import mutations
    import petersen_sat
    import verify

    run_guard_selftest()
    for bad_job in (("P", True, 1), ("X", 5, 1), ("P", 5)):
        try:
            run(bad_job)
        except ValueError:
            pass
        else:
            raise ValueError(f"run() accepted invalid job: {bad_job!r}")
    verify.run_selftest()
    lower_audit.run_selftest()
    lift.run_selftest()
    petersen_sat.run_selftest()
    mutations.run_selftest()
    audit.audit_repo(REPO_ROOT, quiet=True)


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        run_selftest()
        print("run.py selftest PASS")
        return 0
    if argv == ["--verify"]:
        import audit

        audit.audit_repo(REPO_ROOT, quiet=False)
        return 0
    if len(argv) == 2 and argv[0] == "--repo-root":
        import audit

        audit.audit_repo(argv[1], quiet=False)
        return 0
    if argv == ["--search"]:
        run_search_suite()
        return 0
    if argv:
        raise ValueError("usage: run.py [--selftest | --verify | --repo-root DIR | --search]")

    if Path("./search").is_file():
        run_search_suite()
        return 0

    import audit

    audit.audit_repo(REPO_ROOT, quiet=False)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        raise SystemExit("ERROR: " + str(exc)) from None
