"""Adversarial witness tests: exhaustive single transpositions and structured hostile controls."""
import collections
import contextlib
import csv
import io
import tempfile
from itertools import combinations
from pathlib import Path
from verify import check

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
WITNESS_DIR = REPO_ROOT / "witnesses" if (REPO_ROOT / "witnesses").is_dir() else Path(".")
LIFT_DIR = WITNESS_DIR / "lifts" if (WITNESS_DIR / "lifts").is_dir() else Path(".")
CONTROL_DIR = SCRIPT_DIR if (SCRIPT_DIR / "control.csv").is_file() else Path(".")


def resolve_witness(name):
    for base in (WITNESS_DIR, LIFT_DIR, CONTROL_DIR, Path(".")):
        candidate = base / name
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"witness file not found: {name}")


def run_hostile_check(kind, n, k, q, rows, header, tmp_file):
    with open(tmp_file, "w", newline="") as s:
        csv.writer(s).writerows([header, *rows])
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            check(kind, n, k, q, tmp_file)
    except ValueError as e:
        return str(e)
    return "accepted"


def classify(n, k, kind, name, q, tmp_file):
    path = resolve_witness(name)
    table = list(csv.reader(open(path, newline="")))
    rows = [list(map(int, r)) for r in table[1:]]
    counts = collections.Counter()
    for i, j in combinations(range(len(rows)), 2):
        rows[i][2], rows[j][2] = rows[j][2], rows[i][2]
        a = [0] * (2 * n)
        for u, v, x in rows:
            a[u] += x
            a[v] += x
        tied = any(a[u] == a[v] for u, v, _ in rows)
        r = run_hostile_check(kind, n, k, q, rows, table[0], tmp_file)
        assert (r == "accepted") == (not tied and len(set(a)) == q)
        assert r.startswith("adjacent tie") == tied
        bucket = (
            "tie with same count"
            if tied and len(set(a)) == q
            else "tie"
            if tied
            else "other count"
            if len(set(a)) != q
            else "accepted valid"
        )
        counts[bucket] += 1
        rows[i][2], rows[j][2] = rows[j][2], rows[i][2]
    malformed = [
        rows[:-1],
        rows + [rows[0]],
        [[rows[0][1], rows[0][0], rows[0][2]]] + rows[1:],
        [rows[0][:2] + [rows[1][-1]]] + rows[1:],
        [rows[0][:2] + [0]] + rows[1:],
        [rows[0][:2] + ["1.0"]] + rows[1:],
        [[0, 2, rows[0][-1]]] + rows[1:],
    ]
    for edit in malformed:
        assert run_hostile_check(kind, n, k, q, edit, table[0], tmp_file) != "accepted"
    print(name, sum(counts.values()), dict(counts), "7 malformed variants rejected")


def structured_hostile_controls(tmp_file):
    targets = [
        (3, 1, "P", "control.csv", 3),
        (5, 2, "P", "small_5_4.csv", 4),
        (6, 2, "P", "small_6_4.csv", 4),
        (8, 0, "M", "M8_0.csv", 3),
        (10, 0, "M", "M10_0.csv", 3),
        (210, 29, "P", "lift_P210_29_from_14_1.csv", 3),
    ]
    rejected = 0
    total = 0
    for n, k, kind, name, q in targets:
        path = resolve_witness(name)
        table = list(csv.reader(open(path, newline="")))
        header = table[0]
        rows = [list(map(int, r)) for r in table[1:]]
        edge_set = {(u, v) for u, v, _ in rows}
        m = len(rows)
        non_edge = None
        for u in range(2 * n):
            for v in range(u + 1, 2 * n):
                if (u, v) not in edge_set:
                    non_edge = (u, v)
                    break
            if non_edge is not None:
                break
        tie_rows = None
        for i in range(len(rows)):
            for j in range(i + 1, len(rows)):
                cand = [list(r) for r in rows]
                cand[i][2], cand[j][2] = cand[j][2], cand[i][2]
                sums = [0] * (2 * n)
                for u, v, w in cand:
                    sums[u] += w
                    sums[v] += w
                if any(sums[u] == sums[v] for u, v, _ in cand):
                    tie_rows = cand
                    break
            if tie_rows is not None:
                break
        assert tie_rows is not None
        cases = [
            ("wrong_target_count", q + 1 if q == 3 else q - 1, rows),
            ("duplicate_label", q, [[rows[0][0], rows[0][1], rows[1][2]]] + rows[1:]),
            ("zero_label", q, [[rows[0][0], rows[0][1], 0]] + rows[1:]),
            ("overflow_label", q, [[rows[0][0], rows[0][1], m + 1]] + rows[1:]),
            ("missing_edge", q, rows[:-1]),
            ("reversed_endpoints", q, [[rows[0][1], rows[0][0], rows[0][2]]] + rows[1:]),
            ("non_edge_substitution", q, [[non_edge[0], non_edge[1], rows[0][2]]] + rows[1:]),
            ("tie_transposition", q, tie_rows),
        ]
        for label, target_q, edited in cases:
            total += 1
            res = run_hostile_check(kind, n, k, target_q, edited, header, tmp_file)
            assert res != "accepted", f"hostile control {name}/{label} unexpectedly accepted"
            rejected += 1
    print(f"Structured hostile witness controls rejected: {rejected}/{total}")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        tmp_file = Path(temp) / "mutation.csv"
        for arg in [
            (3, 1, "P", "control.csv", 3),
            (5, 2, "P", "small_5_4.csv", 4),
            (6, 2, "P", "small_6_4.csv", 4),
            (8, 0, "M", "M8_0.csv", 3),
            (10, 0, "M", "M10_0.csv", 3),
        ]:
            classify(*arg, tmp_file)
        structured_hostile_controls(tmp_file)
