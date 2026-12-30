"""No CNF, solver or search imports. Cross-check both negative results directly."""
from itertools import product,combinations,permutations
from collections import Counter

def require(b):
    if not b: raise RuntimeError('unexpected case')
def partitions(n):
    edges=[]
    for i in range(n):
        edges.extend([(i,(i+1)%n),(i,i+n),(n+i,n+(i+2)%n)])
    nb=[{b if a==v else a for a,b in edges if v in (a,b)} for v in range(2*n)]
    # First two vertices are adjacent, so a unique renaming fixes 0,1.
    for suffix in product(range(3),repeat=2*n-2):
        c=(0,1)+suffix
        if any(c[a]==c[b] for a,b in edges):continue
        groups=sorted(({i for i in range(2*n) if c[i]==j} for j in range(3)),key=len)
        yield groups,nb

def structure():
    counts=Counter()
    for g,nb in partitions(6):
        require(list(map(len,g))==[4,4,4])
        counts[6]+=1
    require(18*19%4!=0)
    for (A,B,C),nb in partitions(5):
        require(list(map(len,(A,B,C)))==[3,3,4])
        pairs={v:frozenset(nb[v]&C) for v in A|B}
        require(set(pairs.values())==set(map(frozenset,combinations(C,2))))
        if not set.intersection(*(set(pairs[v]) for v in A)):A,B=B,A
        require(len(set.intersection(*(set(pairs[v]) for v in A)))==1)
        for v in A:
            require(len(nb[v]&B)==1)
            u,=nb[v]&B
            require(pairs[v]|pairs[u]==C)
        counts[5]+=1
    print('Unlabeled proper 3-partitions checked',dict(counts))

def exclude():
    # Full x range, both label complements. Group row configurations by the
    # unordered set of 4 labels, retaining every ordering for the column test.
    labels=set(range(1,16))
    matchings=cases=tests=0
    for r in combinations(range(1,16),3):
        if (120-sum(r))%4:continue
        x=(120-sum(r))//4
        if (240-4*x)%3:continue
        matchings+=1
        free=labels-set(r)
        for y in range(6,43):
            z=(240-4*x)//3-y
            if z==x or y==x or y==z or not (6<=z<=42):continue
            cases+=1
            rows=[]
            for i,w in enumerate(r,1):
                options=set()
                j,k=sorted({1,2,3}-{i})
                for a in free:
                    b=y-a-w
                    if b not in free or b==a:continue
                    for c in free-{a,b}:
                        d=z-c-w
                        if d not in free-{a,b,c}:continue
                        row=[a,0,0,0]
                        row[i],row[j],row[k]=b,c,d
                        options.add(tuple(row))
                rows.append(options)
            rows.sort(key=len)
            for p in rows[0]:
                for q in rows[1]:
                    if set(p)&set(q): continue
                    tests+=1
                    last=tuple(x-a-b for a,b in zip(p,q))
                    require(last not in rows[2] or set(last)!=free-set(p)-set(q))
    print('Petersen matching triples',matchings,'weight cases',cases,'disjoint row pairs',tests,'completions 0')
if __name__=='__main__':
    structure()
    exclude()
