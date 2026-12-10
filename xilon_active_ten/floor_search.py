"""Generate leaf-first enumeration of effective low dyadic levels, not exponents en masse."""
from pathlib import Path
import runpy,sys
ROOT=Path(__file__).resolve().parents[1]
p=Path(sys.argv[1])
runpy.run_path(str(ROOT/'xilon_active_balanced'/'paired_split.py'),run_name='__main__')
s=p.read_text()
a=s.index('   int best=-1; std::tuple<int,int,int,int> score;')
b=s.index('   I hl=hi,lr=lo;',a)
s=s[:a]+'''   int best=-1;
   std::tuple<int,int,int> score;
   for(int i=0;i<n;++i)if(hi[i]!=lo[i]){
     // Work on the most significant as-yet unsettled dyadic contribution.
     // Ties prefer smallest finite upper bound and the latest coordinate.
     auto r=std::make_tuple(lo[i],hi[i]<0?10000:hi[i],-i);
     if(best==-1||r<score){best=i;score=r;}
   }
   if(best<0)throw std::runtime_error("unknown_point");
   int delim=lo[best]; bool preferLeft=true;
'''+s[b:]
p.write_text(s)
