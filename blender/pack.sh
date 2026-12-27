#!/bin/bash
# compress the built models and copy them into the game: pack.sh <game folder>
D="$(cd "$(dirname "$0")" && pwd)"; G="$1"; mkdir -p "$G/models" "$G/images/monsters"; cd "$D/../pack" 2>/dev/null || cd "$D"
ls "$D"/out/*.glb | xargs -n1 basename | sed 's/.glb//' | xargs -P 4 -I{} npx gltfpack -i "$D/out/{}.glb" -o "$G/models/{}.glb" -kn -km -vpf -vn 8 -si 0.55 -se 0.004 -cc
cp "$D"/out/*_icon.webp "$G/images/monsters/"; cd "$G/images/monsters" && for f in *_icon.webp; do mv -f "$f" "${f%_icon.webp}.webp"; done
cd "$D/out" && node -e "const fs=require('fs'),o={};for(const f of fs.readdirSync('.').filter(f=>f.endsWith('.json')))o[f.slice(0,-5)]=JSON.parse(fs.readFileSync(f));fs.writeFileSync(process.argv[1],JSON.stringify(o))" "$G/models/monsters.json"
