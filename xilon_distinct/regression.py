"""Exact controls for exponent tails, collision identities and the 512 threshold."""
import json,re,subprocess,sys,tempfile
from pathlib import Path
from itertools import product
raw=json.load(open(sys.argv[1]))
E,b=raw['id'].rsplit(':',1)
n=int(raw['index']);E=json.loads(E);b=int(b)+1
a=[int(x,16) for x in raw['values']]
assert a[-1].bit_count()==512
assert all(x<y for x,y in zip(a,a[1:]))
assert sum(x.bit_length()==y.bit_length() for x,y in zip(a,a[1:]))==9
actual=' '.join(map(str,[n,b,*[x for edge in E for x in edge],*[2048]*11]))+'\n'
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    for name in ['chrono','dynamic','replay','replay_extra']:
        src=Path(name+'.cpp').read_text()
        # The project normally asks for 513 ones. On this test the
        # exact control must remain feasible for the threshold 512.
        src=re.sub(r'\b512\b','511',src)
        (p/'test.cpp').write_text(src)
        subprocess.run(['c++','-O3','-std=c++17',str(p/'test.cpp'),'-o',str(p/'test')]+(['-lgmpxx','-lgmp'] if name=='replay_extra' else []),check=True)
        for k in (6,8,10):
            out=subprocess.run([str(p/'test'),str(k)]+(['dynamic'] if name=='replay_extra' else []),input=actual,capture_output=True,text=True,check=True)
            assert out.stdout.strip()==('' if name in ('chrono','dynamic') else f'{n} 0 '+out.stdout.strip().split()[-1])
checks=0
for x,y,z in product(range(1,21),repeat=3):
    if x==y:assert ((1+(1<<x))*(1+(1<<y))).bit_count()<=3
    if 2*max(x,y,z)==x+y+z:assert ((1+(1<<x))*(1+(1<<y))*(1+(1<<z))).bit_count()<=7
    checks+=1
out={'control_bits':512,'control_additions':len(a)-1,'controls_checked':12,'exponent_triples_tested':checks}
print(json.dumps(out,indent=2))
