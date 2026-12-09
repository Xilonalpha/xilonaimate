"""Both implementations independently scan the remaining reduced-graph IDs."""
import csv
from collections import Counter
import hashlib
from io import StringIO
import json
from pathlib import Path
import sys
from audit import independent_bound
from check import derive


def run(ledger):
    data = ledger.read_bytes()
    remaining = {row["id"]: row["statut"] for row in csv.DictReader(
        StringIO(data.decode("utf-8"))) if row["statut"] != "EXCLUS"}
    counts = dict(Counter(remaining.values()))
    assert counts == {"NEELIMINAT":2440, "EXCLUS_CU_CLIFT":8}, counts
    rational = {}
    integer = {}
    for ident in remaining:
        raw,b = ident.rsplit(":",1)
        if (cert := independent_bound(json.loads(raw), int(b))) is not None:
            rational[ident] = cert
    for ident in remaining:
        if (cert := derive(ident)) is not None:
            integer[ident] = cert
    assert rational == integer, set(rational)^set(integer)
    return dict(schema="xilon-current-mantissa-audit-v1",
                ledger_sha256=hashlib.sha256(data).hexdigest(),
                checked_by_status=counts, excluded=len(rational), certificates=rational)


if __name__ == "__main__":
    result = run(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(result,sort_keys=True))
