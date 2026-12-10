import json
from pathlib import Path
# Prefix convolution, exact carry recurrence. Unknown lower coefficients
# contribute an integer incoming carry t; at least t carries already occurred.
def certificate(K):
 D=1<<K; best=10**9; count=0; witness=None
 for a in range(D,3*D//2):
  for b in range(a,3*D//2):
   if (a+1)*(b+1)<=2*D*D: continue
   count+=1
   c=[sum(((a>>(K-i))&1)*((b>>(K-(h-i)))&1) for i in range(h+1)) for h in range(K+1)]
   p=sum(x<<(K-h) for h,x in enumerate(c))
   t=max(0,2*D-p); carry=t; loss=t
   for x in reversed(c):
    carry=(x+carry)//2; loss+=carry
   if loss<best: best=loss; witness=[a,b,t]
 return dict(depth=K,unordered_admissible=count,lower_bound=best,witness=witness)
r={'prefix_certificates':[certificate(k) for k in range(2,9)]}
a,b=11,47
r['equality']={'a':a,'b':b,'product':a*b,'loss':a.bit_count()*b.bit_count()-(a*b).bit_count()}
# Exact necessary prefix conditions, tested over all admissible pairs <=1024.
nums=[a for a in range(1,1025) if 2*a<3*(1<<(a.bit_length()-1))]
count=0
for a in nums:
 for b in nums:
  A=1<<(a.bit_length()-1); B=1<<(b.bit_length()-1)
  if a*b<2*A*B: continue
  count+=1
  assert 3*a>4*A and 3*b>4*B
  assert 8*a>=11*A or 8*b>=11*B
r['numeric_pairs_with_overflow']=count
print(json.dumps(r,indent=2));Path(__file__).with_name('results306.json').write_text(json.dumps(r,indent=2))
