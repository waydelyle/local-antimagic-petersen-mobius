"""Verify all shipped witnesses, index rows, and calibration controls. Requires no solver."""
import csv
from pathlib import Path
from verify import check

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
DATA_DIR = REPO_ROOT / "data" if (REPO_ROOT / "data").is_dir() else Path(".")
WITNESS_DIR = REPO_ROOT / "witnesses" if (REPO_ROOT / "witnesses").is_dir() else Path(".")
LIFT_DIR = WITNESS_DIR / "lifts" if (WITNESS_DIR / "lifts").is_dir() else Path(".")
CONTROL_DIR = SCRIPT_DIR if (SCRIPT_DIR / "control.csv").is_file() else Path(".")


def resolve_witness(name):
    for base in (WITNESS_DIR, LIFT_DIR, CONTROL_DIR, Path(".")):
        candidate = base / name
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"witness file not found: {name}")


def audit():
    count = 0
    for filename in ("runs.csv", "extended.csv", "extra.csv"):
        with open(DATA_DIR / filename, newline="") as f:
            for r in csv.DictReader(f):
                if not r["verification"].startswith("PASS"):
                    continue
                fam, n, k = r["family"], int(r["n"]), int(r["k"])
                check(fam, n, k, 3, resolve_witness(f"{fam}{n}_{k}.csv"))
                count += 1
    for n in (4, 5, 6):
        check("P", n, 1 if n == 4 else 2, 4, resolve_witness(f"small_{n}_4.csv"))
        count += 1
    lift_count = 0
    with open(DATA_DIR / "lifts.csv", newline="") as f:
        for fam, n, k, t, K, path in list(csv.reader(f))[1:]:
            check(fam, int(n) * int(t), int(K), 3, resolve_witness(path))
            count += 1
            lift_count += 1
    print(f"Verified {count} generated witness files ({lift_count} odd lifts)")
    check("P", 3, 1, 3, resolve_witness("control.csv"))
    print(f"Total valid witness files verified: {count + 1}")
    index_path = DATA_DIR / "index.csv"
    if index_path.is_file():
        with open(index_path, newline="") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            check(
                r["family"],
                int(r["n"]),
                int(r["k"]),
                int(r["chi_la"]),
                resolve_witness(r["witness"]),
            )
        print(f"Verified all {len(rows)} rows of index.csv")
    for spec in [("corrupt.csv", 3), ("control.csv", 4)]:
        try:
            check("P", 3, 1, spec[1], resolve_witness(spec[0]))
        except ValueError as e:
            print("Expected rejection:", e)
        else:
            raise RuntimeError("negative control accepted")


if __name__ == "__main__":
    audit()
