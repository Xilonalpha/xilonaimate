# Additional experiments not counted in the checkpoint

The post-dyadic experiment with a window prefix multiplied by a whole
pure suffix returned zero additional exclusions at K=6, 8 and 10
over 20,269 open graphs. The source is in xilon_tail/scan.cpp.
A fixed shared-tail positional representation with symbolic gap
classes and the masks technique are kept as additional directions;
none of those pilot IDs is counted here unless the basic or dynamic
verifier independently certifies it.

The affine-carry refinement pilot on the low-weight three-mixed cohort
did not certify any graph in the first 24 attempts with 48 rounds
allowed per graph. The best exact witnesses generated there are not
counterexamples. The files are in xilon_affine. These are negative
pilot results, not exhaustive negative conclusions.
