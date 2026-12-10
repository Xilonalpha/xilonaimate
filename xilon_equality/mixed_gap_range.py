"""Exact symbolic gap witnesses and labelled chain replay."""
import argparse
import json
from cut_inputs import check_first
from mixed_phase import lift
from replay import require


def parameters(t,g,d):
    require(type(t) is int and t>=4,"need t>=4")
    m=1<<(t-2)
    require(type(g) is int and 0<=g<m,"gap outside construction")
    if g==0:
        require(d==1,"zero-gap witness here is for deficit one")
        return dict(t=t,g=g,d=d,mode="even_grid",k=4*m-3)
    require(type(d) is int and 0<=d<=g,"deficit outside construction")
    h=m+d if d else m+g+1
    return dict(t=t,g=g,d=d,mode="four_blocks",h=h,k=h+m+g)


def chain(t,g,d):
    v=parameters(t,g,d)
    a,p=[1],[]
    if g==0:
        for i in range(t-1):
            lift(a,p,1<<(i+1))
    else:
        for i in range(t-2):
            lift(a,p,1<<i)
        lift(a,p,v["h"])
    old=lift(a,p,v["k"])
    r=old+v["k"]-g
    p.append([r,len(a)-1]); a.append(a[r]+a[-1])
    z=check_first(a,p)
    require(z["operand_phases"]==[t,t-1] and z["deficit"]==d,
            "wrong phases or weight in gap witness")
    require(a[-2].bit_length()-a[r].bit_length()==g,
            "wrong leading gap in witness")
    return dict(parameters=v,certificate=z)


def test():
    checked=[]
    for t in range(4,10):
        m=1<<(t-2)
        D=(1<<m)-1
        n=0
        for g in range(1,m):
            for d in range(g+1):
                v=parameters(t,g,d)
                h,k=v["h"],v["k"]
                U=D*((1<<h)+1)
                A=U*((1<<k)+1); R=U<<(k-g); B=A+R
                require(A.bit_count()==4*m and R.bit_count()==2*m,
                        "unexpected block collision")
                require(A.bit_length()-R.bit_length()==g and
                        B.bit_length()==A.bit_length()+1 and
                        B.bit_count()==4*m-d,
                        "direct arithmetic disagrees")
                n+=1
        checked.append([t,n])
    rows=[]
    for t in range(4,8):
        m=1<<(t-2)
        rows.extend(chain(t,g,1) for g in range(m))
        rows.extend(chain(t,m-1,d) for d in (0,m-1))
    return dict(arithmetic_grid=checked,explicit_certificates=rows,
                symbolic_t100=[parameters(100,0,1),parameters(100,(1<<98)-1,1)])

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--test",action="store_true",required=True)
    cli.parse_args()
    print(json.dumps(test(),sort_keys=True,indent=2))
