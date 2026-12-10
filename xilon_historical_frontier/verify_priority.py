"""Independently replay only the two complete priority cases."""
import argparse,json
from pathlib import Path
from frontier_wave import scope,jobs,replay_pack,need,id_digest

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);a=p.parse_args()
    S=scope()
    J={(i,c,k):(g,j,D) for i,c,k,g,j,D in jobs(S) if len(S[i]['open_cells'])==1}
    known,C,pending,H=replay_pack(a.archive,S,J)
    need(known.keys()==J.keys() and all(known.values()) and not pending,'priority proof incomplete')
    ids={S[i]['id'] for i,c,k in known}
    return dict(schema='xilon.18.frontier.priority.v1',certified=len(ids),initial=len(S),remaining=len(S)-len(ids),
                archive_sha256=H,new_ids_sha256=id_digest(ids),
                remaining_ids_sha256=id_digest({r['id'] for r in S}-ids),nodes=sum(C.values()),tasks=len(J))
if __name__=='__main__':print(json.dumps(main(),indent=2,sort_keys=True))
