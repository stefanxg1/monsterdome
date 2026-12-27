#!/bin/bash
# build monsters, three at a time, then lay them out on one sheet
D="$1"; shift; cd "$D"; mkdir -p out
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'bash run.sh "'"$D"'/{}.py" | grep -v Saved > out/{}.txt; echo "{}: $(cut -c1-300 out/{}.txt | tr "\n" " ")"'
SHEET=$(IFS=,; echo "$*") bash run.sh "$D/sheet.py"
