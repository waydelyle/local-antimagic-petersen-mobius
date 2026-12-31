"""Adversarial witness tests: exhaustive single transpositions and structured hostile controls."""
import sys

sys.dont_write_bytecode = True

import collections
import contextlib
import csv
import io
import tempfile
from itertools import combinations
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from release_guard import (
    parse_strict_csv_bytes,
    parse_strict_int_token,
    read_regular_file_bytes,
    require,
    require_bool,
    require_int,
    require_str,
    resolve_safe_path,
)
from verify import check

REPO_ROOT = SCRIPT_DIR.parent
WITNESS_DIR = REPO_ROOT / "witnesses" if (REPO_ROOT / "witnesses").is_dir() else Path(".")
LIFT_DIR = WITNESS_DIR / "lifts" if (WITNESS_DIR / "lifts").is_dir() else Path(".")
CONTROL_DIR = SCRIPT_DIR if (SCRIPT_DIR / "control.csv").is_file() else Path(".")


def resolve_witness(name: object, *, base_dirs: tuple[Path, ...] | None = None) -> Path:
    """Resolve a witness filename strictly within the configured search directories."""
    name_s = require_str(name, "witness_name", non_empty=True, max_len=255)
    require("/" not in name_s and name_s not in (".", ".."), "invalid witness filename")
    dirs = base_dirs if base_dirs is not None else (WITNESS_DIR, LIFT_DIR, CONTROL_DIR, Path("."))
    for base in dirs:
        candidate = base / name_s
        if candidate.is_file():
            return resolve_safe_path(candidate, expect_regular=True, must_exist=True)
    raise ValueError(f"witness file not found: {name_s}")


def _load_witness_table(
    path: Path,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
) -> tuple[list[str], list[list[int]]]:
    _, raw = read_regular_file_bytes(path, bytes_cache=bytes_cache)
    table = parse_strict_csv_bytes(raw, allow_crlf=False)
    require(len(table) > 1 and table[0] == ["u", "v", "label"], "invalid witness table")
    rows: list[list[int]] = []
    for row in table[1:]:
        require(len(row) == 3, "invalid witness row width")
        rows.append(
            [
                parse_strict_int_token(row[0], "u", lo=0, max_digits=9),
                parse_strict_int_token(row[1], "v", lo=0, max_digits=9),
                parse_strict_int_token(row[2], "label", lo=1, max_digits=9),
            ]
        )
    return table[0], rows


def run_hostile_check(
    kind: object,
    n: object,
    k: object,
    q: object,
    rows: list[list[object]],
    header: list[str],
    tmp_file: Path,
) -> str:
    """Write a mutated witness CSV and invoke verify.check, returning error text or 'accepted'."""
    kind_s = require_str(kind, "kind", non_empty=True, max_len=1)
    n_int = require_int(n, "n", lo=2, hi=100_000)
    k_int = require_int(k, "k", lo=0, hi=100_000)
    q_int = require_int(q, "q", lo=1, hi=100_000)
    with open(tmp_file, "w", encoding="utf-8", newline="") as s:
        csv.writer(s, lineterminator="\n").writerows([header, *rows])
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            check(kind_s, n_int, k_int, q_int, str(tmp_file))
    except ValueError as exc:
        return str(exc)
    return "accepted"


