from run import run,ThreadPoolExecutor,csv
from pathlib import Path
import subprocess as sp,sys

def deeper(t):
    n,k=t
    args=['P',str(n),str(k)]
    p=f'P{n}_{k}.csv'
    a=sp.run(['./search',*args,'250000000','971'],capture_output=True,text=True)
    if a.returncode==0:
        Path(p).write_text(a.stdout)
        out=sp.check_output([sys.executable,'verify.py',*args,'3',p],text=True).strip()
    elif a.returncode==1: out='UNKNOWN'
    else: raise RuntimeError(a.stderr)
    print(t,a.stderr.strip(),out,flush=True)
    return [*args,250000000,971,a.stderr.strip(),out]
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,open('extended.csv','w') as f:
        w=csv.writer(f);w.writerow(['family','n','k','budget','seed','search','verification'])
        w.writerows(pool.map(deeper,[(9,2),(9,4),(10,2),(10,4)]))
