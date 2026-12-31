"""Additional bounded C++ search driver for n in {11, 12} Petersen and M_{28}, M_{32}."""
import sys

sys.dont_write_bytecode = True

import csv
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from release_guard import python_subprocess_flags, require, require_int, require_str


def attempt(t: object) -> list[object]:
    """Run ./search on a single (family, n, k) job and verify via verify.py."""
    if type(t) is not tuple or len(t) != 3:
        raise ValueError("job tuple must be (family, n, k)")
    f, n, k = t
    fam = require_str(f, "family", non_empty=True, max_len=1)
    n_int = require_int(n, "n", lo=2, hi=100_000)
    k_int = require_int(k, "k", lo=0, hi=100_000)
    require(fam in ("P", "M"), "family must be P or M")

    args = [fam, str(n_int), str(k_int)]
    p = f"{fam}{n_int}_{k_int}.csv"
    a = sp.run(["./search", *args, "120000000", "117"], capture_output=True, text=True)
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
    return [*args, 120000000, 117, a.stderr.strip(), out]


def run_selftest() -> None:
    """Self-test strict direct-API validation for attempt()."""
    for bad in (("P", True, 2), ("M", 14, False), ("Z", 11, 2), ("P", 11)):
        try:
            attempt(bad)
        except ValueError:
            pass
        else:
            raise ValueError(f"attempt() accepted invalid tuple: {bad!r}")


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        run_selftest()
        print("extra.py selftest PASS")
        return 0
    if argv:
        raise ValueError("usage: extra.py [--selftest]")
    require(Path("./search").is_file(), "compiled ./search binary not found in working directory")
    jobs = (
        [("P", 11, k) for k in (2, 3, 4, 5)]
        + [("P", 12, k) for k in (2, 4, 5)]
        + [("M", 14, 0), ("M", 16, 0)]
    )
    with ThreadPoolExecutor(4) as pool, open("extra.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["family", "n", "k", "budget", "seed", "search", "verification"])
        w.writerows(pool.map(attempt, jobs))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        raise SystemExit("ERROR: " + str(exc)) from None
