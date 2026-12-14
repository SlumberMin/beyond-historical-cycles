"""Run from a clean extraction with 'python verify.py'. No network needed."""
import subprocess,csv,math,sys,hashlib,tempfile,os
from itertools import zip_longest
from pathlib import Path
home=Path(__file__).resolve().parent
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().lower()
def check(name):
    items=(home/name).read_text('utf-8-sig').strip().splitlines()
    for line in items:
        sha,f=line.split(None,1)
        if digest(home/f)!=sha.lower():
            raise ValueError(f'Changed file: {f}')
    print('SHA-256 OK',name,len(items),flush=True)
def compare(p,q):
    if digest(p)==digest(q):return 'exact'
    with p.open(encoding='utf-8-sig') as a,q.open(encoding='utf-8-sig') as b:
        for no,(old,new) in enumerate(zip_longest(csv.reader(a),csv.reader(b)),1):
            if old==new: continue
            if old is None or new is None or len(old)!=len(new):
                raise ValueError(f'{p.name}, row {no}, missing record')
            for i,(x,y) in enumerate(zip(old,new),1):
                if x==y: continue
                try:
                    match=math.isclose(float(x),float(y),abs_tol=2e-8,rel_tol=1e-9)
                except ValueError: match=False
                if not match:raise ValueError(f'{p.name}, row {no}, column {i}, {x} vs {y}')
    return 'numerical'
def run():
    check('lock.txt')
    check('manifest.sha256')
    print('Python',sys.version.split()[0],flush=True)
    only='--accounts' in sys.argv
    codes=['model.py','diagnostics.py','care.py']
    if not only:
        import numpy
        print('NumPy',numpy.__version__,flush=True)
        codes.append('bridge.py')
    with tempfile.TemporaryDirectory(prefix='recheck-',dir=home) as folder:
        tmp=Path(folder)
        for c in codes:
            print('Calculating',c,flush=True)
            r=subprocess.run([sys.executable,'-B',str(home/c),folder],cwd=home,
                stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',
                env={**os.environ,'PYTHONIOENCODING':'utf-8'})
            if r.returncode:
                print(r.stdout)
                raise RuntimeError(c)
        names=sorted(p.name for p in (home/'results').glob('*.csv') if not (only and p.name=='v1_bridge.csv'))
        if names!=sorted(p.name for p in tmp.glob('*.csv')):raise ValueError('File list differs')
        total=0
        for name in names:
            status=compare(home/'results'/name,tmp/name)
            with (tmp/name).open(encoding='utf-8-sig') as f:count=sum(1 for row in csv.reader(f))-1
            total+=count
            print(status,name,count)
        print('PASS',len(names),'tables,',total,'rows of output. This checks arithmetic and reproducibility, not the forecasts.')
if __name__=='__main__':run()
