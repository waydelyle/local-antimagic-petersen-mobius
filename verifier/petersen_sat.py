"""Build a single symmetry-reduced Petersen CNF and optionally produce a DRAT proof."""
import sys

sys.dont_write_bytecode = True

from itertools import combinations
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from release_guard import (
    IMMUTABLE_RELEASE_SHA256,
    prepare_output_target,
    publish_bytes_atomically,
    read_regular_file_bytes,
    require,
    require_int,
    resolve_safe_path,
)

REPO_ROOT = SCRIPT_DIR.parent
LABELS = tuple(range(1, 16))


def lit(i: object, label: object) -> int:
    """Return the positive DIMACS variable id for edge index i and edge label."""
    i_int = require_int(i, "i", lo=0, hi=14)
    l_int = require_int(label, "label", lo=1, hi=15)
    return 15 * i_int + l_int


def build_petersen_cnf() -> tuple[int, list[list[int]]]:
    """Construct the symmetry-reduced Petersen 3-weight unsatisfiability CNF."""
    clauses: list[list[int]] = []

    def one(options: list[int]) -> None:
        clauses.append(options)
        for a, b in combinations(options, 2):
            clauses.append([-a, -b])

    for i in range(15):
        one([lit(i, label) for label in LABELS])
    for label in LABELS:
        one([lit(i, label) for i in range(15)])

    # The matching occupies positions 12, 13, 14 in increasing label order.
    for i in (12, 13):
        for a in LABELS:
            for b in range(1, a):
                clauses.append([-lit(i, a), -lit(i + 1, b)])

    def exact(selector: int, i: int, j: int, k: int, s: int) -> None:
        for a in LABELS:
            for b in LABELS:
                if a == b:
                    continue
                c = s - a - b
                clause = [-selector, -lit(i, a), -lit(j, b)]
                if c in LABELS and c != a and c != b:
                    clause.append(lit(k, c))
                clauses.append(clause)

    one([226, 227])
    last = 227
    for X, x in ((226, 21), (227, 24)):
        exact(X, 12, 13, 14, 120 - 4 * x)
        for j in range(4):
            exact(X, j, 4 + j, 8 + j, x)
        choices: list[int] = []
        for y in range(6, 43):
            z = (240 - 4 * x) // 3 - y
            if z < 6 or z > 42 or len({x, y, z}) != 3:
                continue
            last += 1
            choices.append(last)
            clauses.append([-last, X])
            for i in range(3):
                a, b = sorted({1, 2, 3} - {i + 1})
                exact(last, 12 + i, 4 * i, 4 * i + i + 1, y)
                exact(last, 12 + i, 4 * i + a, 4 * i + b, z)
        clauses.append([-X] + choices)

    require(last == 293 and len(clauses) == 88720, "unexpected Petersen CNF dimensions")
    return last, clauses


def build_petersen_cnf_bytes() -> bytes:
    """Serialize the Petersen CNF to canonical LF-only DIMACS bytes."""
    last, clauses = build_petersen_cnf()
    lines = [f"p cnf {last} {len(clauses)}"]
    for c in clauses:
        lines.append(" ".join(str(v) for v in c) + " 0")
    return ("\n".join(lines) + "\n").encode("ascii")


def verify_shipped_cnf(
    repo_root: Path | None = None,
    *,
    bytes_cache: dict[Path, bytes] | None = None,
) -> tuple[int, int]:
    """Verify that the regenerated Petersen CNF matches certificates/petersen.cnf byte-for-byte."""
    root = REPO_ROOT if repo_root is None else resolve_safe_path(repo_root, expect_dir=True)
    cnf_bytes = build_petersen_cnf_bytes()
    _, shipped = read_regular_file_bytes(root / "certificates" / "petersen.cnf", bytes_cache=bytes_cache)
    require(cnf_bytes == shipped, "regenerated Petersen CNF disagrees with shipped certificates/petersen.cnf")
    return 293, 88720


def run_selftest() -> None:
    """Self-test Petersen CNF builder and strict parameter checks."""
    for bad in ((True, 1), (0, False), (-1, 1), (0, 16)):
        try:
            lit(*bad)
        except ValueError:
            pass
        else:
            raise ValueError(f"lit accepted invalid args: {bad!r}")
    if (REPO_ROOT / "certificates" / "petersen.cnf").is_file():
        verify_shipped_cnf(REPO_ROOT)
    else:
        last, clauses = build_petersen_cnf()
        require(last == 293 and len(clauses) == 88720, "unexpected CNF size")


def _write_output(raw_out: str, payload: bytes) -> Path:
    in_repo_layout = SCRIPT_DIR.name == "verifier" and (REPO_ROOT / "certificates").is_dir()
    if in_repo_layout:
        with prepare_output_target(
            raw_out,
            repo_root=REPO_ROOT,
            canonical_dir_rel="certificates",
            canonical_filename="petersen.cnf",
            allow_create_dirs=False,
        ) as target:
            return publish_bytes_atomically(
                target,
                payload,
                canonical_expected_sha256=IMMUTABLE_RELEASE_SHA256.get("certificates/petersen.cnf"),
            )
    resolved = resolve_safe_path(
        raw_out,
        expect_regular=False,
        must_exist=False,
        forbid_trailing_slash=True,
        forbid_git_components=True,
    )
    resolved.write_bytes(payload)
    return resolved


def main(argv: list[str]) -> int:
    if argv == ["--selftest"]:
        run_selftest()
        print("petersen_sat.py selftest PASS")
        return 0

    check_only = False
    prove = False
    raw_out = "petersen.cnf"
    idx = 0
    while idx < len(argv):
        arg = argv[idx]
        if arg == "--check-only":
            check_only = True
            idx += 1
        elif arg == "--prove":
            prove = True
            idx += 1
        elif arg == "--out":
            require(idx + 1 < len(argv), "--out requires a path argument")
            raw_out = argv[idx + 1]
            idx += 2
        else:
            raise ValueError(f"unknown argument: {arg}")

    if check_only:
        require(not prove, "--check-only cannot be combined with --prove")
        v_cnt, c_cnt = verify_shipped_cnf(REPO_ROOT)
        print("variables", v_cnt, "clauses", c_cnt, "VERIFIED", flush=True)
        return 0

    last, clauses = build_petersen_cnf()
    lines = [f"p cnf {last} {len(clauses)}"]
    for c in clauses:
        lines.append(" ".join(str(v) for v in c) + " 0")
    payload = ("\n".join(lines) + "\n").encode("ascii")

    written = _write_output(raw_out, payload)
    print("variables", last, "clauses", len(clauses), flush=True)

    if prove:
        from pysat.solvers import Cadical195

        with Cadical195(bootstrap_with=clauses, with_proof=True) as solver:
            if solver.solve():
                raise SystemExit("SAT")
            proof = solver.get_proof()
            drat_payload = ("\n".join(proof) + "\n").encode("ascii")
            _write_output(str(written.with_suffix(".drat")), drat_payload)
            print("UNSAT", len(proof), "proof lines")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (ValueError, OSError) as exc:
        raise SystemExit("ERROR: " + str(exc)) from None
