"""Concatenate already replayed, disjoint complete-graph XZ batches."""
import argparse,json
from pathlib import Path
from mosaic import scope,checksum,digest,need,PREVIOUS
from phase_wave import records
def combine(batches,out):
    R=scope();seen=set();parts=[];M=None
    fields=('attempted','certified','base_pending','residual_pending','delta_nodes','closed_subtrees',
            'offset_events','multi_step_offset_events')
    for s in batches:
        a=json.loads(s.with_suffix('.receipt').read_bytes());z=s.read_bytes()
        S={i for i,_ in records(s)}
        need(digest(z)==a['delta_archive'] and S==set(a['new_ids']) and S<=R and not S&seen
             and a['attempted']==a['certified']==len(S) and a['residual_pending']==0
             and a['previous_receipt']==PREVIOUS,'invalid complete batch')
        seen|=S;parts.append(z)
        if M is None:
            M=dict(a)
        else:
            need(all(a[k]==M[k] for k in ('base_archive','parent_archive','schema')),'unequal inherited archives')
            for k in fields:M[k]+=a[k]
            M['phase_pair_leaves']=[x+y for x,y in zip(M['phase_pair_leaves'],a['phase_pair_leaves'])]
    need(M and seen,'no complete batch')
    data=b''.join(parts);out.write_bytes(data);L=R-seen
    M.update(new_ids=sorted(seen),new_ids_sha256=checksum(seen),remaining=len(L),remaining_ids=sorted(L),
             remaining_ids_sha256=checksum(L),delta_archive=digest(data))
    return M
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('batches',type=Path,nargs='+')
    p=a.parse_args();print(json.dumps(combine(p.batches,p.out),indent=2,sort_keys=True))
