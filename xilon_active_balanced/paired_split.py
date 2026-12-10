"""Prefer an integer split whose child has a signed phase contradiction."""
import runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
output=Path(sys.argv[1])
sys.argv=[sys.argv[0],str(output),'reverse']
runpy.run_path(str(ROOT/'xilon_active_balanced'/'barrier_search.py'),run_name='__main__')
src=output.read_text()
a='   I hl=hi,lr=lo;hl[best]=delim;lr[best]=delim+1;'
if src.count(a)!=1:raise ValueError('wrong split hook')
src=src.replace(a,'''   bool preferLeft=false;
   if(joint_search && V%5==1){
     int win=-1,cut=-1,rank=0;
     for(int i=0;i<n;++i)if(hi[i]!=lo[i]){
       int E=hi[i]<0?lo[i]+8:hi[i],M=lo[i]+(E-lo[i])/2;
       for(int s:{lo[i],M})if(hi[i]<0||s<hi[i]){
         auto impossible=[&](bool right){
           I L=lo,H=hi;
           for(int v=0;v<n;++v){
             if(right && dist[i][v]!=INF)L[v]=std::max(L[v],s+1-dist[i][v]);
             if(!right && dist[v][i]!=INF)
               H[v]=H[v]<0?s+dist[v][i]:std::min(H[v],s+dist[v][i]);
             if((hi[v]>=0&&L[v]>hi[v]) || (!right&&dist[v][i]!=INF&&H[v]<L[v]))return true;
           }
           for(int t:{2,1}){
             I P,C;int scale=0;
             for(auto [m,c]:phase_pair[t]){
               int g=0;bool finite=true;const I& box=c>0?L:H;
               for(int e=m;e;e&=e-1){int v=box[bit(e)];if(v<0){finite=false;break;}g+=v;}
               if(finite){P.push_back(g);C.push_back(c);scale=std::max(scale,g);}
             }
             if(scale>1200)continue;
             Z upper=0;for(size_t k=0;k<P.size();++k)upper+=Z(C[k])<<(scale-P[k]);
             if(upper<=0)return true;
           }
           return false;
         };
         int l=impossible(false),r=impossible(true);
         int hits=l+r;
         if(hits>rank){rank=hits;win=i;cut=s;preferLeft=l&&!r;}
       }
     }
     if(win>=0){best=win;delim=cut;}
   }
'''+a)
a='   std::string right=solve(lr,hi),left=solve(lo,hl);'
if src.count(a)!=1:raise ValueError('wrong visit order hook')
src=src.replace(a,'''   std::string left,right;
   if(preferLeft){left=solve(lo,hl);right=solve(lr,hi);}
   else{right=solve(lr,hi);left=solve(lo,hl);}
''')
output.write_text(src)
