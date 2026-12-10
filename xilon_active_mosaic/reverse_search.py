"""Generate a complementary search order, preserving the certified split geometry."""
import runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
output=Path(sys.argv[1])
runpy.run_path(str(ROOT/'xilon_active_phase_followup'/'ratio_search.py'),run_name='__main__')
s=output.read_text()
a='   std::string left=solve(lo,hl),right=solve(lr,hi);'
if s.count(a)!=1:raise ValueError('wrong split anchor')
s=s.replace(a,'   std::string right=solve(lr,hi),left=solve(lo,hl);')
output.write_text(s)
