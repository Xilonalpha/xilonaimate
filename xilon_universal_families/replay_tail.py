"""Independently replay universal terminal bounds and the ledger relabellings."""
import argparse,csv,hashlib,json,sys
from pathlib import Path
from collections import Counter
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    spec=spec_from_file_location(name,ROOT/path)
    m=module_from_spec(spec);spec.loader.exec_module(m);return m
checker=module('two_check','xilon_two_rise/check.py')
inv=module('family_inventory','xilon_mass_sweep/inventory.py')
require=checker.require

def source_id(p):
    return json.dumps([[i,q] for i,q in enumerate(p)],separators=(',',':'))+':1'

def run(args):
    with args.ledger.open(newline='') as f:
        r=csv.DictReader(f);columns=r.fieldnames;original=list(r)
    prior_doc=json.loads(args.prior.read_text())
    current=set(prior_doc['ids'])
    preceding=set(prior_doc.get('previous_ids',[]))
    require(not (current&preceding),'prior replay contains duplicate IDs')
    prior=current|preceding
    ledger_hash=hashlib.sha256(args.ledger.read_bytes()).hexdigest()
    require(ledger_hash==prior_doc['source_ledger_sha256'],'ledger digest mismatch')
    idpool={r['id']:r for r in original if r['statut']!='EXCLUS'}
    require(prior<=idpool.keys() and len(idpool)==2448 and len(prior)==2448-prior_doc['remaining'],
            'unexpected opening ledger')
    checker.replay(checker.path_default(),11)
    proven=set();endpoints={};counts=Counter()
    for path in args.proofs:
        for record in checker.base.rows(path):
            if record['status']!='closed':continue
            p=tuple(record['parents'])
            require(p not in proven,'duplicate source proof')
            cnt=checker.verify(record,source_id(p),{},universal=True,proven_tails=proven,integer_endpoints=not args.fraction_endpoints)
            proven.add(p);counts.update(cnt)
            if len(p)==11:
                s,m=inv.families_source.signature(p)
                require(s not in endpoints,'duplicate terminal family')
                endpoints[s]=(p,m)
    covered={};byfamily=Counter()
    for ident,row in idpool.items():
        raw,tag=ident.rsplit(':',1)
        edges=json.loads(raw)
        if not (len(edges)==11 and all(max(pair)==i for i,pair in enumerate(edges))):continue
        p=tuple(min(pair) for pair in edges)
        sig,target_order=inv.families_source.signature(p)
        if sig not in endpoints:continue
        source,source_order=endpoints[sig]
        table=[None]*11
        for a,b in zip(source_order,target_order):table[a]=b
        inv.check_map(source,p,table)
        covered[ident]=dict(representative=source,mapping=table)
        byfamily[source]+=1
    new=set(covered)-prior
    if args.out_ledger:
        require(args.out_ledger.resolve()!=args.ledger.resolve(),'refusing to alter source ledger')
        with args.out_ledger.open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=columns);w.writeheader()
            for row in original:
                if row['id'] in new|prior:
                    row=dict(row)
                    row['statut']='EXCLUS'
                    reason='universal_pure_tail_v1' if row['id'] in new else 'two_rise_box_v1'
                    row['surse']=';'.join(y for y in (row['surse'],reason) if y)
                w.writerow(row)
    if args.transfers:
        args.transfers.write_text(json.dumps(covered,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps(dict(preceding_open=len(idpool)-len(prior),source_ledger_sha256=ledger_hash,
                          previous_ids=sorted(prior),new_exclusions=len(new),
                          remaining=len(idpool)-(len(prior)+len(new)),total_family_ids=len(covered),
                          former_conditional_reproved=sum(idpool[k]['statut']=='EXCLUS_CU_CLIFT' for k in new),
                          families=[dict(parents=p,ids=b) for p,b in sorted(byfamily.items())],
                          source_proofs=len(proven),nodes=dict(counts),ids=sorted(new)),sort_keys=True))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,required=True)
    a.add_argument('--out-ledger',type=Path)
    a.add_argument('--transfers',type=Path)
    a.add_argument('--fraction-endpoints',action='store_true')
    a.add_argument('proofs',nargs='+',type=Path)
    run(a.parse_args())
