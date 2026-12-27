#!/bin/bash
# thin out and compress the built models, detailed and light, and copy them into the game: pack.sh <game folder> <folder with node_modules>
D="$(cd "$(dirname "$0")" && pwd)"; G="$1"; T="${2:-$D/../pack}"; mkdir -p "$G/models/lite" "$G/images/monsters"
names() { ls "$D"/out/*.parts.json | xargs -n1 basename | sed 's/.parts.json//'; }
LIB="$(cygpath -m "$T" 2>/dev/null || echo "$T")/node_modules/meshoptimizer"; cd "$D"
names | xargs -P 4 -n 3 node light.mjs out out/fine ${FINE:-0.0009} "$LIB" & names | xargs -P 2 -n 6 node light.mjs out out/lite ${LITE:-0.007} "$LIB" > /dev/null & wait
cd "$T"; names | xargs -P 4 -I{} npx gltfpack -i "$D/out/fine/{}.glb" -o "$G/models/{}.glb" -kn -km -vpf -vn 10 -vc 10 -cc
names | xargs -P 4 -I{} npx gltfpack -i "$D/out/lite/{}.glb" -o "$G/models/lite/{}.glb" -kn -km -vpf -vn 8 -cc
cp "$D"/out/*_icon.webp "$G/images/monsters/"; cd "$G/images/monsters" && for f in *_icon.webp; do mv -f "$f" "${f%_icon.webp}.webp"; done
cd "$D/out" && node -e "const fs=require('fs'),o={};for(const f of fs.readdirSync('.').filter(f=>f.endsWith('.json')&&!f.includes('.parts')))o[f.slice(0,-5)]=JSON.parse(fs.readFileSync(f));fs.writeFileSync(process.argv[1],JSON.stringify(o))" "$G/models/monsters.json"
V=$(cat "$G"/models/*.glb "$G"/models/lite/*.glb "$G"/models/monsters.json "$G"/images/monsters/*.webp | md5sum | cut -c1-8); sed -i "s/ART = '[^']*'/ART = '$V'/; s/\(images\/monsters\/[a-z]*\.webp?v=\)[0-9a-f]*/\1$V/g" "$G/index.html"; echo "art $V"
