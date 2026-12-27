#!/bin/bash
# posters.sh <size> [names]: all pictures at once, then one sheet
D="$(cd "$(dirname "$0")" && pwd -W)"; cd "$D"; PX=$1; shift
for w in ${@:-chomp yeti goo}; do (sed "s/^HERE = .*WHO = os.environ\['POSTER'\]/HERE = os.path.dirname(os.path.abspath(__file__)); WHO = '$w'/; s/os.environ.get('PX', 900)/$PX/" poster.py > p_$w.py; bash run.sh "$D/p_$w.py" | grep -v Saved) & done; wait; bash run.sh "$D/psheet.py"
