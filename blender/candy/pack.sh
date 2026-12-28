#!/bin/bash
# build the pieces of the races, the survival maps and the podium and copy them into the game: pack.sh <game folder> <folder with node_modules>
D="$(cd "$(dirname "$0")" && pwd)"; G="$(cd "$1" && pwd)"; T="$2"; W="$(cygpath -m "$D" 2>/dev/null || echo "$D")"; mkdir -p "$G/models/candy"
for f in candy punch night podium survive rush; do bash "$D/../run.sh" "$W/$f.py" & done; wait
cd "$T"; for f in candy punch night podium survive rush; do npx gltfpack -i "$W/out/$f.glb" -o "$(cygpath -m "$G" 2>/dev/null || echo "$G")/models/candy/$f.glb" -kn -kv -vpf -vtf -vn 12 -cc; done
cp "$D/out/sugar.webp" "$G/models/candy/"; bash "$D/../stamp.sh" "$G"
