"""Combine certified interior rewrites with affine copy geometry."""
from hybrid_order import domain as hybrid,blocks
from reverse_order import reverse_domain
from sum_copy19 import project

def domain(g,j,orientation,checker=False):
    if orientation not in ('forward','reverse'):raise ValueError('bad hybrid orientation')
    T,P=blocks(g,j,checker)
    H=hybrid(g,j,checker) if orientation=='forward' else reverse_domain(g,j,checker)
    # The disjoint trinomial canonicalizations push all literal doublings
    # to their first operation; their second block is a certified zero.
    return project(g,j,checker,base=H,fixed_zero=(i+1 for i in T))
