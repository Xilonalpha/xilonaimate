"""Generate an alternating bounded search with the existing exact proof tags."""
import runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
output=Path(sys.argv[1])
runpy.run_path(str(ROOT/'xilon_active_phase_followup'/'ratio_search.py'),run_name='__main__')
src=output.read_text()
def replace(a,b):
    global src
    if src.count(a)!=1:raise ValueError(f'wrong generator anchor: {a}')
    src=src.replace(a,b)
replace(' std::string solve(I lo,I hi){',' std::string solve(I lo,I hi,int depth=0){')
replace('   std::string left=solve(lo,hl),right=solve(lr,hi);',
'''   std::string left,right;
   int full=budget;
   // At the first four levels alternate which child is visited first and
   // preserve a quarter of the remaining budget for the other child.
   if(joint_search && depth<4 && full-V>32)budget=V+3*(full-V)/4;
   if(depth%2==0){
     right=solve(lr,hi,depth+1);
     budget=full;
     left=solve(lo,hl,depth+1);
   } else{
     left=solve(lo,hl,depth+1);
     budget=full;
     right=solve(lr,hi,depth+1);
   }
''')
# The existing affine checker, not a new unverified bound, validates method 1.
a='       if(upper<=0)return finish("[\\\"phase-pair\\\","+std::to_string(t)+",0]");\n     }'
replace(a,a+'''
     if((t==1||t==2) && V%3==0 && (sum_pair_fixed(lo,hi)>0)
          && affine_chron(phase_pair[t],lo,hi))
       return finish("[\\\"phase-pair\\\","+std::to_string(t)+",1]");
''')
replace(' bool affine_chron(const std::vector<std::pair<int,int>>& Q,const I& lo,const I& hi){',
''' int sum_pair_fixed(const I& lo,const I& hi){
   int v=0;for(int i=0;i<n;++i)v+=lo[i]==hi[i];return v;
 }
 bool affine_chron(const std::vector<std::pair<int,int>>& Q,const I& lo,const I& hi){''')
output.write_text(src)
