"""Rerun in an empty temporary child directory. No published numbers are overwritten.
Run python verify_run.py [--history [original.csv]]. Network only if --history without a path.
"""
import sys, csv, subprocess, tempfile, hashlib, shutil, pathlib
from pathlib import Path
import pandas as pd, numpy as np
BASE=Path(__file__).resolve().parent
M=BASE/'model'
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
for line in (M/'lock.txt').read_text(encoding='utf-8-sig').splitlines()[1:]:
    expected,n=line.split()
    assert hashfile(M/n)==expected,(n,'locked input differs')
print('6 stored inputs match their local digests.',flush=True)
def rerun(script,work,*args):
    proc=subprocess.run([sys.executable,str(work/script),*args],cwd=work,check=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='verify_',dir=BASE) as td:
        work=Path(td)
        for name in ['simulate.py','analyse.py','structure.py']:shutil.copyfile(M/name,work/name)
        for name in ['simulate.py','analyse.py','structure.py']:rerun(name,work)
        # Match generated JSON across Linux, macOS and Windows newline conventions.
        expected = (M/'parameters.json').read_text(encoding='utf-8')
        actual = (work/'parameters.json').read_text(encoding='utf-8')
        if actual != expected:
            raise ValueError('The generated parameter file differs from the reference.')
        for f in sorted(M.glob('*.csv')):
            orig=pd.read_csv(f);copy=pd.read_csv(work/f.name)
            pd.testing.assert_frame_equal(orig,copy,rtol=1e-8,atol=2e-8)
            print(f.name, len(copy),'rows', 'identical bytes' if hashfile(f)==hashfile(work/f.name) else 'within tolerance')
        if '--history' in sys.argv:
            j=sys.argv.index('--history')+1
            args=[str(Path(sys.argv[j]).resolve())] if len(sys.argv)>j else []
            shutil.copyfile(BASE/'history'/'reproduce.py',work/'reproduce.py')
            rerun('reproduce.py',work,*args)
            for file in ('table1_windows.csv','table2_risks.csv'):
                pd.testing.assert_frame_equal(pd.read_csv(BASE/'history'/file),pd.read_csv(work/file))
            print('Both historical tables verified.')
        else:print('Historical data not requested. Optional: python verify_run.py --history [original.csv]')
    print('Verification finished.')
