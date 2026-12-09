"""Sharpness control: 512 bits with ten reduced additions and nine small steps."""
def control():
    chain=[1,2,3,6,9]
    parents=[(0,0),(1,0),(2,2),(3,2)]
    for degree in range(8):
        saved=len(chain)-1
        for _ in range(4<<degree):
            last=len(chain)-1
            chain.append(2*chain[-1]);parents.append((last,last))
        last=len(chain)-1
        chain.append(chain[-1]+chain[saved]);parents.append((last,saved))
    r=len(chain)-1
    assert all(0<=a<=i and 0<=b<=i and chain[i+1]==chain[a]+chain[b]>chain[i]
               for i,(a,b) in enumerate(parents))
    level=chain[-1].bit_length()-1
    reduced=sum(b!=2*a for a,b in zip(chain,chain[1:]))
    weight=chain[-1].bit_count()
    assert (r,level,r-level,reduced,weight)==(1032,1023,9,10,512)
    return dict(length=r,level=level,small=r-level,reduced=reduced,weight=weight)
if __name__=='__main__':
    print(control())
