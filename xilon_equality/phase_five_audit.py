"""Independent integer replay for the bounded search and the determinant bound."""
import itertools
from pathlib import Path
import sys
from replay import replay_chain

FILE = Path(__file__).with_name("phase_five_exact_certificate.txt")


def max_minor():
    def det(v):
        a,b,c,d,e,f,g,h,i=v
        return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
    return max(abs(det(v)) for v in itertools.product((-1,0,1), repeat=9))


def witness(x,y,z,H,g,p):
    vals, parents = [1], []
    def add(i,j):
        vals.append(vals[i]+vals[j])
        parents.append([i,j])
        return len(vals)-1
    def lift(gap):
        base=len(vals)-1
        for _ in range(gap):
            add(len(vals)-1,len(vals)-1)
        return add(base,len(vals)-1)
    lift(x); lift(y); r=lift(z)+H
    assert H>=0
    lift(H+g-p); a=lift(p)
    add(a,r)
    q=replay_chain(vals,parents)
    phases=[i+1-v.bit_length() for i,v in enumerate(vals)]
    assert (phases[a],phases[r],phases[-1],q["s"],q["f"])==(5,3,5,5,6)
    assert vals[a].bit_length()-vals[r].bit_length()==g
    return (vals[a],vals[r],vals[-1],vals[-1].bit_count())


def row(g,p,n):
    peak, count=0,0
    power=[1<<k for k in range(3*n+g+2)]
    top_mask=(1<<p)+1
    hi_mask=(1<<(g-p))+(1<<g)
    for x,y,z in itertools.combinations(range(1,n+1),3):
        if p in (x,y,z):
            continue
        P=(power[x]+1)*(power[y]+1)*(power[z]+1)
        top=power[x+y+z+g+1]
        L=P*top_mask
        V=P*hi_mask
        if V>=top:
            continue
        # Derive interval independently by exact integer division.
        # 2^H > L/(top-V) and 2^H <= L/(top-V-P) if latter is positive.
        start=(L//(top-V)).bit_length()
        stop=n+1 if top<=V+P else min(n+1,(L//(top-V-P)).bit_length())
        for H in itertools.chain(range(3-g,0),range(start,stop)):
            h=H+g-p
            if h<=0 or h in (p,x,y,z):
                continue
            A=(L<<(max(-H,0)))+(V<<max(H,0))
            B=A+(P<<max(H,0))
            G=x+y+z+g+max(H,0)
            if A.bit_length()!=G+1 or B.bit_length()!=G+2:
                assert H<0
                continue
            count+=1
            peak=max(peak,B.bit_count())
    return peak,count


def main():
    assert max_minor()==4
    example=witness(2,6,12,22,2,1)
    assert example==(33508927796175,5584820633600,39093748429775,28)
    wanted=set(map(int,sys.argv[1:])) or set(range(2,11))
    seen=set()
    for line in FILE.read_text().splitlines():
        g,p,peak,count,*sample=map(int,line.split())
        assert (g,p) not in seen and 0<=peak<=28
        seen.add((g,p))
        if g in wanted:
            assert row(g,p,16*(g+7))==(peak,count), (g,p)
            print(g,p,peak,count,flush=True)
    assert seen=={(g,p) for g in range(2,11) for p in range(1,g+1)}
    print("Minor bound 4 and labelled witness 28 verified",flush=True)


if __name__=="__main__":
    main()
