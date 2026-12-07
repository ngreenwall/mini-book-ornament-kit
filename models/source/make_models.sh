#!/usr/bin/env bash
# Export the mini book STLs from mini_book.scad and ribbon_washer.scad.
# Run from anywhere:  models/source/make_models.sh TAG     e.g.  models/source/make_models.sh v2
#   Writes into models/stacked/ and models/hanging/ with -TAG added to each name, for example
#   stacked/mini-book-stacked-regular-v2.stl. It never overwrites an existing STL:
#   pick a new TAG for every model change.
#   regular = 3/8 in thick, thin = 1/4 in thick. All books use the 55 degree taper
#   (taper_h = 0.70). For the old straight step, run openscad yourself with -D 'taper_h=0'.
set -euo pipefail
cd "$(dirname "$0")"

TAG="${1:-}"
if [ -z "$TAG" ]; then
  echo "Usage: make_models.sh TAG   (e.g. v2; writes ../stacked/*-TAG.stl and ../hanging/*-TAG.stl)"; exit 1
fi

# Find OpenSCAD: env var, PATH, or the standard Mac app location.
SCAD="${OPENSCAD:-}"
if [ -z "$SCAD" ]; then
  if command -v openscad >/dev/null 2>&1; then SCAD=openscad
  elif [ -x /Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD ]; then SCAD=/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
  else echo "OpenSCAD not found. Install it from openscad.org or set OPENSCAD=/path/to/openscad"; exit 1; fi
fi

THIN='book_thick=0.25*25.4'
OUTS="../stacked/mini-book-stacked-regular ../stacked/mini-book-stacked-thin ../stacked/ribbon-washer
../hanging/mini-book-hanging-regular ../hanging/mini-book-hanging-thin"

# Refuse before writing anything if any target already exists.
for n in $OUTS; do
  f="${n}-${TAG}.stl"
  if [ -e "$f" ]; then echo "$f already exists. Pick a new TAG; STLs are never overwritten."; exit 1; fi
done

"$SCAD" -o "../stacked/mini-book-stacked-regular-${TAG}.stl" -D 'taper_h=0.70' mini_book.scad
"$SCAD" -o "../stacked/mini-book-stacked-thin-${TAG}.stl"    -D 'taper_h=0.70' -D "$THIN" mini_book.scad
"$SCAD" -o "../stacked/ribbon-washer-${TAG}.stl" ribbon_washer.scad

# Single hanging book: pocket and bar in the head edge instead of the center slot.
"$SCAD" -o "../hanging/mini-book-hanging-regular-${TAG}.stl" -D 'taper_h=0.70' -D 'hanger=true' mini_book.scad
"$SCAD" -o "../hanging/mini-book-hanging-thin-${TAG}.stl"    -D 'taper_h=0.70' -D 'hanger=true' -D "$THIN" mini_book.scad

echo "Done. Wrote 5 STLs tagged -${TAG} in models/stacked and models/hanging"
