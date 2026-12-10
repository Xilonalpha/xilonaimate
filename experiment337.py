import json
from pathlib import Path
from collections import Counter
p=Path(__file__).parent
src=(p/'experiment318.py').read_text()
# Preserve original enumeration, insert independent necessary constraints.
insert='''
            stats['tested']+=1
            base=[]
            for i in range(11):
                delta=flags[i]
                base.extend([(2*i,2*i+1,0),(2*i+2,2*i+1,delta),(2*i+1,2*i+2,-delta)])
            for i,(j,k) in enumerate(e,1):
                # Maximum local loss from weighted global budget.
                cap=c[i-1]+slack//M[i]
                if flags[i-1]:
                    for a in (j,k):
                        base.extend([(2*a,2*i,-1),(2*i,2*a+1,cap)])
                elif cap==0:
                    # At least one operand must reach the result level.
                    # Later source has maximal available level.
                    base.append((2*i,2*max(j,k)+1,0))
            d=[0]*23
            for iteration in range(23):
                changed=False
                for x,y,z in base:
                    if d[x]>d[y]+z:d[x]=d[y]+z;changed=True
                if not changed:break
            else:
                stats['excluded']+=1
                stats['fully_fixed_excluded']+=int(all(m>slack for m in M[1:]))
                rejected.append({'edges':e,'b':b,'slack':slack})
'''
src=src.replace('old=[0]*10;', 'stats=Counter(); rejected=[]\nold=[0]*10;',1).replace('            if all(m>slack for m in M[1:]):',insert+'            if all(m>slack for m in M[1:]):',1)
src=src[:src.index('r=dict(graphs=')]+'''r=dict(stats=dict(stats), rejected=rejected, reference=sum(improved))
Path(__file__).with_name('results337.json').write_text(json.dumps(r,indent=2));print(r['stats'],r['reference'])
'''
exec(compile(src,__file__,'exec'))
