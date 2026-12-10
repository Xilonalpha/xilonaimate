"""Use geometric gap splits to reach unbounded-tail barriers earlier."""
import runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
output=Path(sys.argv[1])
sys.argv=[sys.argv[0],str(output),'reverse']
runpy.run_path(str(ROOT/'xilon_active_balanced'/'barrier_search.py'),run_name='__main__')
src=output.read_text()
a='   I hl=hi,lr=lo;hl[best]=delim;lr[best]=delim+1;'
if src.count(a)!=1:raise ValueError('wrong split hook')
src=src.replace(a,'''   // An exact integer partition with a larger unbounded-tail cut;
   // this influences only producer order, never proof acceptance.
   if(joint_search && hi[best]<0 && delim==lo[best] && V%3!=0)
     delim=lo[best]+std::max(3,lo[best]/2);
'''+a)
output.write_text(src)
