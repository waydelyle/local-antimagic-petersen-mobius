"""Build a single symmetry-reduced Petersen CNF and optionally produce a DRAT proof."""
from itertools import combinations
from pathlib import Path
import sys

clauses = []
labels = range(1, 16)


def one(options):
    clauses.append(options)
    for a, b in combinations(options, 2):
        clauses.append([-a, -b])


def lit(i, l):
    return 15 * i + l


for i in range(15):
    one([lit(i, l) for l in labels])
for l in labels:
    one([lit(i, l) for i in range(15)])

# The matching occupies positions 12, 13, 14 in increasing label order.
for i in [12, 13]:
    for a in labels:
        for b in range(1, a):
            clauses.append([-lit(i, a), -lit(i + 1, b)])


def exact(selector, i, j, k, s):
    for a in labels:
        for b in labels:
            if a == b:
                continue
            c = s - a - b
            clause = [-selector, -lit(i, a), -lit(j, b)]
            if c in labels and c != a and c != b:
                clause.append(lit(k, c))
            clauses.append(clause)


one([226, 227])
last = 227
for X, x in [(226, 21), (227, 24)]:
    exact(X, 12, 13, 14, 120 - 4 * x)
    for j in range(4):
        exact(X, j, 4 + j, 8 + j, x)
    choices = []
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

out_path = Path("petersen.cnf")
if "--out" in sys.argv:
    out_path = Path(sys.argv[sys.argv.index("--out") + 1])

with open(out_path, "w") as f:
    print("p cnf", last, len(clauses), file=f)
    for c in clauses:
        print(*c, 0, file=f)
print("variables", last, "clauses", len(clauses), flush=True)

if "--prove" in sys.argv:
    from pysat.solvers import Cadical195

    with Cadical195(bootstrap_with=clauses, with_proof=True) as s:
        if s.solve():
            sys.exit("SAT " + str(s.get_model()))
        proof = s.get_proof()
        drat_path = out_path.with_suffix(".drat")
        drat_path.write_text("\n".join(proof) + "\n")
        print("UNSAT", len(proof), "proof lines")
