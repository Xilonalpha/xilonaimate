"""Find strict separation forced by easy factor collisions."""
def factor_cap(terms,a,b,pattern,weight,limit):
    ax=1<<a; bx=1<<b; mask=ax|bx
    cofactor={x for x in terms if not (x&mask)}
    return (weight*len(cofactor)<=limit and
            {x|y for x in cofactor for y in pattern}==set(terms))

def make_guards(values,lower,rules,transfer,symmetry):
    p=values[-1];n=len(lower)
    lower=list(lower);rules={i:r for i,r in rules.items() if r}
    zero=[]
    for i in range(n):
        if lower[i]!=0:
            continue
        for k in range(n):
            if k!=i and factor_cap(p,i,k,[0,1<<i,1<<k],2,1<<(n-1)):
                # For g_i=0 the ternary contributes 2+x; the bound
                # is valid even if the remaining gap is also 0.
                zero.append([i,k]);lower[i]=1;break
    groups=symmetry(values,lower,rules,transfer)
    strict=[]
    for g in groups:
        for i,k in zip(g,g[1:]):
            if factor_cap(p,i,k,[0,1<<i,1<<k],2,1<<(n-1)):
                strict.append([i,k,'ternary'])
            elif factor_cap(p,i,k,[0,1<<i,1<<k,(1<<i)|(1<<k)],3,1<<(n-1)):
                strict.append([i,k,'product'])
    return lower,rules,groups,zero,strict
