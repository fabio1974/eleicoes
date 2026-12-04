import sys,os,subprocess,concurrent.futures as cf,time
lst,out=sys.argv[1],sys.argv[2]
rows=[l.split() for l in open(lst) if l.strip()]
def get(r):
    ts,i,u=r; f=os.path.join(out,i+'.pdf')
    if os.path.exists(f) and os.path.getsize(f)>1000: return 'skip'
    for k in range(3):
        p=subprocess.run(['curl','-s','-L','-m','120','-o',f,'-w','%{http_code}',f'https://web.archive.org/web/{ts}id_/{u}'],capture_output=True,text=True)
        if p.stdout=='200' and os.path.getsize(f)>1000: time.sleep(4); return "ok"
        time.sleep(60)
    return 'fail '+p.stdout
with cf.ThreadPoolExecutor(1) as ex:
    res=list(ex.map(get,rows))
from collections import Counter; print(Counter(r.split()[0] for r in res))