def classify(
    n: object,
    k: object,
    kind: object,
    name: object,
    q: object,
    tmp_file: Path,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
    base_dirs: tuple[Path, ...] | None = None,
    quiet: bool = False,
) -> dict[str, int]:
    """Exhaustively test all single edge-label transpositions and 7 malformed edits."""
    n_int = require_int(n, "n", lo=2, hi=100_000)
    k_int = require_int(k, "k", lo=0, hi=100_000)
    kind_s = require_str(kind, "kind", non_empty=True, max_len=1)
    name_s = require_str(name, "name", non_empty=True, max_len=255)
    q_int = require_int(q, "q", lo=1, hi=100_000)
    require_bool(quiet, "quiet")

    path = resolve_witness(name_s, base_dirs=base_dirs)
    header, rows = _load_witness_table(path, bytes_cache=bytes_cache)
    counts: collections.Counter[str] = collections.Counter()
    for i, j in combinations(range(len(rows)), 2):
        rows[i][2], rows[j][2] = rows[j][2], rows[i][2]
        a = [0] * (2 * n_int)
        for u, v, x in rows:
            a[u] += x
            a[v] += x
        tied = any(a[u] == a[v] for u, v, _ in rows)
        r = run_hostile_check(kind_s, n_int, k_int, q_int, rows, header, tmp_file)
        require((r == "accepted") == (not tied and len(set(a)) == q_int), "transposition verdict mismatch")
        require(r.startswith("adjacent tie") == tied, "tie classification mismatch")
        bucket = (
            "tie with same count"
            if tied and len(set(a)) == q_int
            else "tie"
            if tied
            else "other count"
            if len(set(a)) != q_int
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
        require(
            run_hostile_check(kind_s, n_int, k_int, q_int, edit, header, tmp_file) != "accepted",
            "malformed witness variant unexpectedly accepted",
        )
    result = dict(counts)
    if not quiet:
        print(name_s, sum(counts.values()), result, "7 malformed variants rejected")
    return result


def structured_hostile_controls(
    tmp_file: Path,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
    base_dirs: tuple[Path, ...] | None = None,
    quiet: bool = False,
) -> tuple[int, int]:
    """Run 48 structured hostile witness controls across 6 representative certificates."""
    require_bool(quiet, "quiet")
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
        path = resolve_witness(name, base_dirs=base_dirs)
        header, rows = _load_witness_table(path, bytes_cache=bytes_cache)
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
        require(non_edge is not None, "failed to find non-edge")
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
        require(tie_rows is not None, "failed to construct tie transposition")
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
            require(res != "accepted", f"hostile control {name}/{label} unexpectedly accepted")
            rejected += 1
    if not quiet:
        print(f"Structured hostile witness controls rejected: {rejected}/{total}")
    return rejected, total


def run_all_mutations(
    *,
    bytes_cache: dict[Path, bytes] | None = None,
    base_dirs: tuple[Path, ...] | None = None,
    quiet: bool = False,
) -> tuple[int, int]:
    """Run exhaustive single-transposition tests and 48 structured hostile controls."""
    require_bool(quiet, "quiet")
    with tempfile.TemporaryDirectory() as temp:
        tmp_file = Path(temp) / "mutation.csv"
        transpositions = 0
        for arg in (
            (3, 1, "P", "control.csv", 3),
            (5, 2, "P", "small_5_4.csv", 4),
            (6, 2, "P", "small_6_4.csv", 4),
            (8, 0, "M", "M8_0.csv", 3),
            (10, 0, "M", "M10_0.csv", 3),
        ):
            counts = classify(
                *arg, tmp_file, bytes_cache=bytes_cache, base_dirs=base_dirs, quiet=quiet
            )
            transpositions += sum(counts.values())
        rejected, total = structured_hostile_controls(
            tmp_file, bytes_cache=bytes_cache, base_dirs=base_dirs, quiet=quiet
        )
    require(transpositions == 1005 and rejected == 48 and total == 48, "unexpected mutation totals")
    return transpositions, rejected


def run_selftest() -> None:
    """Self-test mutations strict type checks and adversarial rejection suite."""
    with tempfile.TemporaryDirectory() as temp:
        tmp_file = Path(temp) / "m.csv"
        try:
            classify(True, 1, "P", "control.csv", 3, tmp_file, quiet=True)
        except ValueError:
            pass
        else:
            raise ValueError("classify accepted bool n")
    run_all_mutations(quiet=True)


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        run_selftest()
        print("mutations.py selftest PASS")
        return 0
    if argv:
        raise ValueError("unexpected arguments to mutations.py")
    run_all_mutations(quiet=False)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        raise SystemExit("ERROR: " + str(exc)) from None
