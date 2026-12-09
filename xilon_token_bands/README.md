# Experimental token-band bound

Optional gap-box search mode; the frozen ten-operation completion
does not depend on it. Factor the common shifts of each group of
tokens with the same set of unbounded variables. The remaining
finite positions are intervals. For a selected band [a,b], let V
be the sum of those tokens' upper values, scaled by 2^-a. Their
sum is an integer at most V, so its digit weight is at most
floor(log2(V+1)). Disjoint bands count each token at most once.
The second variant first compresses the bands, then bounds the
largest remaining tokens that could assemble a leading bit. This
avoids counting the same internal transports twice. Both rules
are independently checked in xilon_gap_domains/check.py.
