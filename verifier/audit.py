"""Verify all shipped witnesses, index rows, lower bounds, SAT CNF, mutations, controls, and release integrity."""
import sys

sys.dont_write_bytecode = True

from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import lift as lift_mod
import lower_audit
import mutations
import petersen_sat
from release_guard import (
    parse_strict_csv_bytes,
    parse_strict_int_token,
    read_regular_file_bytes,
    require,
    require_bool,
    require_str,
    resolve_safe_path,
    verify_release_integrity,
)
from verify import check

REPO_ROOT = SCRIPT_DIR.parent


def resolve_witness(name: object, base_dirs: tuple[Path, ...]) -> Path:
    """Resolve a witness CSV strictly within allowed search directories."""
    name_s = require_str(name, "witness_name", non_empty=True, max_len=255)
    require("/" not in name_s and name_s not in (".", ".."), "invalid witness filename")
    for base in base_dirs:
        candidate = base / name_s
        if candidate.is_file():
            return resolve_safe_path(candidate, expect_regular=True, must_exist=True)
    raise ValueError(f"witness file not found: {name_s}")


_RUN_TABLE_HEADER = ["family", "n", "k", "budget", "seed", "search", "verification"]
_INDEX_TABLE_HEADER = ["family", "n", "k", "order", "size", "chi_la", "witness"]
_LEDGER_TABLE_HEADER = [
    "family",
    "n",
    "k",
    "method",
    "parameters",
    "prior_record_or_fallback",
    "source",
    "attempt_outcome",
    "file",
    "final_exact_value",
]


def _read_csv_dicts(
    path: Path,
    *,
    expected_header: list[str],
    bytes_cache: dict[Path, bytes],
    allow_crlf: bool = True,
) -> list[dict[str, str]]:
    _, raw = read_regular_file_bytes(path, bytes_cache=bytes_cache)
    rows = parse_strict_csv_bytes(raw, allow_crlf=allow_crlf)
    require(len(rows) >= 1 and len(rows[0]) > 0, f"empty CSV: {path.name}")
    header = rows[0]
    require(header == expected_header, f"unexpected CSV header in {path.name}: {header!r}")
    out: list[dict[str, str]] = []
    for row in rows[1:]:
        require(len(row) == len(header), f"CSV row width mismatch in {path.name}")
        out.append(dict(zip(header, row)))
    return out


