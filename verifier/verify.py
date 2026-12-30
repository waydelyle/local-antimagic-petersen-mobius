"""Usage: python3 verify.py P 5 2 3 P5_2.csv (M uses k=0). Independent of search."""
import csv, sys
from itertools import combinations
from collections import Counter

def check(kind,n,k,count,path):
    if not ((kind=='P' and n>=3 and 0<2*k<n) or (kind=='M' and n>=2 and k==0)):
        raise ValueError('invalid parameters')
    def adjacent(i,j):
        d=j-i
        if kind=='M':
            return d in (1,n,2*n-1)
        if i<n<=j:
            return d==n
        step=1 if j<n else k
        return d in (step,n-step)
    expected={(i,j) for i,j in combinations(range(2*n),2) if adjacent(i,j)}
    if len(expected)!=3*n: raise ValueError('bad graph')
    pairs={}
    with open(path,newline='') as f:
        reader=csv.reader(f,strict=True)
        if next(reader,None)!=['u','v','label']: raise ValueError('header')
        for row in reader:
            if not all(x.isascii() and x.isdecimal() and str(int(x))==x for x in row):
                raise ValueError('integer format')
            i,j,w=map(int,row)
            if i>=j or (i,j) in pairs: raise ValueError('edge order or duplicate')
            pairs[i,j]=w
    if pairs.keys()!=expected: raise ValueError('edge mismatch')
    if sorted(pairs.values())!=list(range(1,3*n+1)): raise ValueError('permutation')
    sums=[]
    for v in range(2*n):
        incident=[a for e,a in pairs.items() if v in e]
        if len(incident)!=3: raise ValueError('degree')
        sums.append(sum(incident))
    if sum(sums)!=3*n*(3*n+1): raise ValueError('checksum')
    for i,j in sorted(expected):
        if sums[i]==sums[j]: raise ValueError(f'adjacent tie {i},{j} at {sums[i]}')
    hist=dict(sorted(Counter(sums).items()))
    if len(hist)!=count: raise ValueError(f'weight count {len(hist)}')
    print(f'PASS {kind}({n},{k}) V={2*n} E={len(pairs)} ties=0 weights={hist}')
    return sums
if __name__=='__main__':
    try:
        kind,n,k,count,path=sys.argv[1:]
        check(kind,int(n),int(k),int(count),path)
    except (ValueError,OSError,csv.Error) as e: sys.exit('REJECT '+str(e))
