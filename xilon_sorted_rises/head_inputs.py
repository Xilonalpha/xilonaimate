"""Generate one GMP producer job for each sorted-tail first rise."""
import sys
from sorted_rises import jobs,domain
from layer import inputs
a=inputs()
a.add_argument('--length',type=int)
p=a.parse_args()
for i,g,j,end,k,s in jobs(p):
    G=g[:k]; D=domain(G,j,end)
    print(k,j,end,*[a for a,b in G],*[b for a,b in G],len(D),*(v for c,b in D for v in (*c,b)))
