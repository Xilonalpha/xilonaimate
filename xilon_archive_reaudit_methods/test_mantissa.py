from random import Random
from fractions import Fraction
from mantissa_quotient import cap,checked_cap

def main():
 rr=Random(258424);checked=0; domhits=0
 for sample in range(16000):
  A=[1]; blocks=[]; graph=[]; rises=[]
  for i in range(11):
   B=[A[-1]]; d=rr.randrange(5)
   for _ in range(d):B.append(B[-1]*2)
   blocks.append(B)
   peak=B[-1]
   O=[(k,w) for k,b in enumerate(blocks) for w in b if w>peak//2 or k==i]
   Q=[(k,w) for k,b in enumerate(blocks) for w in b]
   cand=[]
   for p,a in O:
    for q,b in Q:
     if a>=b and peak<a+b<2*peak:cand.append((p,a,q,b))
   if not cand:break
   p,a,q,b=rr.choice(cand); val=a+b
   A.append(val); graph.append((p,q))
   if val.bit_length()>peak.bit_length():
    rises.append(i+1)
   if len(rises)==2:
    lim=checked_cap(tuple(graph),rises[0]); assert lim==cap(tuple(graph),rises[0])
    assert lim>=val.bit_count(),(graph,rises,lim,val)
    checked+=1
    break
 print('two-rise chain checks',checked)

if __name__=='__main__':main()
