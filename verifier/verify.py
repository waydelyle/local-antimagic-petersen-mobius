"""Usage: python3 verify.py P 5 2 3 P5_2.csv (M uses k=0). Independent of search."""
import sys

sys.dont_write_bytecode = True

from collections import Counter
from itertools import combinations
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from release_guard import (
    parse_strict_csv_bytes,
    parse_strict_int_token,
    read_regular_file_bytes,
    require,
    require_bool,
    require_int,
    require_str,
)


def check(
    kind: object,
    n: object,
    k: object,
    count: object,
    path: object,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
    quiet: bool = False,
) -> list[int]:
    """Verify a local antimagic edge-labeling CSV for P(n, k) or M_{2n}."""
    kind_s = require_str(kind, "kind", non_empty=True, max_len=1)
    n_int = require_int(n, "n", lo=2, hi=100_000)
    k_int = require_int(k, "k", lo=0, hi=100_000)
    count_int = require_int(count, "count", lo=1, hi=100_000)
    require_bool(quiet, "quiet")

    valid_params = (kind_s == "P" and n_int >= 3 and 0 < 2 * k_int < n_int) or (
        kind_s == "M" and n_int >= 2 and k_int == 0
    )
    require(valid_params, "invalid parameters")

    def adjacent(i: int, j: int) -> bool:
        d = j - i
        if kind_s == "M":
            return d in (1, n_int, 2 * n_int - 1)
        if i < n_int <= j:
            return d == n_int
        step = 1 if j < n_int else k_int
        return d in (step, n_int - step)

    expected = {(i, j) for i, j in combinations(range(2 * n_int), 2) if adjacent(i, j)}
    require(len(expected) == 3 * n_int, "bad graph")

    _, raw = read_regular_file_bytes(path, bytes_cache=bytes_cache)
    rows = parse_strict_csv_bytes(raw, allow_crlf=False)
    require(len(rows) > 0 and rows[0] == ["u", "v", "label"], "header")

    pairs: dict[tuple[int, int], int] = {}
    max_label = 3 * n_int
    max_vertex = 2 * n_int - 1
    for row in rows[1:]:
        require(len(row) == 3, "row width")
        i = parse_strict_int_token(row[0], "u", lo=0, hi=max_vertex, max_digits=9)
        j = parse_strict_int_token(row[1], "v", lo=0, hi=max_vertex, max_digits=9)
        w = parse_strict_int_token(row[2], "label", lo=1, hi=max_label, max_digits=9)
        require(i < j and (i, j) not in pairs, "edge order or duplicate")
        pairs[i, j] = w

    require(pairs.keys() == expected, "edge mismatch")
    require(sorted(pairs.values()) == list(range(1, 3 * n_int + 1)), "permutation")

    sums: list[int] = []
    for v in range(2 * n_int):
        incident = [a for e, a in pairs.items() if v in e]
        require(len(incident) == 3, "degree")
        sums.append(sum(incident))

    require(sum(sums) == 3 * n_int * (3 * n_int + 1), "checksum")
    for i, j in sorted(expected):
        if sums[i] == sums[j]:
            raise ValueError(f"adjacent tie {i},{j} at {sums[i]}")

    hist = dict(sorted(Counter(sums).items()))
    if len(hist) != count_int:
        raise ValueError(f"weight count {len(hist)}")

    if not quiet:
        print(f"PASS {kind_s}({n_int},{k_int}) V={2 * n_int} E={len(pairs)} ties=0 weights={hist}")
    return sums


def run_selftest() -> None:
    """Self-test verify.check on controls and invalid direct-API parameters."""
    control = _SCRIPT_DIR / "control.csv"
    corrupt = _SCRIPT_DIR / "corrupt.csv"
    cache: dict[Path, bytes] = {}
    sums = check("P", 3, 1, 3, str(control), bytes_cache=cache, quiet=True)
    require(len(sums) == 6 and len(set(sums)) == 3, "control witness failed")

    for bad_args in (
        ("P", True, 1, 3, str(control)),
        ("P", 3, False, 3, str(control)),
        ("P", 3, 1, True, str(control)),
        ("P", 3, 1, 3, str(corrupt)),
        ("P", 3, 1, 4, str(control)),
        ("P", 3, 1, 3, str(control) + "/"),
        ("P", 3, 1, 3, str(control) + "/."),
    ):
        try:
            check(*bad_args, quiet=True)
        except ValueError:
            pass
        else:
            raise ValueError(f"verify.check accepted invalid input: {bad_args!r}")


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        run_selftest()
        print("verify.py selftest PASS")
        return 0
    if len(argv) != 5:
        raise ValueError("expected: <kind> <n> <k> <count> <path> (or --selftest)")
    kind, raw_n, raw_k, raw_count, raw_path = argv
    n_val = parse_strict_int_token(raw_n, "n", lo=2, hi=100_000, max_digits=9)
    k_val = parse_strict_int_token(raw_k, "k", lo=0, hi=100_000, max_digits=9)
    c_val = parse_strict_int_token(raw_count, "count", lo=1, hi=100_000, max_digits=9)
    check(kind, n_val, k_val, c_val, raw_path)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        raise SystemExit("REJECT " + str(exc)) from None
