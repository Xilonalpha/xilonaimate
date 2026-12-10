"""Generate and independently validate XILONAI run-growth certificates.

Only adjacent literal doublings are removed by 'retained'. All quantities
controlling proof decisions are integers.
"""
import argparse,json,math
from pathlib import Path

def fib(n):
    a,b=0,1
    for _ in range(n):a,b=b,a+b
    return a

def table(n):
    rows=[{1:(2,3)}]
    for _ in range(1,n):
        new={}
        for j,(a,b) in rows[-1].items():
            for k,c in ((j,(b,a+b)),(j+1,(b,b+1))):
                z=new.get(k,(0,0));new[k]=(max(z[0],c[0]),max(z[1],c[1]))
        rows.append(new)
    return [[list(r[k]) for k in sorted(r)] for r in rows]

def coefficient_cap(m,k):
    def least(B):
        q,t=divmod(B,m)
        return ((m+t)<<q)-m
    B=0
    while least(B+1)<=1<<k:B+=1
    return B

def greedy_partitions(n,m=1):
    if n==0:yield ()
    for k in range(m,n+1):
        for p in greedy_partitions(n-k,k):yield k,*p

def generate():
    dp=table(29)
    one=[];two=[];greedy=[]
    for f in range(12,30):
        L=[j for j,(_,b) in enumerate(dp[f-1],1) if b>=1<<(f-8)]
        J=[j for j,(_,b) in enumerate(dp[f-2],1) if 3*b>=1<<(f-7)]
        one.append([f,max(L,default=0),max(L,default=-1)+1,f+1])
        two.append([f,max(J,default=0),2*coefficient_cap(max(J)+1,f-1) if J else 0])
        p=[math.prod(fib(k+3) for k in z) for z in greedy_partitions(f)
           if f+len(z)-math.prod(fib(k+3) for k in z).bit_length()+1==9]
        greedy.append([f,len(p),max((x.bit_count() for x in p),default=0)])
    def dev(i):
        def G(k):return 1 if k==-2 else 2*fib(k+3)
        a,b=G(i-1),max(G(i-1)+G(i-3),2*G(i-2))
        for _ in range(29-i):a,b=b,a+b
        return b
    return dict(schema='xilon.retained-runs.exact.v1',growth_table=dp,one_run=one,
                one_singleton_run=two,greedy_multiplicative_runs=greedy,
                first_deviation_bounds=[dev(i) for i in range(1,30)])

def check(z):
    if z['schema']!='xilon.retained-runs.exact.v1':raise ValueError('bad schema')
    F=[0,1]
    for i in range(2,34):F.append(F[i-1]+F[i-2])
    if not F[33]<1<<22:raise ValueError('f=30 not excluded')
    for a in range(1,30):
        for b in range(1,31-a):
            if 2*F[a+b+3]-F[a+3]*F[b+3]!=F[a]*F[b]:raise ValueError('merge identity check')
    C=max(F[3+a]*F[32-a] for a in range(1,29))
    if C>=1<<22:raise ValueError('f=29 split possible')
    deviations=[]
    for i in range(1,30):
        v=2*F[i+2];u=2*F[i] if i>1 else 1
        limit=max(v+u,4*F[i+1])
        t=29-i
        deviations.append(F[t+1]*limit+F[t]*v)
    if deviations!=z['first_deviation_bounds'] or max(deviations)>=1<<22:raise ValueError('greedy uniqueness fails')
    if sum(map(int,bin(F[32])[2:]))!=9:raise ValueError('wrong Fibonacci endpoint weight')
    D=z['growth_table']
    if len(D)!=29 or D[0]!=[[2,3]]:raise ValueError('invalid initial envelope')
    for k in range(2,30):
        A=D[k-2];B=D[k-1]
        if len(B)!=k:raise ValueError('incomplete injection count domain')
        for j in range(k):
            if j<k-1:
                a,b=A[j]
                if B[j][0]<b or B[j][1]<a+b:raise ValueError('ordinary operation not covered')
            if j:
                b=A[j-1][1]
                if B[j][0]<b or B[j][1]<b+1:raise ValueError('injection not covered')
    one=[];two=[]
    for f in range(12,30):
        A=[j for j,(_,b) in enumerate(D[f-1],1) if b>=1<<(f-8)]
        one.append([f,max(A,default=0),max(A,default=-1)+1,f+1])
        B=[j for j,(_,b) in enumerate(D[f-2],1) if 3*b>=1<<(f-7)]
        d=0
        if B:
            m=max(B)+1
            while True:
                k,r=divmod(d+1,m)
                if (m-r)*((1<<k)-1)+r*((1<<(k+1))-1)>1<<(f-1):break
                d+=1
        two.append([f,max(B,default=0),2*d])
    if one!=z['one_run'] or two!=z['one_singleton_run']:raise ValueError('wrong certified run caps')
    # Enumerate unordered run choices via a separate count-vector recursion.
    G=[]
    for f in range(12,30):
        scores=[]
        def pick(left,k,r,m):
            if not left:
                if f+r-m.bit_length()+1==9:scores.append(m.bit_count())
                return
            if k>left:return
            for c in range(left//k+1):pick(left-c*k,k+1,r+c,m*F[k+3]**c)
        pick(f,1,0,1);G.append([f,len(scores),max(scores,default=0)])
    if G!=z['greedy_multiplicative_runs']:raise ValueError('wrong multiplicative rows')
    return dict(schema=z['schema'],nonshortest_f29_endpoint=F[32],unrestricted_f_upper=29,
                shortest_with_nine_f_upper=28,max_greedy_run_weight=max(x[2] for x in G),
                max_one_run_weight=max(m*b for _,_,m,b in one),
                max_two_runs_one_singleton_weight=max(x[2] for x in two),
                consecutive_runs_tested=[12,29],general_reduction_to_11=False,
                f29_first_deviation_max=max(deviations),f29_multiple_runs_numerator_max=C)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--check',type=Path);o=a.parse_args()
    print(json.dumps(check(json.loads(o.check.read_bytes())) if o.check else generate(),indent=2,sort_keys=True))
