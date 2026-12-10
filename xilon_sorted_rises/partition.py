"""Balanced exact integer partition of the sorted crossing at prefix ten."""
import itertools
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
from sorted_rises import jobs,domain
from check_head import check
from layer import inputs,unpack
from engine import normalize,propose,farkas_ok


def parts(graph,j,start,k,refined=()):
    G=graph[:k]; n=len(G)
    if k not in (10,11):
        yield (),G,domain(G,j,start)
        return
    r,= (i for i,(p,q) in enumerate(G) if p!=i)
    # Each coordinate covers [0,+infinity) without overlap: the
    # last interval is never truncated to an artificial cutoff.
    for u,v in itertools.product(range(5),repeat=2):
        box=(u,v)
        R=domain(G,j,start)
        for t,x in zip((r,r+1),box):
            R.append((tuple(-int(i==t) for i in range(n)),-x))
            if x<4:R.append((tuple(int(i==t) for i in range(n)),x))
        if box not in refined:
            yield box,G,R
        else:
            if G[:2]!=((0,0),(1,1)):raise ValueError('head split assumes two pure positive gaps')
            for a,b in itertools.product(range(1,5),repeat=2):
                new=R[:]
                for t,x in enumerate((a,b)):
                    new.append((tuple(-int(i==t) for i in range(n)),-x))
                    if x<4:new.append((tuple(int(i==t) for i in range(n)),x))
                yield (*box,a,b),G,new


def run(a):
    rows={}
    if a.archive:
        for x in unpack(a.archive):
            q=x['id'],x['prefix'],tuple(x['bin'])
            if q in rows:raise ValueError('duplicate partition')
            rows[q]=x
    T=Counter();need=Counter(); verified=Counter();stats=Counter(); D=Counter(); W=Counter()
    for i,graph,j,start,k,seed in jobs(a):
        refined={q[2][:2] for q in rows if q[:2]==(i,k) and len(q[2])==4} if a.archive else set(map(tuple,a.refine or ([(4,0)] if a.refine_heavy else []))) if k==11 else set()
        for b,G,R in parts(graph,j,start,k,refined):
            q=i,k,b
            need[k]+=1
            D[i,k]+=1
            if a.archive:
                x=rows.pop(q,None)
                if x is None:
                    T['missing']+=1
                    continue
                tag=x['status']; T[tag]+=1
                if tag=='linear':
                    if not farkas_ok(normalize(R),k,x['multipliers']):
                        raise ValueError('invalid conic closure')
                    verified[k]+=1
                    W[i,k]+=1
                elif tag=='closed':
                    z=check(G,j,start,x['proof'],raw=R)
                    if sum(z.values())!=x['nodes']:
                        raise ValueError('bad proof size')
                    stats.update(z);verified[k]+=1;W[i,k]+=1
                continue
            if (a.refine_heavy or a.refine) and (k!=11 or len(b)!=4):continue
            if a.bin_index is not None:
                if not b:continue
                idx=5*b[0]+b[1] if len(b)==2 else 4*(b[2]-1)+(b[3]-1)
                if idx%a.shards!=a.bin_index:continue
            if a.binary:
                Z=normalize(R)
                hint=propose(Z,k,True)
                if hint and hint[0]=='farkas':out=dict(status='linear',multipliers=hint[1])
                else:
                    d=' '.join(map(str,(k,j,start,*[p for p,q in G],*[q for p,q in G],
                                        len(R),*(x for c,b0 in R for x in (*c,b0)))))+'\n'
                    s=subprocess.run([str(a.binary),str(a.nodes)],input=d,text=True,check=True,capture_output=True)
                    out=json.loads(s.stdout)
                out.update(id=i,prefix=k,bin=b)
                print(json.dumps(out,separators=(',',':')),flush=True)
    if a.archive:
        if rows:raise ValueError('certificate outside selected partitions')
        identifiers=sorted({i for i,k in D})
        by={i:sorted(k for j,k in D if i==j and D[i,k]==W[i,k]) for i in identifiers}
        completed=[] if a.length else [i for i in identifiers if len(by[i])==sum(j==i for j,k in D)]
        print(json.dumps(dict(complete_cases=completed,per_case_complete_prefixes=by,
            prefix_counts=dict(need),verified_counts=dict(verified),
            complete_prefixes=sorted(i for i,v in need.items() if v==verified[i]),
            status_counts=dict(T),proof_stats=dict(stats),
            archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest()),indent=2,sort_keys=True))


if __name__=='__main__':
    a=inputs()
    a.add_argument('--binary',type=Path)
    a.add_argument('--bin-index',type=int)
    a.add_argument('--shards',type=int,default=5)
    a.add_argument('--nodes',type=int,default=1000000)
    a.add_argument('--length',type=int)
    a.add_argument('--refine-heavy',action='store_true')
    a.add_argument('--refine',action='append',nargs=2,type=int)
    run(a.parse_args())
