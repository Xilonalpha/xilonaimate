# Deeper exact replay of pending historical removals

Only the 583 pending historical IDs in the previous terminal-head
receipt were retried, at a producer budget of 18,000 nodes per head.
The producer recognizes a complete proof tree, never infers a closure
from timeout or resource limits. A finite node budget bounds search
effort only, not the ranges of the exponents in a checked tree.

The checker reconstructs the exact earlier arithmetic status partition,
checks the SHA-256 and ID set of the earlier terminal-head archive, and
then independently replays the new whole trees with threshold 512.
It rejects any overlap with already credited history IDs and every
duplicate across archive packs. For a full recheck of the older terminal
proof arithmetic, follow the parent README first.

    R=xilon_archive_reaudit_db
    T=/tmp/xilon-history-retry
    mkdir -p "$T"
    for A in "$R"/terminal-retry/pack-*.xz.part-00; do
      B=${A%.part-00}
      cat "$B".part-* >"$T/${B##*/}"
    done
    python3 "$R"/history_retry.py --db /tmp/checkpoint410.sqlite \
      --new "$T"/pack-*.xz |
      cmp - "$R"/terminal-retry/receipt.json

The historical, omitted, and active scopes remain disjoint. No external
result is used.

This replay closes 304 distinct whole IDs; 279 remain pending.
There are 2,906,482 checked arithmetic tree nodes. None of these
IDs is drawn from the 73-case active register or the omissions.