def _verify_witness_suite(
    *,
    data_dir: Path,
    witness_dir: Path,
    lift_dir: Path,
    control_dir: Path,
    bytes_cache: dict[Path, bytes],
    verify_lift_algebra: bool,
    quiet: bool,
) -> tuple[int, int, int]:
    base_dirs = (witness_dir, lift_dir, control_dir)
    count = 0
    for filename in ("runs.csv", "extended.csv", "extra.csv"):
        for r in _read_csv_dicts(
            data_dir / filename,
            expected_header=_RUN_TABLE_HEADER,
            bytes_cache=bytes_cache,
            allow_crlf=True,
        ):
            if not r["verification"].startswith("PASS"):
                continue
            fam = r["family"]
            n_val = parse_strict_int_token(r["n"], "n", lo=2, hi=100_000, max_digits=9)
            k_val = parse_strict_int_token(r["k"], "k", lo=0, hi=100_000, max_digits=9)
            w_path = resolve_witness(f"{fam}{n_val}_{k_val}.csv", base_dirs)
            check(fam, n_val, k_val, 3, w_path, bytes_cache=bytes_cache, quiet=quiet)
            count += 1

    for n_val in (4, 5, 6):
        k_val = 1 if n_val == 4 else 2
        w_path = resolve_witness(f"small_{n_val}_4.csv", base_dirs)
        check("P", n_val, k_val, 4, w_path, bytes_cache=bytes_cache, quiet=quiet)
        count += 1

    lift_count = 0
    _, lifts_raw = read_regular_file_bytes(data_dir / "lifts.csv", bytes_cache=bytes_cache)
    lifts_rows = parse_strict_csv_bytes(lifts_raw, allow_crlf=True)
    require(
        len(lifts_rows) >= 2
        and lifts_rows[0] == ["family", "base_n", "base_k", "factor", "K", "witness"],
        "invalid lifts.csv header",
    )
    for row in lifts_rows[1:]:
        require(len(row) == 6, "invalid lifts.csv row width")
        fam, raw_n, raw_k, raw_t, raw_K, wname = row
        n_val = parse_strict_int_token(raw_n, "base_n", lo=2, hi=100_000, max_digits=9)
        k_val = parse_strict_int_token(raw_k, "base_k", lo=0, hi=100_000, max_digits=9)
        t_val = parse_strict_int_token(raw_t, "factor", lo=3, hi=100_000, max_digits=9)
        K_val = parse_strict_int_token(raw_K, "K", lo=0, hi=10_000_000, max_digits=9)
        w_path = resolve_witness(wname, base_dirs)
        check(fam, n_val * t_val, K_val, 3, w_path, bytes_cache=bytes_cache, quiet=quiet)
        if verify_lift_algebra:
            expected_edges = list(
                lift_mod.lift(
                    fam, n_val, k_val, t_val, K_val, base_dir=witness_dir, bytes_cache=bytes_cache
                )
            )
            _, shipped_raw = read_regular_file_bytes(w_path, bytes_cache=bytes_cache)
            shipped_rows = parse_strict_csv_bytes(shipped_raw, allow_crlf=False)
            shipped_edges = [
                (
                    parse_strict_int_token(r[0], "u", lo=0, max_digits=9),
                    parse_strict_int_token(r[1], "v", lo=0, max_digits=9),
                    parse_strict_int_token(r[2], "label", lo=1, max_digits=9),
                )
                for r in shipped_rows[1:]
            ]
            require(
                shipped_edges == expected_edges,
                f"lifted witness algebraic mismatch: {wname}",
            )
        count += 1
        lift_count += 1

    if not quiet:
        print(f"Verified {count} generated witness files ({lift_count} odd lifts)")

    control_path = resolve_witness("control.csv", base_dirs)
    check("P", 3, 1, 3, control_path, bytes_cache=bytes_cache, quiet=quiet)
    if not quiet:
        print(f"Total valid witness files verified: {count + 1}")

    index_count = 0
    index_path = data_dir / "index.csv"
    if index_path.is_file():
        rows = _read_csv_dicts(
            index_path,
            expected_header=_INDEX_TABLE_HEADER,
            bytes_cache=bytes_cache,
            allow_crlf=True,
        )
        for r in rows:
            fam = r["family"]
            n_val = parse_strict_int_token(r["n"], "n", lo=2, hi=100_000, max_digits=9)
            k_val = parse_strict_int_token(r["k"], "k", lo=0, hi=100_000, max_digits=9)
            order_val = parse_strict_int_token(r["order"], "order", lo=4, hi=200_000, max_digits=9)
            size_val = parse_strict_int_token(r["size"], "size", lo=6, hi=300_000, max_digits=9)
            chi_val = parse_strict_int_token(r["chi_la"], "chi_la", lo=3, hi=4, max_digits=2)
            require(order_val == 2 * n_val and size_val == 3 * n_val, "index.csv order/size mismatch")
            w_path = resolve_witness(r["witness"], base_dirs)
            check(fam, n_val, k_val, chi_val, w_path, bytes_cache=bytes_cache, quiet=quiet)
            index_count += 1
        if not quiet:
            print(f"Verified all {index_count} rows of index.csv")

    for spec_name, spec_count in (("corrupt.csv", 3), ("control.csv", 4)):
        spec_path = resolve_witness(spec_name, base_dirs)
        try:
            check("P", 3, 1, spec_count, spec_path, bytes_cache=bytes_cache, quiet=True)
        except ValueError as exc:
            if not quiet:
                print("Expected rejection:", exc)
        else:
            raise ValueError("negative control accepted")

    return count, lift_count, index_count


