"""Look ahead at how many gap bounds a split propagates."""
import runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];output=Path(sys.argv[1])
sys.argv=[sys.argv[0],str(output)]
runpy.run_path(str(ROOT/'xilon_active_balanced'/'paired_split.py'),run_name='__main__')
s=output.read_text();q='   I hl=hi,lr=lo;hl[best]=delim;lr[best]=delim+1;'
if s.count(q)!=1:raise ValueError('bad split hook')
s=s.replace(q,'''   if(joint_search && V%4==0){
     int win=-1,cut=-1,gain=-1;
     for(int i=0;i<n;++i)if(hi[i]!=lo[i]){
       int s=hi[i]<0?lo[i]+6:lo[i]+(hi[i]-lo[i])/2;
       if(hi[i]>=0&&s>=hi[i])continue;
       int dl=0,dr=0;
       for(int k=0;k<n;++k)if(k!=i){
         if(dist[i][k]!=INF)dr+=std::min(16,std::max(0,s+1-dist[i][k]-lo[k]));
         if(dist[k][i]!=INF){
           int t=s+dist[k][i];
           if(hi[k]<0)dl+=8;
           else dl+=std::min(16,std::max(0,hi[k]-t));
         }
       }
       int strength=std::min(dl,dr)+std::max(dl,dr)/3;
       if(strength>gain){gain=strength;win=i;cut=s;}
     }
     if(gain>0){best=win;delim=cut;}
   }
'''+q)
output.write_text(s)
