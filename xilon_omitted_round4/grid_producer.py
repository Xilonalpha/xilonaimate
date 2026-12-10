"""Insert conservative integer mantissa propagation in the GMP producer."""
import argparse
from pathlib import Path
CXX=r'''
   if(joint_search){
    using I64=long long; using I128=__int128;
    const int bits_grid=40, clip=bits_grid+6;
    const I64 unit=1LL<<bits_grid, limit=16*unit;
    auto lev=[&](int v){return int(v>=j)+int(v>=n);};
    auto fl=[&](I64 x,int k)->I64{return k<0||k>clip?0:x>>k;};
    auto ce=[&](I64 x,int k)->I64{return k>clip?int(x>0):(x+((1LL<<k)-1))>>k;};
    auto lg=[](I64 a,I64 b){
     int t=__builtin_clzll(b)-__builtin_clzll(a);
     return t-int(t>=0?(I128(a)<(I128(b)<<t)):((I128(a)<<-t)<I128(b)));
    };
    I64 A[12],B[12];
    for(int v=0;v<=n;++v){A[v]=unit<<lev(v);B[v]=v?(unit<<(lev(v)+1)):unit;}
    auto bad=[&](){
     for(int v=0;v<=n;++v)if(A[v]>B[v]||(v&&A[v-1]>=B[v]))return true;
     return false;
    };
    for(int pass=0;pass<2;++pass){
     for(int v=1;v<=n;++v)A[v]=std::max(A[v],A[v-1]);
     for(int v=n-1;v>=0;--v)B[v]=std::min(B[v],B[v+1]);
     int w[12]={1};
     for(int i=0;i<n;++i){
      int p=a[i],q=b[i],v=i+1,x=lev(v),y=lev(q)-lo[i];
      w[v]=std::min(w[p]+w[q]-(std::max(lev(p),y)<x?x-std::min(lev(p),y):0),1<<(v-int(v>=j)));
      if(w[v]<=0)return finish("\"mantissa-empty\"");
      A[v]=std::max(A[v],A[p]+fl(A[q],hi[i]));
      I64 z=unit<<(x+1);
      B[v]=std::min({B[v],B[p]+ce(B[q],lo[i]),z-(w[v]>clip?0:z>>w[v])});
     }
     if(bad())return finish("\"mantissa-empty\"");
     for(int i=n-1;i>=0;--i){
      int p=a[i],q=b[i],v=i+1,l=lo[i],h=hi[i];
      if(p==q){
       if(l<=clip)A[p]=std::max(A[p],I64((I128(A[v])<<l)/((1LL<<l)+1)));
       if(h<0||h>clip)B[p]=std::min(B[p],B[v]);
       else{
        I64 d=(1LL<<h)+1;
        B[p]=std::min(B[p],I64(((I128(B[v])<<h)+d-1)/d));
       }
      } else {
       A[p]=std::max(A[p],A[v]-ce(B[q],l));B[p]=std::min(B[p],B[v]-fl(A[q],h));
       I64 x=A[v]-B[p],y=B[v]-A[p];
       if(y<=0)return finish("\"mantissa-empty\"");
       if(x>0)A[q]=std::max(A[q],I64(std::min(I128(limit),I128(x)<<std::min(l,clip))));
       if(h>=0&&h<=clip)B[q]=I64(std::min(I128(B[q]),I128(y)<<h));
      }
      if(A[p]>B[p]||A[q]>B[q])return finish("\"mantissa-empty\"");
     }
     if(bad())return finish("\"mantissa-empty\"");
    }
    bool changed=false;
    for(int i=0;i<n;++i){
     int p=a[i],q=b[i],v=i+1;
     I64 x=A[v]-B[p],y=B[v]-A[p],z=A[v-1]-B[p];
     if(y<=0)return finish("\"mantissa-empty\"");
     int h=1000000;
     if(x>0)h=lg(B[q],x);
     if(z>0)h=std::min(h,-1-lg(z,B[q]));
     if(h<1000000)changed|=set(i,h,true,11,0);
     changed|=set(i,std::max(0,-lg(y,A[q])),false,11,0);
    }
    if(changed)continue;
   }
'''
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('source',type=Path);a.add_argument('output',type=Path);o=a.parse_args()
    raw=o.source.read_text();h='   bool again=false;'
    if raw.count(h)!=1:raise ValueError('producer anchor changed')
    o.output.write_text(raw.replace(h,CXX+h))
