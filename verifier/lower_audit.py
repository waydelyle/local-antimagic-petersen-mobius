"""No CNF, solver or search imports. Cross-check both negative results directly."""
import sys

sys.dont_write_bytecode = True

from collections import Counter
from itertools import combinations, product
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from release_guard import require, require_bool, require_int


def partitions(n: object):
    """Enumerate all canonical unlabeled proper 3-partitions of P(n, 2)."""
    n_int = require_int(n, "n", lo=3, hi=20)
    edges = []
    for i in range(n_int):
        edges.extend([(i, (i + 1) % n_int), (i, i + n_int), (n_int + i, n_int + (i + 2) % n_int)])
    nb = [{b if a == v else a for a, b in edges if v in (a, b)} for v in range(2 * n_int)]
    # First two vertices are adjacent, so a unique renaming fixes 0, 1.
    for suffix in product(range(3), repeat=2 * n_int - 2):
        c = (0, 1) + suffix
        if any(c[a] == c[b] for a, b in edges):
            continue
        groups = sorted(({i for i in range(2 * n_int) if c[i] == j} for j in range(3)), key=len)
        yield groups, nb


def structure(*, quiet: bool = False) -> dict[int, int]:
    """Verify structural obstructions for P(6, 2) (Durer) and P(5, 2) (Petersen)."""
    require_bool(quiet, "quiet")
    counts: Counter[int] = Counter()
    for g, _ in partitions(6):
        require(list(map(len, g)) == [4, 4, 4], "unexpected P(6,2) partition sizes")
        counts[6] += 1
    require(18 * 19 % 4 != 0, "Durer parity obstruction failed")
    for (A, B, C), nb in partitions(5):
        require(list(map(len, (A, B, C))) == [3, 3, 4], "unexpected P(5,2) partition sizes")
        pairs = {v: frozenset(nb[v] & C) for v in A | B}
        require(set(pairs.values()) == set(map(frozenset, combinations(C, 2))), "pair bijection failed")
        if not set.intersection(*(set(pairs[v]) for v in A)):
            A, B = B, A
        require(len(set.intersection(*(set(pairs[v]) for v in A))) == 1, "star intersection failed")
        for v in A:
            require(len(nb[v] & B) == 1, "matching edge count failed")
            (u,) = nb[v] & B
            require(pairs[v] | pairs[u] == C, "complement pair failed")
        counts[5] += 1
    result = dict(counts)
    require(result == {6: 16, 5: 20}, "unexpected proper 3-partition counts")
    if not quiet:
        print("Unlabeled proper 3-partitions checked", result)
    return result


def exclude(*, quiet: bool = False) -> tuple[int, int, int]:
    """Exhaustively verify that P(5, 2) admits zero 3-weight local antimagic labelings."""
    require_bool(quiet, "quiet")
    labels = set(range(1, 16))
    matchings = 0
    cases = 0
    tests = 0
    for r in combinations(range(1, 16), 3):
        if (120 - sum(r)) % 4:
            continue
        x = (120 - sum(r)) // 4
        if (240 - 4 * x) % 3:
            continue
        matchings += 1
        free = labels - set(r)
        for y in range(6, 43):
            z = (240 - 4 * x) // 3 - y
            if z == x or y == x or y == z or not (6 <= z <= 42):
                continue
            cases += 1
            rows = []
            for i, w in enumerate(r, 1):
                options = set()
                j, k = sorted({1, 2, 3} - {i})
                for a in free:
                    b = y - a - w
                    if b not in free or b == a:
                        continue
                    for c in free - {a, b}:
                        d = z - c - w
                        if d not in free - {a, b, c}:
                            continue
                        row = [a, 0, 0, 0]
                        row[i], row[j], row[k] = b, c, d
                        options.add(tuple(row))
                rows.append(options)
            rows.sort(key=len)
            for p in rows[0]:
                for q in rows[1]:
                    if set(p) & set(q):
                        continue
                    tests += 1
                    last = tuple(x - a - b for a, b in zip(p, q))
                    require(
                        last not in rows[2] or set(last) != free - set(p) - set(q),
                        "unexpected P(5,2) 3-weight completion",
                    )
    require((matchings, cases, tests) == (39, 1320, 49536), "unexpected exclusion counts")
    if not quiet:
        print(
            "Petersen matching triples",
            matchings,
            "weight cases",
            cases,
            "disjoint row pairs",
            tests,
            "completions 0",
        )
    return matchings, cases, tests


def run_selftest() -> None:
    """Self-test lower_audit strict parameter enforcement and exact verification."""
    for bad_n in (True, False, 2, "5"):
        try:
            next(partitions(bad_n))
        except ValueError:
            pass
        else:
            raise ValueError(f"partitions accepted invalid n: {bad_n!r}")
    structure(quiet=True)
    exclude(quiet=True)


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        run_selftest()
        print("lower_audit.py selftest PASS")
        return 0
    if argv:
        raise ValueError("unexpected arguments to lower_audit.py")
    structure()
    exclude()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        raise SystemExit("ERROR: " + str(exc)) from None
