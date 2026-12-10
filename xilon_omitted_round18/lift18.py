"""Insert a separated binary-copy factor at an isolated cut."""
def expand(g,j,a):
    n=len(g)
    if type(a) is not int or not 0<=a<n<11:return None
    if any(v<a for row in g[a:] for v in row):return None
    T=g[:a]+((a,a),)+tuple((p+1,q+1) for p,q in g[a:])
    return T,j+int(a<j)

def independent(g,j,cuts):
    if not isinstance(cuts,list) or not 1<=len(cuts)<=11-len(g):raise ValueError('bad insertion depth')
    for a in cuts:
        if type(a) is not int or not 0<=a<len(g)<11:raise ValueError('bad insertion cut')
        Q=[]
        for i,row in enumerate(g):
            if i==a:Q.append((a,a))
            if i<a:Q.append(row);continue
            if min(row)<a:raise ValueError('suffix reads an unscaled vertex')
            Q.append(tuple(x+1 for x in row))
        g=tuple(Q)
        if j>a:j+=1
    return g,j
