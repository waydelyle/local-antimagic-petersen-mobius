import subprocess as sp, csv, os,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def run(t):
    kind,n,k=t
    p=f'{kind}{n}_{k}.csv'
    args=[kind,str(n),str(k)]
    a=sp.run(['./search',*args,'5000000','87'],capture_output=True,text=True)
    if a.returncode==0:
        Path(p).write_text(a.stdout)
        out=sp.check_output([sys.executable,'verify.py',*args,'3',p],text=True).strip()
    elif a.returncode==1:
        if Path(p).exists() and Path(p).stat().st_size==0: Path(p).unlink()
        out='UNKNOWN'
    else: raise RuntimeError(a.stderr)
    print(t,a.stderr.strip(),out,flush=True)
    return [*t,5000000,87,a.stderr.strip(),out]
if __name__=='__main__':
    jobs=[('M',n,0) for n in range(4,21,2)]+[('P',n,k) for n in range(3,17) if n!=4 for k in range(1,(n-1)//2+1)]
    with ThreadPoolExecutor(4) as pool,open('runs.csv','w') as f:
        w=csv.writer(f);w.writerow(['family','n','k','budget','seed','search','verification']);w.writerows(pool.map(run,jobs))
