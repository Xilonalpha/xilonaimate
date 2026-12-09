"""Experimental cell search using shared exact pure-prefix constraints.

No output from a solver-only or incomplete search enters the ledger.
"""
import argparse
import csv
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_commute'))
from normalized_arrangement import Geometry
from cell_pilot import Z3
from profiles import pure_prefix


def pilot(graph,target,limit,use_profiles):
    solver=Z3(graph.names)
    clauses=pure_prefix(graph) if use_profiles else ''
    blocked=0
    failed_tests={}
    try:
        solver.add(graph.smt_base())
        if clauses:solver.add(clauses)
        while blocked<=limit:
            answer,point=solver.solve()
            if answer==-1:
                return dict(status='solver_unsat',blocked=blocked,failed_tests=failed_tests)
            if answer==0:
                return dict(status='unknown',blocked=blocked,failed_tests=failed_tests)
            area,record=graph.obstruction(point,target)
            if area is None:
                return dict(status='candidate',blocked=blocked,weight=record['weight'],
                            point=point,failed_tests=failed_tests)
            if blocked==limit:break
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
    args=parser.parse_args()
    if not args.ledger:
        known=Geometry([[0,0],[1,1]],[0,1])
        for method in (False,True):
            print(json.dumps({'test':'two_pure_one_rise','target':3,'prefix_profiles':method,
                              **pilot(known,3,args.limit,method)},sort_keys=True),flush=True)
        return
    rows=csv.DictReader(args.ledger.open())
    open0=(r for r in rows if r['statut']!='EXCLUS')
    for j,r in enumerate(open0):
        if j>=args.count:break
        e,b=r['id'].rsplit(':',1)
        E=json.loads(e)
        rises=[int(i in {int(b)+1,len(E)}) for i in range(1,len(E)+1)]
        print(json.dumps({'index':int(r['index']),'target':513,'prefix_profiles':True,
                          **pilot(Geometry(E,rises),513,args.limit,True)},sort_keys=True),flush=True)


if __name__=='__main__':
    main()
