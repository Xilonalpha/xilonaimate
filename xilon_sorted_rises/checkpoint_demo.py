"""Integration test: resume a real slice, then require strict closure."""
from pathlib import Path
import json
import subprocess
from checkpoint import flat_box, graft
from mass import ROOT, head_line, inputs, read_records, tasks
from check_head import check

p=inputs()
p.add_argument('--binary',type=Path,required=True)
a=p.parse_args()
archive=ROOT/'xilon_sorted_rises'/'mass_data'/'continued'/'wave3.xz'
ref=next(q for q in read_records(archive) if q['prefix']==11 and q['bin']==[1,0])
a.only=[ref['id']]
a.coarse=False
_,g,j,s,R=next(t for t in tasks(a) if t[0][1:]==(ref['prefix'],tuple(ref['bin'])))
base=head_line(g,j,s,R).strip()
def produce(K,box):
    call=[str(a.binary),str(K),'0','checkpoint']
    data=base+' '+flat_box(*box)+'\n'
    return json.loads(subprocess.run(call,input=data,text=True,check=True,capture_output=True).stdout)

part=produce(100,((0,)*len(g),(None,)*len(g)))
leaves={}
counts=check(g,j,s,part['proof'],raw=R,frontier=leaves)
if part['status']!='partial' or not leaves or sum(counts.values())!=part['nodes']:
    raise ValueError('expected a real, validated continuation')
size=part['nodes']
for path,box in leaves.items():
    child=produce(2000,box)
    if child['status']!='closed':raise ValueError('continuation did not close')
    graft(part['proof'],path,child['proof'])
    size+=child['nodes']-1
output=check(g,j,s,part['proof'],raw=R)
if sum(output.values())!=size:raise ValueError('invalid strict closure size')
print(json.dumps(dict(pending_before=len(leaves),strict_final=dict(output),strict_nodes=size),sort_keys=True))
