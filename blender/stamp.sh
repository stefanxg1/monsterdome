#!/bin/bash
# new version numbers, one for the pictures and models and one for the sounds, so browsers never mix old files with new ones: stamp.sh <game folder>
G="$1"; V=$(cat "$G"/models/*.glb "$G"/models/lite/*.glb "$G"/models/monsters.json "$G"/models/arena/* "$G"/models/candy/* "$G"/images/monsters/*.webp "$G"/images/levels/*.webp "$G"/images/pass/*.webp "$G"/models/pass/* | md5sum | cut -c1-8)
S=$(LC_ALL=C; cat "$G"/sounds/*.mp3 "$G"/sounds/*.ogg "$G"/sounds/voices/*.mp3 | md5sum | cut -c1-8) # LC_ALL: the same order, so the same number, on every computer
sed -i "s/ART = '[^']*'/ART = '$V'/; s/AUDIO = '[^']*'/AUDIO = '$S'/; s/\(images\/monsters\/[a-z]*\.webp?v=\)[0-9a-f]*/\1$V/g" "$G/index.html"; echo "art $V, sounds $S"
