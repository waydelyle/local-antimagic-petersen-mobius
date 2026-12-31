"""Extended bounded C++ search driver for P(9, 2), P(9, 4), P(10, 2), and P(10, 4)."""
import sys

sys.dont_write_bytecode = True

import csv
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from release_guard import python_subprocess_flags, require, require_int


def deeper(t: object) -> list[object]:
    """Run ./search with extended budget on a single P(n, k) pair and verify via verify.py."""
    if type(t) is not tuple or len(t) != 2:
        raise ValueError("job tuple must be (n, k)")
    n, k = t
    n_int = require_int(n, "n", lo=3, hi=100_000)
    k_int = require_int(k, "k", lo=1, hi=100_000)
    require(0 < 2 * k_int < n_int, "invalid P(n, k) parameters")

    args = ["P", str(n_int), str(k_int)]
    p = f"P{n_int}_{k_int}.csv"
    a = sp.run(["./search", *args, "250000000", "971"], capture_output=True, text=True)
    if a.returncode == 0:
        Path(p).write_text(a.stdout, encoding="utf-8")
        out = sp.check_output(
            [sys.executable, *python_subprocess_flags(), "verify.py", *args, "3", p],
            text=True,
        ).strip()
    elif a.returncode == 1:
        out = "UNKNOWN"
    else:
        raise ValueError(a.stderr.strip() or "search process failed")
    print(t, a.stderr.strip(), out, flush=True)
    return [*args, 250000000, 971, a.stderr.strip(), out]


def run_selftest() -> None:
    """Self-test strict direct-API validation for deeper()."""
    for bad in ((True, 2), (9, False), (4, 2), (9,)):
        try:
            deeper(bad)
        except ValueError:
            pass
        else:
            raise ValueError(f"deeper() accepted invalid tuple: {bad!r}")


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        run_selftest()
        print("extended.py selftest PASS")
        return 0
    if argv:
        raise ValueError("usage: extended.py [--selftest]")
    require(Path("./search").is_file(), "compiled ./search binary not found in working directory")
    with ThreadPoolExecutor(4) as pool, open("extended.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["family", "n", "k", "budget", "seed", "search", "verification"])
        w.writerows(pool.map(deeper, [(9, 2), (9, 4), (10, 2), (10, 4)]))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        raise SystemExit("ERROR: " + str(exc)) from None
