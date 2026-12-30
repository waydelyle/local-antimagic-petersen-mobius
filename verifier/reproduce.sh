#!/bin/sh
# End-to-end clean reproduction in a fresh temporary directory.
# Leaves repository artifacts intact and compares regenerated outputs byte-for-byte.
set -eu
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
echo "Reproduction directory $work"

cp "$REPO_ROOT"/verifier/*.py "$REPO_ROOT"/verifier/*.cpp "$REPO_ROOT"/verifier/control.csv "$REPO_ROOT"/verifier/corrupt.csv "$work/"
cp "$REPO_ROOT"/certificates/drat-trim.c "$REPO_ROOT"/certificates/petersen.drat "$work/"

cd "$work"
c++ -O3 -std=c++20 search.cpp -o search
c++ -O3 -std=c++20 small.cpp -o small
cc -O3 drat-trim.c -o drat-trim

python3 verify.py P 3 1 3 control.csv
if python3 verify.py P 3 1 3 corrupt.csv; then exit 1; fi
for n in 4 5 6; do ./small "$n" 4 > "small_${n}_4.csv"; done
if ./small 5 3; then exit 1; fi

python3 run.py
python3 extended.py
python3 extra.py
python3 lift.py
python3 audit.py > verification.txt
python3 lower_audit.py
python3 mutations.py
python3 petersen_sat.py

cmp petersen.cnf "$REPO_ROOT/certificates/petersen.cnf"
./drat-trim petersen.cnf petersen.drat > drat.log
grep 's VERIFIED' drat.log

for file in runs.csv extended.csv extra.csv lifts.csv; do
    cmp "$file" "$REPO_ROOT/data/$file"
done
for file in P*.csv M*.csv small_*.csv; do
    cmp "$file" "$REPO_ROOT/witnesses/$file"
done
for file in lift_*.csv; do
    cmp "$file" "$REPO_ROOT/witnesses/lifts/$file"
done
echo "Identical witnesses, run tables, verification and CNF"
