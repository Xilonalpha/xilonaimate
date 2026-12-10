#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
R=xilon_omitted_round6
mkdir -p "$R/work" xilon_active_balanced/work
python3 xilon_active_balanced/paired_split.py "$R/work/base.cpp"
python3 xilon_omitted_round3/make_dynamic.py "$R/work/base.cpp" "$R/work/dynamic.cpp"
python3 xilon_omitted_round4/grid_producer.py "$R/work/dynamic.cpp" "$R/work/grid.cpp"
python3 xilon_omitted_round5/dbm_producer.py "$R/work/grid.cpp" "$R/work/dbm.cpp"
python3 "$R/ratio_producer.py" "$R/work/dbm.cpp" "$R/work/ratio.cpp"
${CXX:-c++} -O3 -std=c++17 "$R/work/ratio.cpp" -lgmpxx -lgmp -o xilon_active_balanced/work/copy-ratio
