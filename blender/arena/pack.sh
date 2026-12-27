#!/bin/bash
# build The Last Drop and copy it into the game: pack.sh <game folder> <folder with node_modules>
D="$(cd "$(dirname "$0")" && pwd)"; G="$1"; T="$2"; W="$(cygpath -m "$D" 2>/dev/null || echo "$D")"; mkdir -p "$G/models/arena"
for f in ${ONLY:-tiles wall head crown bits}; do echo $f; done | xargs -P 3 -I{} bash "$D/../run.sh" "$W/{}.py"
cd "$T"; for f in tiles wall head crown bits; do npx gltfpack -i "$W/out/$f.glb" -o "$G/models/arena/$f.glb" -kn -kv -vpf -vtf -cc; done
cp "$D"/out/*.webp "$G/models/arena/"; bash "$D/../stamp.sh" "$G"
