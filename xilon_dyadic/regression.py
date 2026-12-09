"""Generate exact chains as positive controls, independently of both relaxations."""
from collections import Counter
import json, random, subprocess, sys
from pathlib import Path
rng=random.Random(74103)
records=[]
for _ in range(5000):
    a=[1]; steps=[]; used=[]
    for i in range(1,12):
        # Include compressed shifts beyond a K=6 or K=10 window.
        d=rng.choice([1,1,1,2,2,3,4,8,13,22])
        used.extend((i-1,a[-1]<<j) for j in range(d+1))
        top=used[-1][1]
        p,q=rng.choice(used),used[-1]
        if p==q:p=(i-1,top//2)
        v=p[1]+q[1]
        a.append(v);steps.append([p[0],q[0]])
    rises=[i for i in range(1,12) if a[i].bit_length()>max(v.bit_length() for j,v in used if j==i-1)]
    if len(rises)==2 and rises[-1]==11:
        records.append((steps,rises[0],a[-1].bit_count()))
with open(sys.argv[1]) as f:
    control=json.load(f)
a=list(map(lambda x:int(x,16),control['values']))
assert sum(q.bit_length()==p.bit_length() for p,q in zip(a,a[1:]))==9
assert a[-1].bit_count()==512
raw,b=control['id'].rsplit(':',1)
records.append((json.loads(raw),int(b)+1,512))
inp=''.join(' '.join(map(str,[i,b,*[x for edge in E for x in edge],*[2048]*11]))+'\n'
            for i,(E,b,_) in enumerate(records))
for k in (6,10):
    res=subprocess.run(['./verify',str(k)], input=inp,capture_output=True,text=True,check=True)
    rows=[list(map(int,l.split())) for l in res.stdout.splitlines()]
    assert len(rows)==len(records)
    for (i,w),(_,_,v) in zip(rows,records):assert w>=v,(i,w,v)
# Exhaustive proof regression: of all pairs of concrete integers within
# the cube, no projection rejects the actual carry across the window.
checks=0
for k in range(2,7):
    S=1<<k
    for p in range(1,193):
        x=p*S>>(p.bit_length())
        for q in range(p,193):
            z=q*S>>(q.bit_length())
            level=(p+q).bit_length()
            e=level-p.bit_length(); d=level-q.bit_length()
            A=x>>min(e,k);B=z>>d
            assert d<=1
            X,Y=p.bit_count(),q.bit_count()
            def interval(n,h,g):
                lo=(n%(1<<g))*(S>>g)
                unit=(S>>g) if h>n.bit_count() else 0
                return lo,lo+unit,bool(unit)
            lx,ux,ox=interval(x,X,min(e,k))
            if e>=k:lx=0
            lz,uz,oz=interval(z,Y,d)
            n=((p+q)*S)>>level
            t=n-A-B
            assert t in (0,1)
            assert lx+lz<S if not t else ux+uz>S or ux+uz==S and not (ox or oz)
            actual=X+Y-(p+q).bit_count()
            assert actual>=A.bit_count()+B.bit_count()+2*t-n.bit_count()
            if d:assert actual>=e-d+1
            checks+=1
out={'concrete_chains':len(records),'control_weight':512,'integer_pair_checks':checks}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n')
print(out)
