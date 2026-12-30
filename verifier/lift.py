"""Connected cyclic odd lifts of cubic local antimagic labelings (extending Baca et al. 2021, Theorem 11)."""
import csv
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
BASE_DIR = REPO_ROOT / "witnesses" if (REPO_ROOT / "witnesses").is_dir() else Path(".")
LIFT_DIR = BASE_DIR / "lifts" if (BASE_DIR / "lifts").is_dir() else Path(".")
DATA_DIR = REPO_ROOT / "data" if (REPO_ROOT / "data").is_dir() else Path(".")


def lift(f, n, k, t, K, base_dir=None):
    if t < 3 or t % 2 == 0:
        raise ValueError("odd t >= 3")
    h = (t - 1) // 2
    N = n * t
    M = f == "M"
    if M:
        if k or K:
            raise ValueError("ladder parameters")
    elif f != "P" or not (0 < 2 * K < N and K % n in (k, n - k)):
        raise ValueError("invalid P projection")
    simple = M or K == 1
    if not simple and not (math.gcd(n, t) == 1 and K % t in (1, t - 1)):
        raise ValueError("need CRT conditions")
    src_dir = Path(base_dir) if base_dir is not None else BASE_DIR
    with open(src_dir / f"{f}{n}_{k}.csv", newline="") as s:
        src = {(int(r["u"]), int(r["v"])): int(r["label"]) for r in csv.DictReader(s)}

    def project(v):
        return v % (2 * n) if M else (v // N) * n + v % n

    def phi(i):
        if not simple:
            return i
        q, r = divmod(i, n)
        d = 1 if n % 2 else 2
        return d * q + min(r, n + d - r)

    def delta(i):
        return h * phi(i) % t - h

    def edge(a, b, shift):
        u, v = sorted((project(a), project(b)))
        assert abs(shift) <= h
        return (*sorted((a, b)), t * src[u, v] - h + shift)

    for i in range(N):
        yield edge(i, i + 1 if M else (i + 1) % N, delta(i))
        if M:
            yield edge(i + N, (i + N + 1) % (2 * N), delta(i + N))
        else:
            yield edge(i + N, (i + K) % N + N, delta(i if K % t == 1 else i - 1))
        yield edge(i, i + N, -delta(i - 1) - delta(i))


def save(f, n, k, t, K, out_dir=None, base_dir=None):
    name = f"lift_{f}{n * t}_{K}_from_{n}_{k}.csv"
    target_dir = Path(out_dir) if out_dir is not None else LIFT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    with open(target_dir / name, "w", newline="") as s:
        w = csv.writer(s, lineterminator="\n")
        w.writerow(["u", "v", "label"])
        w.writerows(lift(f, n, k, t, K, base_dir=base_dir))
    return name


def suite(base_dir=None):
    src_dir = Path(base_dir) if base_dir is not None else BASE_DIR
    for n in [4, 6, 8, 10, 14, 16]:
        for t in [3, 5, 9, 15]:
            yield "M", n, 0, t, 0
    for p in sorted(src_dir.glob("P[0-9]*_*.csv")):
        n, k = map(int, p.stem[1:].split("_"))
        for t in [3, 5, 7, 9, 15]:
            for K in range(1, (n * t - 1) // 2 + 1):
                if K % n in (k, n - k) and (K == 1 or (math.gcd(n, t) == 1 and K % t in (1, t - 1))):
                    yield "P", n, k, t, K


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(save(sys.argv[1], *map(int, sys.argv[2:])))
    else:
        with open(DATA_DIR / "lifts.csv", "w", newline="") as s:
            w = csv.writer(s)
            w.writerow(["family", "base_n", "base_k", "factor", "K", "witness"])
            for arg in suite():
                w.writerow([*arg, save(*arg)])
