"""Find compressed carry certificates via disjoint bands of possible bit positions."""
from collections import defaultdict, Counter

def band_witness(coeff,lo,hi,scale,need,width=12):
    buckets=defaultdict(Counter)
    unbounded=sum(1<<i for i,v in enumerate(hi) if v is None)
    for mask,c in coeff.items():
        tail=mask & unbounded
        finite=[i for i in range(len(lo)) if (mask^tail)>>i&1]
        dlo=sum(lo[i] for i in finite)
        dhi=sum(hi[i] for i in finite)
        while c:
            bit=c&-c;c-=bit
            exponent=bit.bit_length()-1-scale
            buckets[tail][(exponent-dhi,exponent-dlo)]+=1
    total=0; proofs=[]
    for tail,counts in buckets.items():
        if sum(counts.values())<=1:continue
        support=sorted({i for a,b in counts for i in (a,b)})
        end_at=defaultdict(list)
        for (a,b),c in counts.items():
            end_at[b].append((a,c))
        opt={}; best=(0,[])
        for right in support:
            if right not in end_at:
                opt[right]=best
                continue
            ordinals=[z for z in support if right-width<=z<=right]
            # One selected interval may include only tokens whose entire
            # possible position interval lies inside it.
            for left in ordinals:
                t=v=0
                for z in ordinals:
                    if z<left:continue
                    c=sum(c for a,c in end_at[z] if a>=left)
                    t+=c;v+=c<<(z-left)
                loss=t-(v+1).bit_length()+1
                if loss<=0:continue
                previous=next((opt[z] for z in reversed(support) if z<left), (0,[]))
                score=previous[0]+loss
                if score>best[0]: best=score,previous[1]+[[tail,left,right]]
            opt[right]=best
        total+=best[0]
        proofs.extend(best[1])
        if total>=need:return ('bands',proofs)
    if not proofs:
        return None
    # After premerging within each certified band, upper-bound the
    # remaining tokens, padding each component to its safe weight cap.
    # A second leading-bit transport bound now cannot count the same
    # internal merges twice.
    optimistic=Counter()
    for tail,counts in buckets.items():
        tail_lo=sum(lo[i] for i in range(len(lo)) if tail>>i&1)
        available=counts.copy()
        for signature,left,right in proofs:
            if signature!=tail:continue
            val=0
            for (a,b),m in list(available.items()):
                if left<=a and b<=right:
                    val+=m<<(b-left)
                    del available[(a,b)]
            cap=(val+1).bit_length()-1
            ceiling=left+val.bit_length()-1-tail_lo
            for k in range(cap):
                optimistic[ceiling-k]+=1
        for (_,b),m in available.items():
            optimistic[b-tail_lo]+=m
    todo=need-total
    floor=min(0,min(optimistic))
    reach=0
    for level,m in sorted(optimistic.items(),reverse=True):
        count=min(todo,m)
        reach+=count<<(level-floor)
        todo-=count
        if todo==0:break
    return ('band-transport',proofs) if reach<(2<<-floor) else None
