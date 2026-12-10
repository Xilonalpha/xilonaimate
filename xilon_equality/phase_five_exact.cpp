// Reproducer for PHASE_FIVE_COMPRESSION.md. No floating-point arithmetic.
#include <gmpxx.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
using cpp_int = mpz_class;
int msb(const cpp_int& a) { return int(mpz_sizeinbase(a.get_mpz_t(),2))-1; }
int bits(const cpp_int& a) { return int(mpz_popcount(a.get_mpz_t())); }
// Largest H>=0 with 2^H*d <= l; -1 if no such H.
int last(const cpp_int& d, const cpp_int& l) {
    assert(d>0 && l>0);
    int h=int(msb(l))-int(msb(d));
    if (h<0) return -1;
    return h - ((d<<h)>l);
}
struct Row {
    int peak=0;
    std::uint64_t tested=0;
    std::array<int,4> sample={};
    void add(const cpp_int& b,int x,int y,int z,int h,int g) {
        assert(int(msb(b))==x+y+z+std::max(h,0)+g+1);
        ++tested;
        int w=bits(b);
        if(w>peak) {peak=w;sample={x,y,z,h};}
    }
};
int main(int argc,char** argv) {
    int bound=argc>1?std::atoi(argv[1]):272;
    int first_g=argc>2?std::atoi(argv[2]):2;
    int last_g=argc>2?first_g:10;
    assert(1<=bound && bound<=272 && 2<=first_g && first_g<=10);
    cpp_int two[3*272+13];
    for(unsigned i=0;i<sizeof(two)/sizeof(*two);i++) two[i]=cpp_int(1)<<i;
    for(int g=first_g;g<=last_g;g++) for(int p=1;p<=g;p++) {
        Row r;
        for(int x=1;x<=bound-2;x++) for(int y=x+1;y<=bound-1;y++) for(int z=y+1;z<=bound;z++) {
            if(p==x||p==y||p==z) continue;
            cpp_int P=((two[x]+1)*(two[y]+1))*(two[z]+1);
            cpp_int L=(P<<p)+P, V=(P<<(g-p))+(P<<g), U=V+P;
            cpp_int top=two[x+y+z+g+1], da=top-V, db=top-U;
            if(da<=0) continue;
            int lo=1+last(da,L), hi=db<=0?bound:std::min(bound,last(db,L));
            for(int H=lo;H<=hi;H++) {
                int h=H+g-p;
                if(h<=0||h==x||h==y||h==z||h==p) continue;
                cpp_int b=L+(U<<H);
                r.add(b,x,y,z,H,g);
            }
            // Negative H: normalize all operands by the additional shift -H.
            for(int H=3-g;H<0;H++) {
                int h=H+g-p;
                if(h<=0||h==x||h==y||h==z||h==p) continue;
                cpp_int low=L<<(-H);
                if(low>=da || (db>0 && low<db)) continue;
                cpp_int b=low+U;
                r.add(b,x,y,z,H,g);
            }
        }
        std::cout<<g<<' '<<p<<' '<<r.peak<<' '<<r.tested;
        for(int v:r.sample) std::cout<<' '<<v;
        std::cout<<std::endl;
    }
}
