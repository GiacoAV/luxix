#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# NOVAX9 OWN CODE. Host check of the NOVAX9 colour engine: builds every file in ../src with the host compiler, then
# runs the recipe harness (identity = exact copy, 6-bit <-> Q4 round trip, 500 random recipes without a crash).
# Usage: sh code/colour/test/run.sh   (needs cc; nothing else)
set -e
HERE=$(cd "$(dirname "$0")" && pwd); SRC="$HERE/../src"; OUT=$(mktemp -d)
for f in lutc recipe s5l lutnative; do cc -O2 -Wall -c -I"$SRC" "$SRC/$f.c" -o "$OUT/$f.o"; done
cc -O2 -Wall -DCUBE_PUSH -c -I"$SRC" "$SRC/cube.c" -o "$OUT/cube.o"
cc -O2 -I"$SRC" "$HERE/recipe_host.c" "$SRC/recipe.c" "$SRC/lutc.c" -o "$OUT/recipe_host"
for t in ident q4 "fuzz 500"; do printf '%-9s ' "$t"; "$OUT/recipe_host" $t; done
rm -rf "$OUT"
echo "colour engine: all host checks passed"
