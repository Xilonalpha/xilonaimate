"""Add the separated-prefix barrier before large exponent resource checks."""
import runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
output=Path(sys.argv[1])
base=(ROOT/'xilon_active_mosaic'/'reverse_search.py' if sys.argv[2:]==['reverse']
      else ROOT/'xilon_active_balanced'/'balanced_search.py')
runpy.run_path(str(base),run_name='__main__')
s=output.read_text()
a='   if(std::accumulate(lo.begin(),lo.end(),0)>1200)throw std::runtime_error("bit_resource");'
if s.count(a)!=1:raise ValueError('bad resource hook')
s=s.replace(a,'''   if(joint_search)for(int t=0;t<2;++t){
     int u=t==0?j:n;
     for(int r=u-1;r>=0&&a[r]==r&&b[r]==r;--r){
       int m=pol[r].size();
       if(*std::min_element(lo.begin()+r,lo.begin()+u)<m)continue;
       Z lhs=(Z(1)<<m)-1;
       int scale=m;
       for(int k=r;k<u;++k){
         int x=std::min(lo[k],m+8);
         lhs*=(Z(1)<<x)+1;scale+=x;
       }
       if(lhs<(Z(1)<<scale))
         return finish("[\\\"dyadic-barrier\\\","+std::to_string(t)+","+std::to_string(r)+"]");
     }
   }
'''+a)
output.write_text(s)
