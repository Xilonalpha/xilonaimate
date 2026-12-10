"""Combine independently rechecked early and terminal sorted-rise receipts."""
import hashlib
import json
from pathlib import Path
import sys
from sorted_rises import jobs,suffix
from layer import ROOT,inputs,tables,unpack
from model import chain

p=inputs()
p.add_argument('--early-check',type=Path,required=True)
p.add_argument('--terminal-check',type=Path,required=True)
p.add_argument('--early-proof',type=Path,required=True)
p.add_argument('--terminal-proof',type=Path,required=True)
p.add_argument('--terminal-gmp-proof',type=Path,required=True)
a=p.parse_args()
E=json.loads(a.early_check.read_text())
T=json.loads(a.terminal_check.read_text())
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
if (E['archive_sha256']!=digest(a.early_proof)
    or T['archive_sha256']!=digest(a.terminal_proof)
    or T['extra_sha256']!=digest(a.terminal_gmp_proof)):
    raise ValueError('verification receipts are for a different archive')
P=unpack(a.early_proof)
by={}
for r in P:
    if r['status']=='closed':
        by.setdefault(r['id'],set()).add(r['prefix'])
G,A,B,C,W=tables(a)
proven=[]; detail={}
for i in T['terminal_prefix_closed']:
    g,j=G[i];e=suffix(g,j)
    needed=set(range(e+1,11))
    if (not needed<=by.get(i,set())
        or E['closed_prefixes_per_case'].get(i)!=len(by[i])):continue
    values,_,rises,d=chain(g,j,W[i]['gaps'])
    proven.append(i)
    detail[i]=dict(first_rise=j,commuting_tail_size=len(g)-e,checked_second_rises=sorted(needed|{11}),
                   verified_example_weight=values[-1].bit_count(),upper_weight=512,
                   terminal_reopened_slices=T['covered'][i])
proof_ids=sorted(proven)
print(json.dumps(dict(source_independent_open=len(G),newly_proved_ids=proof_ids,remaining=len(G)-len(proof_ids),
    verified_details=detail,scope='eleven retained operations, prescribed registered first and second rises',
    early_check_sha256=digest(a.early_check),terminal_check_sha256=digest(a.terminal_check)),indent=2,sort_keys=True))
