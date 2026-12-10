"""Reconcile the pinned 73-case active snapshot with this verified wave."""
from collections import Counter
import json
from pathlib import Path
from family_wave import active_files
from priority_wave import need,digest,TARGETS

def checksum(ids):return digest(('\n'.join(sorted(ids))+'\n').encode())

def reconcile():
    path=Path(__file__).resolve().parent
    a=json.loads((path/'receipt.json').read_text())
    b=json.loads((path/'family-receipt.json').read_text())
    _,S,_=active_files()
    A=set(a['verified_ids']);B=set(b['verified_ids'])
    need(len(S)==73 and A==set(TARGETS) and len(A)==len(a['verified_ids'])
         and len(B)==len(b['verified_ids'])==b['certified'] and not A&B and (A|B)<=S,
         'wrong or overlapping verified active scopes')
    for i in A:need(a['partitions_by_id'][i]==a['exact_slices_by_id'][i],'incomplete priority scope')
    R=S-A-B
    return dict(schema='xilon.73.active-frontier-order-wave.v1',initial=len(S),certified=len(A|B),remaining=len(R),
                verified_ids=sorted(A|B),remaining_ids=sorted(R),source_ids_sha256=checksum(S),
                verified_ids_sha256=checksum(A|B),remaining_ids_sha256=checksum(R),
                historical_audit_remaining=0,omitted_inventory_separate=50772)
if __name__=='__main__':print(json.dumps(reconcile(),sort_keys=True,indent=2))
