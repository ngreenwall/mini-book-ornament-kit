#!/usr/bin/env bash
# Export the mini book STLs from mini_book.scad (4 stack books + 2 hanging books).
# Run from anywhere:  ./make_models.sh TAG     e.g.  ./make_models.sh v2
#   Writes mini_book_*_TAG.stl. It never overwrites an existing STL (printed files stay safe):
#   pick a new TAG for every model change.
#   regular = 3/8 in thick, thin = 1/4 in thick
#   taper55 = 55 degree flare to the covers + beveled spine wall, straight = original, no taper
set -euo pipefail
cd "$(dirname "$0")"

TAG="${1:-}"
if [ -z "$TAG" ]; then
  echo "Usage: ./make_models.sh TAG   (e.g. v2; writes mini_book_*_TAG.stl)"; exit 1
fi

# Find OpenSCAD: env var, PATH, or the standard Mac app location.
SCAD="${OPENSCAD:-}"
if [ -z "$SCAD" ]; then
  if command -v openscad >/dev/null 2>&1; then SCAD=openscad
  elif [ -x /Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD ]; then SCAD=/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
  else echo "OpenSCAD not found. Install it or set OPENSCAD=/path/to/openscad"; exit 1; fi
fi

THIN='book_thick=0.25*25.4'
NAMES="regular_taper55 regular_straight thin_taper55 thin_straight hanger_regular_taper55 hanger_thin_taper55"

# Refuse before writing anything if any target already exists.
for n in $NAMES; do
  f="mini_book_${n}_${TAG}.stl"
  if [ -e "$f" ]; then echo "$f already exists. Pick a new TAG; printed STLs are never overwritten."; exit 1; fi
done

"$SCAD" -o "mini_book_regular_taper55_${TAG}.stl"  -D 'taper_h=0.70' mini_book.scad
"$SCAD" -o "mini_book_regular_straight_${TAG}.stl" -D 'taper_h=0'    mini_book.scad
"$SCAD" -o "mini_book_thin_taper55_${TAG}.stl"     -D 'taper_h=0.70' -D "$THIN" mini_book.scad
"$SCAD" -o "mini_book_thin_straight_${TAG}.stl"    -D 'taper_h=0'    -D "$THIN" mini_book.scad

# Single hanging book: slot near the head edge instead of the center slot (taper55 only).
"$SCAD" -o "mini_book_hanger_regular_taper55_${TAG}.stl" -D 'taper_h=0.70' -D 'hanger=true' mini_book.scad
"$SCAD" -o "mini_book_hanger_thin_taper55_${TAG}.stl"    -D 'taper_h=0.70' -D 'hanger=true' -D "$THIN" mini_book.scad

echo "Done. Wrote 6 STLs tagged _${TAG} in $(pwd)"
