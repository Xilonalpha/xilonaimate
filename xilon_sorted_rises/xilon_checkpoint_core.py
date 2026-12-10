"""A pending leaf can be replaced only while retaining its bound trace."""
def graft(proof,path,replacement):
    here=proof
    for bit in path:
        if bit not in (0,1) or here[1][0]!='split':raise ValueError('not a split path')
        here=here[1][3+bit]
    if here[1]!='pending':raise ValueError('not an open leaf')
    here[0].extend(replacement[0])
    here[1]=replacement[1]
    return proof


def flat_box(lo,hi):
    return ' '.join(map(str, (*lo,*(x if x is not None else -1 for x in hi))))
