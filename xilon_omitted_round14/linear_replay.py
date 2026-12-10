import inspect
import replay_ten
from copy_live import physical_cut,physical_cycle
from mantissa_grid import empty,inferred

from transport_dbm import dbm_empty,dbm_cut

from ratio import ratio_empty,ratio_cut

from linear_box import check as linear_check

def activate_linear():
    ns=dict(vars(replay_ten),physical_cycle=physical_cycle,physical_cut=physical_cut,grid_empty=empty,grid_inferred=inferred,dbm_empty=dbm_empty,dbm_cut=dbm_cut,ratio_empty=ratio_empty,ratio_cut=ratio_cut,linear_check=linear_check)
    s=inspect.getsource(replay_ten.activate)
    hook="    exec(compile(text,"
    if s.count(hook)!=1:raise ValueError('wrong checker extension source')
    insert="""    text=text.replace("            elif typ==1:", "            elif typ==10:\\n                if not physical_cut(graph,lo,hi,high,i,z,k):raise ValueError('invalid physical copy cut')\\n            elif typ==11:\\n                if not grid_inferred(graph,j,lo,hi,high,i,z,k):raise ValueError('invalid mantissa cutoff')\\n            elif typ==12:\\n                if not dbm_cut(graph,j,lo,hi,high,i,z,k):raise ValueError('invalid transport difference cutoff')\\n            elif typ==13:\\n                if not ratio_cut(graph,j,lo,hi,high,i,z,k):raise ValueError('invalid ratio cutoff')\\n            elif typ==1:")
    text=text.replace("        elif tag=='diff-cycle':", "        elif tag=='physical-cycle':\\n            good=physical_cycle(graph,lo,hi)\\n        elif tag=='mantissa-empty':\\n            good=grid_empty(graph,j,lo,hi)\\n        elif tag=='transport-dbm-empty':\\n            good=dbm_empty(graph,j,lo,hi)\\n        elif tag=='ratio-empty':\\n            good=ratio_empty(graph,j,lo,hi)\\n        elif tag=='linear-box':\\n            good=linear_check(graph,j,lo,hi,leaf)\\n        elif tag=='diff-cycle':")
    ns.update(physical_cut=physical_cut,physical_cycle=physical_cycle,grid_empty=grid_empty,grid_inferred=grid_inferred,dbm_empty=dbm_empty,dbm_cut=dbm_cut,ratio_empty=ratio_empty,ratio_cut=ratio_cut,linear_check=linear_check)
"""
    exec(compile(s.replace(hook,insert+hook),'mantissa and copy geometry replay','exec'),ns)
    ns['activate']()
