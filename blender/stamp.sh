#!/bin/bash
# a new version number for the pictures and models, so browsers never mix old files with new ones: stamp.sh <game folder>
G="$1"; V=$(cat "$G"/models/*.glb "$G"/models/lite/*.glb "$G"/models/monsters.json "$G"/models/arena/* "$G"/models/candy/* "$G"/images/monsters/*.webp "$G"/images/levels/*.webp "$G"/images/pass/*.webp "$G"/models/pass/* "$G"/sounds/*.* "$G"/sounds/voices/* | md5sum | cut -c1-8)
sed -i "s/ART = '[^']*'/ART = '$V'/; s/\(images\/monsters\/[a-z]*\.webp?v=\)[0-9a-f]*/\1$V/g" "$G/index.html"; echo "art $V"
