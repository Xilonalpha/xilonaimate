"""Generate opt-in joint phase search producer, leaving the frozen engine intact."""
from hashlib import sha256
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
raw=(ROOT/'xilon_sorted_rises/head.cpp').read_bytes()
if sha256(raw).hexdigest()!='9af01a2fd4f7f2f36d45592e9c8504c714327e5f8435dbe87fd4efb030f711c9':
    raise ValueError('wrong frozen producer')
src=raw.decode()
def replace(a,b):
    global src
    if src.count(a)!=1: raise ValueError(f'wrong engine anchor: {a}')
    src=src.replace(a,b)
replace(' bool checkpoint=false,',' bool joint_search=false;\n bool checkpoint=false,')
replace('   if(offset_mode)for(int i=0;i<n&&!again;++i)if(hi[i]!=lo[i]){',
'''   // Exact monotone search for the strongest coordinate cutoff implied by
   // a phase and difference paths. Infinities are never used as cutoffs.
   auto phase_bad=[&](int i,int endpoint,int t){
     auto [k,B,want]=phases[t];
     I pt=want?lo:hi;
     int scale=0;
     for(int v=0;v<n;++v){
       int d=want?dist[i][v]:dist[v][i];
       if(d!=INF){
         if(want)pt[v]=std::max(pt[v],endpoint-d);
         else if(pt[v]<0||pt[v]>endpoint+d)pt[v]=endpoint+d;
       }
       if(want?(hi[v]>=0&&pt[v]>hi[v]):(pt[v]>=0?pt[v]<lo[v]:(d!=INF)))return true;
       if(pt[v]>=0)scale+=pt[v];
     }
     if(scale>1200)return false; // no proof inferred beyond arithmetic budget
     auto [den,V]=evaluate(pt,k);
     return want?V[k]<B*den:V[k]>=B*den;
   };
   auto strengthen=[&](int i,int z,bool upper,int t){
     if(!joint_search)return z;
     if(upper){
       int l=lo[i], r=z;
       while(l<r){int m=l+(r-l)/2;if(phase_bad(i,m+1,t))r=m;else l=m+1;}
       return r;
     }
     // Exponential bracketing stays small when the coordinate is unbounded.
     int limit=hi[i]<0?std::max(z,lo[i]+32):hi[i];
     int l=z, r=std::min(limit,z+1), step=1;
     while(r>l&&phase_bad(i,r-1,t)){
       l=r;step*=2;r=std::min(limit,r+step);
     }
     while(l+1<r){int m=l+(r-l)/2;if(phase_bad(i,m-1,t))l=m;else r=m;}
     return l;
   };
   if(offset_mode)for(int i=0;i<n&&!again;++i)if(hi[i]!=lo[i]){''')
replace('again=set(i,lo[i]+int(!want),want,8,t);','again=set(i,strengthen(i,lo[i]+int(!want),want,t),want,8,t);')
replace('   I hl=hi,lr=lo;hl[best]=delim;lr[best]=delim+1;',
'''   if(joint_search && V%3==0){
     // Look ahead at both children. Any predicted contradiction still has
     // to be generated and independently checked as an ordinary leaf.
     int win=-1,cut=-1;std::tuple<int,int,int,int> merit{0,0,0,0};
     for(int i=0;i<n;++i)if(hi[i]!=lo[i]){
       int high=hi[i]<0?lo[i]+12:hi[i],mid=lo[i]+(high-lo[i])/2;
       for(int s:{lo[i],mid})if(hi[i]<0||s<hi[i]){
         int left=0,right=0,shift=0;
         for(int t=0;t<int(phases.size());++t){
           auto [k,B,want]=phases[t];
           if(want)right+=phase_bad(i,s+1,t);
           else left+=phase_bad(i,s,t);
         }
         if(!left&&!right)continue;
         for(int v=0;v<n;++v)if(v!=i&&dist[i][v]!=INF)
           shift+=std::max(0,s+1-dist[i][v]-lo[v]);
         auto score=std::make_tuple(int(left>0)+int(right>0),left+right,shift,-i);
         if(score>merit){merit=score;win=i;cut=s;}
       }
     }
     if(win>=0){best=win;delim=cut;}
   }
   I hl=hi,lr=lo;hl[best]=delim;lr[best]=delim+1;''')
replace(' z.signed_core=argc>3&&std::string(argv[3])=="rise-core-affine";',
''' z.joint_search=argc>3&&std::string(argv[3])=="rise-core-phase";
 z.signed_core=argc>3&&std::string(argv[3])=="rise-core-affine";''')
replace(' z.core_mode=z.signed_core||',' z.core_mode=z.joint_search||z.signed_core||')
Path(sys.argv[1]).write_text(src)
