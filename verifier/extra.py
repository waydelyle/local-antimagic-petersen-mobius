from run import ThreadPoolExecutor,csv,sp,Path,sys
def attempt(t):
    f,n,k=t
    args=[f,str(n),str(k)]
    p=f'{f}{n}_{k}.csv'
    a=sp.run(['./search',*args,'120000000','117'],capture_output=True,text=True)
    if a.returncode==0:
        Path(p).write_text(a.stdout)
        out=sp.check_output([sys.executable,'verify.py',*args,'3',p],text=True).strip()
    elif a.returncode==1:out='UNKNOWN'
    else: raise RuntimeError(a.stderr)
    print(t,a.stderr.strip(),out,flush=True)
    return [*args,120000000,117,a.stderr.strip(),out]
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool,open('extra.csv','w') as f:
        w=csv.writer(f);w.writerow(['family','n','k','budget','seed','search','verification'])
        w.writerows(pool.map(attempt,[('P',11,k) for k in (2,3,4,5)]+[('P',12,k) for k in (2,4,5)]+[('M',14,0),('M',16,0)]))