def audit_repo(
    repo_root: object | None = None,
    *,
    quiet: bool = False,
) -> dict[str, object]:
    """Run semantic-first mathematical verification followed by release integrity verification."""
    require_bool(quiet, "quiet")
    root = (
        resolve_safe_path(REPO_ROOT, expect_dir=True, must_exist=True)
        if repo_root is None
        else resolve_safe_path(repo_root, expect_dir=True, must_exist=True)
    )
    data_dir = resolve_safe_path(root / "data", expect_dir=True, must_exist=True)
    witness_dir = resolve_safe_path(root / "witnesses", expect_dir=True, must_exist=True)
    lift_dir = resolve_safe_path(witness_dir / "lifts", expect_dir=True, must_exist=True)
    control_dir = resolve_safe_path(root / "verifier", expect_dir=True, must_exist=True)

    # Single shared bytes_cache used across semantic checks and release integrity checks.
    bytes_cache: dict[Path, bytes] = {}

    # Phase 1: Mathematical, graph, lift, lower-bound, SAT CNF, and adversarial mutation checks FIRST.
    count, lift_count, index_count = _verify_witness_suite(
        data_dir=data_dir,
        witness_dir=witness_dir,
        lift_dir=lift_dir,
        control_dir=control_dir,
        bytes_cache=bytes_cache,
        verify_lift_algebra=True,
        quiet=quiet,
    )
    require(count == 257 and lift_count == 221 and index_count == 241, "unexpected witness counts")

    ledger_rows = _read_csv_dicts(
        data_dir / "dead_end_ledger.csv",
        expected_header=_LEDGER_TABLE_HEADER,
        bytes_cache=bytes_cache,
        allow_crlf=True,
    )
    require(len(ledger_rows) == 322, "unexpected dead_end_ledger.csv row count")

    lower_audit.structure(quiet=quiet)
    lower_audit.exclude(quiet=quiet)
    petersen_sat.verify_shipped_cnf(root, bytes_cache=bytes_cache)
    mutations.run_all_mutations(
        bytes_cache=bytes_cache,
        base_dirs=(witness_dir, lift_dir, control_dir),
        quiet=quiet,
    )

    # Phase 2: Release integrity checks reusing bytes_cache.
    integrity = verify_release_integrity(root, bytes_cache=bytes_cache)
    if not quiet:
        print(
            f"Release integrity verified: {integrity['tracked_files']} tracked files, "
            f"{integrity['immutable_files']} pinned immutable files, .zenodo.json, PNG, and .git clean"
        )
    return {
        "witnesses": count + 1,
        "lifts": lift_count,
        "index_rows": index_count,
        "cached_files": len(bytes_cache),
        "integrity": integrity,
    }


def audit(*, quiet: bool = False) -> dict[str, object]:
    """Run repository audit when in repo layout, or flat-directory audit in clean-room reproduction."""
    require_bool(quiet, "quiet")
    in_repo_layout = SCRIPT_DIR.name == "verifier" or (REPO_ROOT / "SHA256SUMS.txt").is_file()
    if in_repo_layout:
        return audit_repo(REPO_ROOT, quiet=quiet)

    flat_dir = resolve_safe_path(SCRIPT_DIR, expect_dir=True, must_exist=True)
    bytes_cache: dict[Path, bytes] = {}
    count, lift_count, index_count = _verify_witness_suite(
        data_dir=flat_dir,
        witness_dir=flat_dir,
        lift_dir=flat_dir,
        control_dir=flat_dir,
        bytes_cache=bytes_cache,
        verify_lift_algebra=True,
        quiet=quiet,
    )
    return {"witnesses": count + 1, "lifts": lift_count, "index_rows": index_count}


def run_selftest() -> None:
    """Run full audit selftest including guard primitives and clean repository audit."""
    from release_guard import run_guard_selftest

    run_guard_selftest()
    audit_repo(REPO_ROOT, quiet=True)


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        run_selftest()
        print("audit.py selftest PASS")
        return 0
    if len(argv) == 2 and argv[0] == "--repo-root":
        audit_repo(argv[1], quiet=False)
        return 0
    if argv:
        raise ValueError("usage: audit.py [--selftest | --repo-root DIR]")
    audit(quiet=False)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        raise SystemExit("ERROR: " + str(exc)) from None
