#!/bin/bash
# build the pieces of Candy Sprint and copy them into the game: pack.sh <game folder> <folder with node_modules>
D="$(cd "$(dirname "$0")" && pwd)"; G="$(cd "$1" && pwd)"; T="$2"; W="$(cygpath -m "$D" 2>/dev/null || echo "$D")"; mkdir -p "$G/models/candy"
bash "$D/../run.sh" "$W/candy.py"
cd "$T"; npx gltfpack -i "$W/out/candy.glb" -o "$(cygpath -m "$G" 2>/dev/null || echo "$G")/models/candy/candy.glb" -kn -kv -vpf -vtf -vn 12 -cc
cp "$D/out/sugar.webp" "$G/models/candy/"; bash "$D/../stamp.sh" "$G"
