"""Experimental cell blocking using libz3; keep outputs out of the verified tally."""
import argparse
import ctypes
import ctypes.util
import csv
import json
from pathlib import Path
from arrangement import Geometry
from normalized_arrangement import Geometry as NormalizedGeometry


class Z3:
    def __init__(self,names):
        lib=ctypes.util.find_library('z3')
        if not lib:
            raise RuntimeError('libz3 is unavailable')
        self.lib=ctypes.CDLL(lib)
        self.names=names
        P,I,S,B=ctypes.c_void_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_bool
        def api(name,ret,*args):
            f=getattr(self.lib,'Z3_'+name)
            f.restype=ret; f.argtypes=args
            setattr(self,name,f)
        api('mk_config',P)
        api('del_config',None,P)
        api('mk_context',P,P)
        api('del_context',None,P)
        api('mk_solver',P,P)
        api('solver_inc_ref',None,P,P)
        api('solver_dec_ref',None,P,P)
        api('solver_from_string',None,P,P,S)
        api('solver_check',I,P,P)
        api('solver_get_model',P,P,P)
        api('model_inc_ref',None,P,P)
        api('model_dec_ref',None,P,P)
        api('mk_string_symbol',P,P,S)
        api('mk_int_sort',P,P)
        api('mk_const',P,P,P,P)
        api('model_eval',B,P,P,P,B,ctypes.POINTER(P))
        api('get_numeral_string',S,P,P)
        api('mk_params',P,P)
        api('params_inc_ref',None,P,P)
        api('params_dec_ref',None,P,P)
        api('params_set_uint',None,P,P,P,ctypes.c_uint)
        api('solver_set_params',None,P,P,P)
        cfg=self.mk_config()
        self.ctx=self.mk_context(cfg)
        self.del_config(cfg)
        self.solver=self.mk_solver(self.ctx)
        self.solver_inc_ref(self.ctx,self.solver)
        settings=self.mk_params(self.ctx)
        self.params_inc_ref(self.ctx,settings)
        self.params_set_uint(self.ctx,settings,self.mk_string_symbol(self.ctx,b'timeout'),500)
        self.solver_set_params(self.ctx,self.solver,settings)
        self.params_dec_ref(self.ctx,settings)
        sort=self.mk_int_sort(self.ctx)
        self.ast=[self.mk_const(self.ctx,self.mk_string_symbol(self.ctx,n.encode()),sort) for n in names]

    def close(self):
        self.solver_dec_ref(self.ctx,self.solver)
        self.del_context(self.ctx)

    def add(self,text):
        self.solver_from_string(self.ctx,self.solver,text.encode())

    def solve(self):
        ans=self.solver_check(self.ctx,self.solver)
        if ans!=1:
            return ans,None
        m=self.solver_get_model(self.ctx,self.solver)
        self.model_inc_ref(self.ctx,m)
        try:
            values=[]
            for var in self.ast:
                value=ctypes.c_void_p()
                if not self.model_eval(self.ctx,m,var,True,ctypes.byref(value)):
                    raise RuntimeError('model extraction failed')
                values.append(int(self.get_numeral_string(self.ctx,value)))
            return 1,values
        finally:
            self.model_dec_ref(self.ctx,m)


def pilot(graph,target,limit):
    solver=Z3(graph.names)
    blocked=0
    failed_tests={}
    try:
        solver.add(graph.smt_base())
        while blocked<=limit:
            answer,point=solver.solve()
            if answer==-1:
                return dict(status='solver_unsat',blocked=blocked,failed_tests=failed_tests)
            if answer==0:
                return dict(status='unknown',blocked=blocked,failed_tests=failed_tests)
            area,record=graph.obstruction(point,target)
            if area is None:
                # The exact block test admits this model as a candidate.
                return dict(status='candidate',blocked=blocked,weight=record['weight'],point=point,failed_tests=failed_tests)
            if blocked==limit:
                break
            key=record['name']
            failed_tests[key]=1+failed_tests.get(key,0)
            solver.add(graph.smt_block(area))
            blocked+=1
        return dict(status='case_budget',blocked=blocked,failed_tests=failed_tests)
    finally:
        solver.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ledger',type=Path)
    parser.add_argument('--limit',type=int,default=200)
    parser.add_argument('--count',type=int,default=1)
    parser.add_argument('--normalized',action='store_true')
    args=parser.parse_args()
    gclass=NormalizedGeometry if args.normalized else Geometry
    if not args.ledger:
        known=gclass([[0,0],[1,1]],[0,1])
        print(json.dumps({'test':'two_pure_one_rise','target':3,**pilot(known,3,args.limit)},sort_keys=True))
        return
    rows=csv.DictReader(args.ledger.open())
    open0=(r for r in rows if r['statut']!='EXCLUS')
    for j,r in enumerate(open0):
        if j>=args.count:break
        e,b=r['id'].rsplit(':',1)
        E=json.loads(e)
        rises=[int(i in {int(b)+1,len(E)}) for i in range(1,len(E)+1)]
        print(json.dumps({'index':int(r['index']),'target':513,**pilot(gclass(E,rises),513,args.limit)},sort_keys=True))


if __name__=='__main__':
    main()
