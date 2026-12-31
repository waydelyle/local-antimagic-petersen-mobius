"""Connected cyclic odd lifts of cubic local antimagic labelings (extending Baca et al. 2021, Theorem 11)."""
import sys

sys.dont_write_bytecode = True

import csv
import math
import re
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from release_guard import (
    parse_strict_csv_bytes,
    parse_strict_int_token,
    read_regular_file_bytes,
    require,
    require_int,
    require_str,
    resolve_safe_path,
)
from verify import check as verify_base_witness

REPO_ROOT = SCRIPT_DIR.parent
BASE_DIR = REPO_ROOT / "witnesses" if (REPO_ROOT / "witnesses").is_dir() else Path(".")
LIFT_DIR = BASE_DIR / "lifts" if (BASE_DIR / "lifts").is_dir() else Path(".")
DATA_DIR = REPO_ROOT / "data" if (REPO_ROOT / "data").is_dir() else Path(".")

_P_WITNESS_NAME_RE = re.compile(r"\AP([1-9][0-9]*)_([1-9][0-9]*)\.csv\Z")


def lift(
    f: object,
    n: object,
    k: object,
    t: object,
    K: object,
    base_dir: object = None,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
):
    """Yield lifted edges (u, v, label) for an odd connected cyclic cover."""
    fam = require_str(f, "f", non_empty=True, max_len=1)
    n_int = require_int(n, "n", lo=2, hi=100_000)
    k_int = require_int(k, "k", lo=0, hi=100_000)
    t_int = require_int(t, "t", lo=3, hi=100_000)
    K_int = require_int(K, "K", lo=0, hi=10_000_000)

    require(t_int >= 3 and t_int % 2 == 1, "odd t >= 3")
    h = (t_int - 1) // 2
    N = n_int * t_int
    is_m = fam == "M"
    if is_m:
        require(k_int == 0 and K_int == 0, "ladder parameters")
    else:
        require(
            fam == "P" and 0 < 2 * K_int < N and (K_int % n_int in (k_int, n_int - k_int)),
            "invalid P projection",
        )
    simple = is_m or K_int == 1
    if not simple:
        require(
            math.gcd(n_int, t_int) == 1 and (K_int % t_int in (1, t_int - 1)),
            "need CRT conditions",
        )

    src_dir = (
        resolve_safe_path(base_dir, expect_dir=True, must_exist=True)
        if base_dir is not None
        else resolve_safe_path(BASE_DIR, expect_dir=True, must_exist=True)
    )
    src_path = src_dir / f"{fam}{n_int}_{k_int}.csv"
    verify_base_witness(fam, n_int, k_int, 3, src_path, bytes_cache=bytes_cache, quiet=True)
    _, raw = read_regular_file_bytes(src_path, bytes_cache=bytes_cache)
    rows = parse_strict_csv_bytes(raw, allow_crlf=False)
    require(len(rows) > 0 and rows[0] == ["u", "v", "label"], "invalid base witness header")

    src: dict[tuple[int, int], int] = {}
    max_v = 2 * n_int - 1
    max_w = 3 * n_int
    for row in rows[1:]:
        require(len(row) == 3, "invalid base witness row width")
        u = parse_strict_int_token(row[0], "u", lo=0, hi=max_v, max_digits=9)
        v = parse_strict_int_token(row[1], "v", lo=0, hi=max_v, max_digits=9)
        w = parse_strict_int_token(row[2], "label", lo=1, hi=max_w, max_digits=9)
        require(u < v and (u, v) not in src, "invalid base witness edge")
        src[u, v] = w
    require(len(src) == 3 * n_int, "incomplete base witness")

    def project(v: int) -> int:
        return v % (2 * n_int) if is_m else (v // N) * n_int + v % n_int

    def phi(i: int) -> int:
        if not simple:
            return i
        q, r = divmod(i, n_int)
        d = 1 if n_int % 2 else 2
        return d * q + min(r, n_int + d - r)

    def delta(i: int) -> int:
        return h * phi(i) % t_int - h

    def edge(a: int, b: int, shift: int) -> tuple[int, int, int]:
        u, v = sorted((project(a), project(b)))
        require(abs(shift) <= h, "shift out of bounds")
        return (*sorted((a, b)), t_int * src[u, v] - h + shift)

    for i in range(N):
        yield edge(i, i + 1 if is_m else (i + 1) % N, delta(i))
        if is_m:
            yield edge(i + N, (i + N + 1) % (2 * N), delta(i + N))
        else:
            yield edge(i + N, (i + K_int) % N + N, delta(i if K_int % t_int == 1 else i - 1))
        yield edge(i, i + N, -delta(i - 1) - delta(i))


def save(
    f: object,
    n: object,
    k: object,
    t: object,
    K: object,
    out_dir: object = None,
    base_dir: object = None,
) -> str:
    """Write a lifted witness CSV to out_dir (default LIFT_DIR)."""
    fam = require_str(f, "f", non_empty=True, max_len=1)
    n_int = require_int(n, "n", lo=2, hi=100_000)
    k_int = require_int(k, "k", lo=0, hi=100_000)
    t_int = require_int(t, "t", lo=3, hi=100_000)
    K_int = require_int(K, "K", lo=0, hi=10_000_000)

    edges = list(lift(fam, n_int, k_int, t_int, K_int, base_dir=base_dir))
    name = f"lift_{fam}{n_int * t_int}_{K_int}_from_{n_int}_{k_int}.csv"
    target_dir = (
        resolve_safe_path(out_dir, expect_dir=True, must_exist=False, forbid_git_components=True)
        if out_dir is not None
        else resolve_safe_path(LIFT_DIR, expect_dir=True, must_exist=False, forbid_git_components=True)
    )
    target_dir.mkdir(parents=True, exist_ok=True)
    with open(target_dir / name, "w", encoding="utf-8", newline="") as s:
        w = csv.writer(s, lineterminator="\n")
        w.writerow(["u", "v", "label"])
        w.writerows(edges)
    return name


def suite(base_dir: object = None):
    """Yield the canonical odd-lift parameter suite from available base witnesses."""
    src_dir = (
        resolve_safe_path(base_dir, expect_dir=True, must_exist=True)
        if base_dir is not None
        else resolve_safe_path(BASE_DIR, expect_dir=True, must_exist=True)
    )
    for n in [4, 6, 8, 10, 14, 16]:
        for t in [3, 5, 9, 15]:
            yield "M", n, 0, t, 0
    for p in sorted(src_dir.iterdir()):
        m = _P_WITNESS_NAME_RE.fullmatch(p.name)
        if m is None:
            continue
        n = parse_strict_int_token(m.group(1), "n", lo=3, hi=100_000, max_digits=9)
        k = parse_strict_int_token(m.group(2), "k", lo=1, hi=100_000, max_digits=9)
        for t in [3, 5, 7, 9, 15]:
            for K in range(1, (n * t - 1) // 2 + 1):
                if K % n in (k, n - k) and (
                    K == 1 or (math.gcd(n, t) == 1 and K % t in (1, t - 1))
                ):
                    yield "P", n, k, t, K


def run_selftest() -> None:
    """Self-test lift strict parameter checking and exact lift regeneration."""
    for bad in (
        ("M", True, 0, 3, 0),
        ("M", 4, 0, 4, 0),
        ("P", 3, 1, True, 1),
        ("X", 3, 1, 3, 1),
    ):
        try:
            list(lift(*bad))
        except ValueError:
            pass
        else:
            raise ValueError(f"lift accepted invalid parameters: {bad!r}")
    edges = list(lift("M", 4, 0, 3, 0))
    require(len(edges) == 36, "unexpected lift edge count")


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        run_selftest()
        print("lift.py selftest PASS")
        return 0
    if argv:
        require(len(argv) == 5, "expected: <family> <n> <k> <t> <K>")
        fam = argv[0]
        n_v = parse_strict_int_token(argv[1], "n", lo=2, hi=100_000, max_digits=9)
        k_v = parse_strict_int_token(argv[2], "k", lo=0, hi=100_000, max_digits=9)
        t_v = parse_strict_int_token(argv[3], "t", lo=3, hi=100_000, max_digits=9)
        K_v = parse_strict_int_token(argv[4], "K", lo=0, hi=10_000_000, max_digits=9)
        print(save(fam, n_v, k_v, t_v, K_v))
        return 0
    data_dir = resolve_safe_path(DATA_DIR, expect_dir=True, must_exist=True, forbid_git_components=True)
    with open(data_dir / "lifts.csv", "w", encoding="utf-8", newline="") as s:
        w = csv.writer(s)
        w.writerow(["family", "base_n", "base_k", "factor", "K", "witness"])
        for arg in suite():
            w.writerow([*arg, save(*arg)])
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        raise SystemExit("ERROR: " + str(exc)) from None
