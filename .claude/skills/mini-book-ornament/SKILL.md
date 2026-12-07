---
name: "mini-book-ornament"
description: "Build 3D-printed mini book ornaments with sticker-paper wrap covers: model, split jacket scans into panels, fix spines, make the print sheet. Use for any mini book stack or cover request."
---

# Mini book ornament + wrap covers

The maker prints mini books on a 3D printer (designed and tested on a Bambu Lab P1S, PLA), then glues or sticks printed wrap covers on them and stacks them on a ribbon. This skill holds the settled design and the cover-prep rules, so new covers need little rework. Load the openscad-p1s-model and bambu-print-checklist skills too for generic printing rules.

## Settled design (do not re-ask)
- Book: 2.25 x 1.5 x 0.375 in (57.15 x 38.1 x 9.525 mm). Spine is the long edge. Books lie flat, spine toward the viewer, front cover up. Stack of 6 is about 2.25 in tall. Stacks may be slightly rotated, so every front cover can show.
- Construction: bottom and top cover boards 0.8 mm, spine wall 1.0 mm full height, page block recessed 1.0 mm on head, tail and fore-edge with a 55 degree flare out to each cover (see Final design). Print flat, bottom cover down, no supports, 3 loops, 15% infill. White or cream PLA so pages read as paper.
- Ribbon slot, not a round hole: 1/4 in (6.35 mm) ribbon looped with both ends down. Slot 7.5 x 2.5 mm, rounded ends, centered, long axis along the spine. Print one test book first; small holes print tight. See Ribbon and washer below.
- Wrap per book: BACK | SPINE | FRONT, 3.375 x 2.25 in (85.725 x 57.15 mm), plus 0.6 mm bleed. Panels: back and front 38.1 mm wide, spine 9.525 mm, all 57.15 mm tall. Head of book is the top of the strip.
- Paper: inkjet sticker paper (thin matte or gloss) on an inkjet printer; for a laser printer use laser sticker paper. Print at 100% / Actual size, never fit to page. Let ink dry before cutting.
- Output: numbered sets, cover-art/book-wraps-setN.pdf, 6 wraps per Letter page in 2 columns. Fill a set to 6 before starting the next (saves paper). The sheet has a thin cut outline around each wrap, and NO ruler, NO guides drawn on the art, NO lines at the spine edges. Ticks and corner crop marks sit outside the bleed.

## Folder layout (this repo)
- CLAUDE.md (start here), .claude/skills/ (this skill and the two printing skills), .venv (Python venv for the scripts, made by setup.sh)
- cover-art/: print sheets book-wraps-set1.pdf, set2... (sheets.txt lists the books and size of each set; a set marked locked is never rebuilt), sheet-backups/ (old versions of set PDFs), cover-art-base/ (original images), panels/ (finished NAME_front, NAME_spine, NAME_back .png; example_* is a sample book), scripts/ (the Python helpers)
- models/: stacked/ (stack books and ribbon washer STLs), hanging/ (hanging book STLs), source/ (mini_book.scad, ribbon_washer.scad, make_models.sh, make_3mf.py), mini-book-ornament.3mf (Bambu Studio project)
- templates/: guide PNGs for designing panels by hand and blank wrap sheets (rebuilt by scripts/make_templates.py)
Save finished panels to panels/ so a sheet can be rebuilt later without redoing the image work.
Write results next to their kind: PDFs in cover-art, models in models. Never overwrite earlier STLs; export new versions under new names and say which to print and which old files are safe to delete.

## Final design (settled and test printed)
- Finals: models/stacked/mini-book-stacked-regular.stl (3/8 in), mini-book-stacked-thin.stl (1/4 in), ribbon-washer.stl; models/hanging/mini-book-hanging-regular.stl, mini-book-hanging-thin.stl. All use the 55 degree taper. After any change to models/source/mini_book.scad, run `models/source/make_models.sh TAG` with a new tag (e.g. v2): it writes the same names with -TAG added into stacked/ and hanging/ and refuses to overwrite existing STLs. taper_h = 0.70 gives the taper, taper_h = 0 the old straight book (not exported by default). Thin: add -D 'book_thick=0.25*25.4'.
- Taper: the page block flares out to each cover at 55 degrees from vertical (1.0 mm inset over 0.70 mm height), so the underside of the top cover prints with no supports. Thin and regular tapered books both printed clean in PLA. 55 degrees is proven only on this 1 mm flare. Use 45 degrees for any larger overhang.
- Spine: a flat, full-height wall, flush with the covers, so the spine sticker sits correctly. Do NOT inset, taper or remove the spine face. A wedge on the spine wall's inner face (module spine_chamfer) bevels the head and tail recess against the wall at the same slope as the cover flares. It is a vertical extrusion, so it needs no support.
- Tried and rejected: removing the spine wall, a full 1 mm spine inset, and a shallow 0.4 mm spine inset. The spine stays flat so the sticker fits.
- Print the thin version first as the test for any model change.
- The Bambu Studio project models/mini-book-ornament.3mf does not update itself. After exporting new STLs, run `python3 models/source/make_3mf.py TAG` with the same tag, then have the user open it, check the plates, Slice all and save.

## Printing and wrapping (tested)
- Filament: Bambu PLA Matte, Bone White (11103) for books, Charcoal (11101) for washers. Textured PEI plate.
- Cover sheets: full-sheet printable vinyl on an inkjet, quality high, paper type glossy photo, 100% scale.
- Cut with a sharp craft knife and metal ruler. Peel a bit of backing, align on the front cover, then work around over the spine to the back. Smooth through a piece of paper, since fingers can rub off the ink.

## Ribbon and washer
- Both ribbon strands pass flat through the slot, long axis parallel to the spine. The hanger loop sits above the top book and the knot sits under the bottom book. Cut length is 2 x (drop + 2.25 + 2 tail) + 3 in, all in inches.
- Washer under the bottom book (ribbon_washer.scad): 14 mm diameter, 2.0 mm thick, 0.4 mm chamfer on the top edge, slot 2.2 x 7.2 mm. It is deliberately a bit smaller than the book slot (2.5 x 7.5) so the knot cannot pull through. Print flat, no supports. Test printed and works. For thick ribbon (grosgrain, velvet) set hole_w = 2.5 and hole_l = 7.5.
- Use one washer on top and one on the bottom. It also protects the ribbon at the top slot.

## Hanging book (single ornament, hanger=true)
- One book hangs on its own, standing up, head edge on top. A pocket is cut into the head edge over the page block, between the covers (the covers stay solid), with a bar across the middle like a belt loop. The ribbon goes in one side, under the bar, out the other, then gets knotted.
- Settings: pocket_w 14, pocket_d 4.5, curved pocket ends (radius 4.5) so the ribbon slides through, bar_w 3, bar_t 2.5 (thickened from 2.0 for strength), bar_r 0.8 rounded inner corners, 2.0 mm ribbon gap.
- Thin and regular hangers are both test printed.
- Getting the sketch right took three rounds. Restate the reading in words (where the cut sits, what stays solid) before building.

## Working rules for model changes
- Words like spine, inset, taper and overhang were misread several times (four rebuilds in one session). Before building, restate the reading with a cross-section or a simple sketch and confirm once. If the user sends a photo or sketch, describe what you see in it before changing anything.
- Headless openscad cannot write PNG here, and a quick matplotlib render sorts faces wrongly. Check geometry with projection(cut=true) sections exported as SVG and read the corner points, and compare STL volumes between versions.

## OpenSCAD model
The source of truth is models/source/mini_book.scad (all book variants, hanger included). Read it before any change; do not rebuild it from memory. Export everything with `models/source/make_models.sh TAG` (new tag each change). Variants: `-D 'taper_h=0'` straight, `-D 'book_thick=0.25*25.4'` thin, `-D 'hanger=true'` hanging. If openscad is missing: `install it from openscad.org (Mac: `brew install --cask openscad`; Linux: `apt-get install -y openscad`)`.

## Which tool (decide first)
| What the scan looks like | Tool |
|---|---|
| Panels the user designed by hand from templates/guide-*.png (1592 x 2400 front and back, 392 or 261 x 2400 spine) | save as panels/NAME_front.png, NAME_spine.png, NAME_back.png, then preview.py and preflight.py as usual |
| Full jacket scan, one image (back, spine, front), panels about the book's shape | ruler.py on folds, then split_jacket.py |
| Jacket in pieces (front+spine, spine+back) | stitch.py, then as a full jacket |
| Digital flat, panels fit the book (within about 4%) | one contiguous crop (see Digital flats) |
| Digital flat, ornate frame wider than the book | remap_flat.py --measure, then the command it prints |
| Digital flat, full-bleed art, text wider than the panel | crop_pad.py --fit per panel (shrinks only that panel) |
| Separate front, spine and back scans (leather classics) | deskew each, crop_pad.py --fit per panel, one shared --pxmm |
| Photos of a real book (cloth or textured boards) | deskew each, crop_pad.py --fit --trim T B --texture-fill (see Photos) |
| Spine photo much narrower than the printed spine | spine_strip.py (art strip on a per-row background fill) |
| Digital flat whose frame is too TALL for a width fit | remap_flat.py --measure prints a fit-by-height command (--pad-sides, --plain-rows) |
| Flat-color back or spine that needs rebuilding (stickers, wide text) | flat_panel.py (--light-ink for gold or white text) |
| Edge text too close to the cut after cutting | safe_margin.py (plain background) or squeeze_edge.py (busy art) |
Every route ends with preview.py NAME (open the three images), preflight.py (open the sheet, edges and seams images), sheets.py add, then render_pdf.py on the set PDF. Preflight cannot see text on busy art: use crop_pad.py --fit (it prints clearances) or preflight.py --measure for numbers.

## Getting the art
- Do not redraw covers. Ask the user to save their scans or photos into cover-art/cover-art-base/ and work from those files. If the session cannot download images, say so and ask for the file.
- Most files are full jacket scans (back | spine | front in one image). Others may be fronts only: then fill spine and back with the front's average color.
- Flag low resolution (under about 1000 px tall is soft at this size) and say so once. Effective dpi = px per mm at book size x 25.4 (Wuthering Heights: 8.9 px/mm, about 225 dpi); compute it, do not estimate.
- What to ask the user for when sources are weak: straight-on photos or flat scans with a little margin past the board edge, all three panels from the same kind of source, and spine photos at least 150 px wide.
- Full wraps online are rare. Searches find fronts (publisher pages, Open Library) and some seller photo galleries; Barnes & Noble leather classics often have full flats on image search. Usually the user saves the files.
- Before any image work, confirm two things in one short message: book size (regular 3/8 in or thin 1/4 in) and the layout you read from the image (where the flaps and folds are). Say which size you used when delivering.
- Reading folds: `ruler.py scan out.png X0 Y0 X1 Y1 --zoom 2` gives a zoomed crop with scan-coordinate ticks; look at it and read the fold x. Then `split_jacket.py scan NAME --back L R --spine L R --front L R [--rows T B] [--thin]` writes panels/NAME_*.png at exact sizes and prints each piece's squeeze (keep under 4%; if over, fix the x range). Mistborn: back 39 1885, spine 1933 2387, front 2428 4273, all under 0.1%.
- Jackets with inner flaps: find the four folds (flap/back, back/spine, spine/front, front/flap) with an 8x zoom and pixel ruler on each fold. Folds are often worn bands, so take the panel edge just inside the band. Then crop off the flaps and continue as a normal jacket.
- Digital flats (a seamless file, no fold wear): take one contiguous crop instead of three panels. Width = (2 x 38.7 + spine mm) / 58.35 x height (about 1.49 for regular, 1.435 for thin), centered on the spine center. Find the spine center from the frame lines or the spine text center, not by eye. Back, spine and front then fall out at the right widths with nothing to rebuild.
- Digital flats wider than the book (frame ratio over about 0.70, so a crop clips the frame and a squeeze passes 4%): use remap_flat.py. Run `remap_flat.py scan NAME --thin --measure rgb:R,G,B,50` first (R,G,B = the frame ink color; TOL near 50, higher can catch a light background). It finds back, spine and front by color, prints their bounds and the plain rows, and prints the full --x/--y command: frames 1.6 mm inside the cut and fold, spine art centered, 3% squeeze. Check the bounds look sane, then run it. Head and tail get a plain-background fill: a blurred mirror for color plus sideways-shifted grain, with no seam line. DMG: `--measure rgb:197,168,120,50`, then `--thin --trim 2 --plain-rows 70 --x 89:2.2 1151:37.1 1298:41.875 1450:46.65 2511:81.55 --y-center 798.5 --y-scale 29.55`. On digital flats measure with numbers like this, not ruler.py (no fold wear to read). Pillow reads .avif; convert to PNG in cover-art-base first.
- Aged scans: crop stained or ragged edges (30 to 50 px is typical) before padding, or the fill copies the stain and the art looks framed. Inside the panels, keep stains and wear: they give the book character. Clean them only if the user asks. Remove only stickers, price tags and library labels.
- Multi-piece scans: big jackets often get scanned in parts (Mistborn came as front+spine and spine+back). Merge them first with `stitch.py out.png LEFT_PIECE ... RIGHT_PIECE`, listed left to right as on the open jacket (back side first). Neighbor pieces must overlap; the spine is the usual overlap. It fixes small rotation and scale differences, evens out exposure and hides the seam in the overlap. Check: alignment error under 1.5 px, then zoom the seam using the _seam.png preview (red line). Mistborn: 0.49 px, invisible seam. Save the result to cover-art-base as NAME-full.png and treat it as one full jacket scan from there. Rotate a piece first if it is sideways or upside down. Over 1.5 px usually means warped paper: ask for a flatter rescan, or a bigger overlap.
- Separate panel scans (front, spine and back scanned one at a time, as with leather-bound books): deskew each one, then cut each with `crop_pad.py scan out --kind front|back|spine --pxmm P --cx X --cy Y [--keep-x L R] [--field-rgb R G B TOL]`. Use the SAME --pxmm for all three, so frames and bands match in size. Easiest: `--fit --content L T R B` (or `--content-rgb R G B TOL --region L T R B`) with `--cut-mm 1.8 --fold-mm 1.0` works out pxmm, cx and cy and prints the clearances; pass the shared value as `--pxmm`, which then acts as a minimum (it shrinks only if the text would not fit). `--v-align scan-top` keeps busy art at the top uncut and puts all fill at the bottom (PHB back). When the edge you extend has stripes or a dark stroke beside plain color (PHB spine top: black stroke between red edges), add `--column-fill`, so each column continues its own color instead of the smooth background. Check spines with --fit too: preflight misses text near the head and tail on busy spines (PHB spine text was 0.88 mm from the cut). Center each panel on its frame, with the frame about 1 mm from the fold and 1.2 to 1.5 mm from the cut. A curved spine has dark edge shading: drop it with --keep-x and let the plain fill take its place. If a light plate or label touches the filled strip, pass --field-rgb with the background color, or the fill smears gray. Odyssey: covers 43.6 px/mm, spine `--cx 216 --cy 1266.5 --keep-x 40 392 --field-rgb 40 63 118 30`.
- Photos of a real book (Hazardous Tales, Dec 2026): a phone photo of each panel. Lessons:
  - Same kind of source for all three panels. A clean digital front next to photographed back and spine did not match in color; the fix was a photo of the front. If only a digital front exists, say the colors will differ.
  - Photo edges are dirty: lighter glare rows, the deskew wedge, edge shadow. Drop them with `crop_pad.py --trim T B` (5 to 30 rows, look at the row means), and drop the hinge groove with --keep-x.
  - Smooth fill next to pebbled cloth shows as a band. Use `--texture-fill` (builds the head and tail from the photo's own cloth, see texture_fill.py) with `--donor N` = plain rows between the trimmed edge and the frame line (stop before the outline, or its dark line repeats as streaks). HT front: `--content 46 35 965 1312 --cut-mm 1.2 --fold-mm 1.0 --trim 9 9 --texture-fill`; back: `--keep-x 13 1083 --trim 22 4 --donor 10 --texture-fill`.
  - Narrow spine photos (real spine much narrower than 6.35 or 9.525 mm in proportion): `spine_strip.py scan NAME [--thin] --pxmm P --x0 --x1 --cy`. Pick --pxmm so the art fills the height with about 1.5 mm to each cut (it may be bigger than the front's true scale). The photo's edge light shows as a white line: `--lim Y:X,...` narrows the right limit by row, `--adapt X_LOW` cuts plain-background rows tighter while art rows keep their width. HT: `--pxmm 35.2 --x0 10 --x1 152 --cy 1030 --lim 0:147,790:147,830:141,1070:141,1110:126 --adapt 134`.
  - Weak vertical edges (hinge crease, soft board edge): `deskew.py --horizontal` on a top or bottom edge. Compare two edges; a difference over about 0.3 degrees is keystone, so rotate by the average.
- Curved spines fool deskew.py (Odyssey read 0.87 degrees on the edge; the true tilt was 0.23). Measure tilt from a horizontal rule or band across the spine instead (its row at the left and right), and rotate by atan(drop / width).
- Tilted scans: check that a fold is vertical before cutting panels. Run `deskew.py scan out.png X0 X1` on a column range holding one sharp edge (art vs flat color works best; worn folds are weak). It warns when under 80% of rows agree. Rotation leaves fill wedges at the corners (about tan(angle) x size px): crop them off or inpaint them. Prydain was tilted 1.3 degrees.

## Panel prep rules (these caused the rework last time)
1. Find the real panel boundaries. Zoom with a pixel ruler overlay on the fold area. Do not guess the spine from the text.
2. Front and back: crop each to the panel ratio 0.6633 (38.7 x 58.35 mm with bleed). Prefer a crop. If the panel is within about 4% of the ratio, a small squeeze is fine. Never squeeze more than that.
3. Crop off scan junk: photographer credits (e.g. a (c) line at the bottom), dark scan borders, price stickers on spines.
4. Spine strip ratio is 9.525 : 58.35 = 0.1632 for regular, 6.35 : 58.35 = 0.1088 for thin. Make the spine image exactly that ratio before handing it to the script.
5. Center the spine text numerically. Measure the text bounding box (threshold on bright or dark text pixels) and crop symmetric around the text center. A guessed crop was 0.9 mm off once.
6. Keep a margin of about 0.8 mm each side of the spine text (text about 7.9 mm wide on 9.525, about 4.7 mm on 6.35). Real jackets have wider spines than the mini book, so expect the text to be too wide (Sun Also Rises was 210 px of a 196 px strip). Fix: on flat backgrounds use flat_panel.py --ink-scale (Sun Also Rises needed about 0.80, Prydain 0.92); otherwise build a smooth background field, then scale each ink block (title, author, publisher) around its own center and composite it back. Keep the same vertical mapping as the front so horizontal bands still line up across the fold. Recenter numerically.
7. Pad with smooth fills (or --texture-fill on cloth photos), never edge replication inside the art. Exception: remap_flat.py --pad-sides repeats the edge column of a plain digital margin that only needs a few px (Wuthering Heights); mirroring there copies the frame. Replicated edge columns create vertical streaks. Use a per-row color from just inside the edge, blurred along the rows (sigma about 25), then feather the outer 5 px of art into it. Trim 2 to 3 px of the real spine edge first, because fold edges bleed in neighbor colors.
8. Flat backgrounds (silver, solid red, magenta, black): use flat_panel.py. It fits a smooth background, keeps each ink blob in its own color, can shrink and recenter the ink, match a target background color, and removes stickers (big white blobs, or --mask boxes). The scan texture (stains, wear) is carried over by default; --clean gives a spotless field. Prydain spine: `--kind spine --ink-scale 0.92 --sep-row <logo top> --bg <back median> --flatten 0.35`. Prydain back: `--kind back --no-ink --mask <sticker> --fold-x 1287 --fold-w 145 --mask <top tear>`. `--fold-x X --fold-w PX` masks a vertical crease strip. Mask fold creases and tears that sit on the scan's own fold, since in the mini book they would land mid-panel; keep the scuffs and flecks.
8a. Light ink (gold or white text on a dark cover): add --light-ink. Without it the ink is treated as background texture and comes out grainy. Tested on the DMG spine: title, thin rules and logos hold, though 1 px finial dots can drop.
8b. Faint ink (a dark purple logo on magenta) needs a weak threshold (flat_panel.py --weak, default 14) or it comes out with letters missing. Preflight does not catch this: zoom on small logos and imprints.
9. Match spine background to the neighbors. Measure plain-background medians on back, spine and front (outside text) and set the spine to their midpoint (flat_panel.py --bg). If back and spine are the same flat color, give the spine the back's median and damp its gradient (--flatten 0.35), or a lighter band shows at the fold. Do not crop slivers of back or front into the spine strip, since they show as lighter edges.
10. Repair clipped letters from the same glyph. If a scan cuts the last letter at the fold, copy the identical neighboring letter one letter-pitch over onto black background. Say you did it.
11. If spine text runs horizontally on a standing book (stacked letters), it reads sideways in the flat stack. Warn the user and offer a plain colored spine with the title set in type.

## Edge clearance and centering (added after the Name of the Wind and Game of Thrones fixes)
Check every front and back before printing. Draw the cut line (0.6 mm in from the canvas edge) and a 1.5 mm safe line on a render of each wrap and look at it.
1. Text clearance: keep text at least 1.5 mm inside the cut line on every side. Scans of full jackets are often cropped tight, so back-cover text can start right on the cut line (Name of the Wind did, and got clipped when cut).
2. Fix tight text by shrinking the whole panel about 4 to 7% onto a slightly larger canvas (same panel ratio 38.7 : 58.35). Pad with a smooth fill built from nearby background pixels with text and very bright objects (barcode box) masked out, using multi-scale normalized gaussian blur. Never use edge replication or mirroring for this. Crop 2 to 5 px of scan-edge slivers (brighter or darker border columns and rows) off the source first. Feather the outer 5 px of the art into the fill.
2b. Decide shrink vs. leave with numbers, not by eye: if the text span plus 3.0 mm is larger than the visible panel (57.15 mm tall, 38.1 mm wide), a 4 to 8% shrink is required. Jacket text often sits within 1 mm of the trim. Do the shrink before any centering shift.
2c. Cream or white paper backgrounds: run safe_margin.py with --bright-cut 250. At the default (190) the fill masks out the paper itself and the margins come out dark or orange.
2d. Dark bands (publisher bars at the bottom): after shrinking, repaint the band from clean band pixels above the text, out to the canvas edges. Never let the smooth fill invent a band edge.
3. Centering: measure the text or box bounding box against the VISIBLE panel, not the image. Back visible span is canvas x from 0.6 mm to the fold. Front visible span is 0 (fold) to 38.1 mm. Shift only when the offset is 0.5 mm or more and the content is a designed block (praise box, text block, centered title). Game of Thrones back was 0.56 mm off and the user noticed.
4. Shift by moving the content sideways and padding the vacated edge with mirrored real pixels (numpy pad mode symmetric). Do this ONLY when that edge strip is plain background (flat blue, silver). On busy art such as trees, hoods or ornate frames, the mirror shows up at the fold as a symmetric trunk or arrowhead. Leave those covers alone and tell the user the offset instead.
4b. Busy art with edge text too close to the cut (Mistborn front: title and author 0.93 mm from the cut): smooth fill and mirroring both show. Use `squeeze_edge.py panel out --side right --scale 0.97` (front: right; back: left). It squeezes up to 4% anchored on the fold side and stretches the outer 1.3 mm text-free strip to fill. Mistborn went to 2.05 mm. Measure before and after; never estimate a clearance number.
5. Do not shift art whose frame or illustration runs into the fold (Assassin's Apprentice) and do not rebuild fold-edge art for a 1 mm gain. Rule: no wonky covers. Report offsets and leave them.
6. After any shift or shrink, re-render at 300 dpi and look at each fold at zoom, then re-measure the offsets numerically.

## Sheet script rules
- Share rounded panel edges between back, spine and front, so panels touch with no gap. A 1 px gap prints as a hairline along the fold.
- Render at 300 dpi (600 dpi made a 33 MB PDF with no benefit).
- Nothing is drawn over the art except the thin cut outline. Fold ticks, slot center ticks, side ticks and corner crop marks (2 mm lines extending each cut edge, added because the hairline outline vanishes on dark covers) sit at least 0.6 mm beyond the bleed. Optional flags --guides and --scale-check exist and are off by default.
- Spine direction on the wrap: a wide spine image is rotated so text reads top to bottom. Pre-oriented portrait spine images are used as is.

## Helper scripts (cover-art/scripts)
The scripts: sheets.py, make_wrap_sheet.py, preflight.py, safe_margin.py, center_shift.py, deskew.py, flat_panel.py, stitch.py, split_jacket.py, ruler.py, squeeze_edge.py, remap_flat.py, crop_pad.py, texture_fill.py, spine_strip.py, preview.py, render_pdf.py (render_pdf.py needs pymupdf; stitch.py and remap_flat.py also need opencv-python-headless). Keep the folder structure (scripts/ next to panels/) so --books finds the panels. They need numpy, scipy, Pillow and reportlab (listed in requirements.txt). Run all of them from one folder so `import make_wrap_sheet` works.
- sheets.py: the normal way to put a finished cover on paper. `../../.venv/bin/python sheets.py add NAME [--thin]` adds NAME to the first open set of that size (under 6, not locked) or starts the next set, writes sheets.txt, backs up the old PDF to sheet-backups/ and rebuilds book-wraps-setN.pdf. `sheets.py list` shows sets and free slots; `sheets.py build N` rebuilds one set after a panel changes. Run the scripts in place with the project venv (`../../.venv/bin/python`, made by setup.sh). If there is no venv (for example in a cloud chat), install requirements.txt with pip and use python3.
- make_wrap_sheet.py: what sheets.py calls. `--books NAME ...` reads panels/NAME_*.png and labels each wrap with its name. Explicit --front/--spine/--back still work. --spine-in 0.25 for thin books.
- preflight.py: run BEFORE building the final PDF.
  `../../.venv/bin/python preflight.py --sheet check.png --books NAME NAME ...` (or `--book NAME front.png spine.png back.png`)
  It flags effective dpi under 250, squeeze over 4%, spine text off center or with margins under 0.6 mm (flat spines only), hairline gaps at the folds, and ink inside the 1.5 mm safe zone on the outer edges of plain-background fronts and backs. Busy art and full-bleed spines are listed separately as eye checks (~), not flags. It also writes preflight_sheet_edges.png: every cut edge at 1.5x with cut and safe lines. Look at it for every eye check. It also writes preflight_sheet_seams.png: head, tail and spine strips at 4x contrast, where fill steps and spine edge-light lines are plain to see (an automatic check flagged clean covers too, so this is an eye check). Look at it for any photo or filled cover. It writes a contact sheet with the cut line (red), 1.5 mm safe line (yellow) and visible-panel center (cyan). Busy or full-bleed art is reported as 'check by eye'. The script cannot find text on photo backgrounds, so ALWAYS open the sheet and look: text must sit inside the yellow box and content should straddle the cyan line.
  For numbers on one panel: `../../.venv/bin/python preflight.py --measure back.png back light 0 0.82` (kind front or back, mode light for bright text on dark, dark for the opposite, or rgb:R,G,B,TOL for colored text, optional row fractions to skip barcodes and same-colored art such as border stripes). Negative gaps mean text is on or past the cut line.
- safe_margin.py: shrink a panel onto a bigger canvas with smooth fill. Example that worked for a tight back: `../../.venv/bin/python safe_margin.py back.png back_safe.png --scale 0.94 --ox 32 --oy 13 --crop 0 4 472 717`. Pick scale so text clears 1.5 mm and ox/oy so the margins balance.
- center_shift.py: `../../.venv/bin/python center_shift.py in.png out.png DX` moves content DX px (+ is right) and mirrors real pixels into the vacated edge. Only for plain-background edges.
- remap_flat.py: fits a too-wide digital flat onto the wrap (see Getting the art). Writes all three panels at split_jacket sizes. When the frame is too tall for a width fit, --measure prints a fit-by-height command instead (frames centered, spine art centered, --pad-sides and --plain-rows worked out, warnings when spine art is within 0.4 mm of the folds or the fill needs more plain rows than exist). Raise --margin until both warnings clear. Wuthering Heights: `--measure rgb:72,46,73,50 --margin 2.6`.
- crop_pad.py --trim / --texture-fill / --donor: photo edges and real-texture head and tail fill (see Photos). texture_fill.py also runs alone to extend any scan.
- spine_strip.py: narrow spine photos (see Photos).
- preview.py NAME: writes preview_NAME_wrap.png, _ends.png (head and tail 7 mm of back and front) and _spine.png (spine in three full-size sections). Open all three before preflight; every issue caught on Hazardous Tales was in the ends or the spine.
- stitch.py, deskew.py and flat_panel.py: see Getting the art and rule 8. flat_panel.py prints the ink margins in mm; spine text should land about 0.8 to 0.9 mm each side.
- The scripts are the source of truth. Read them instead of rewriting them, and patch them in place when a fix is general.
If a script is missing, rebuild its logic from the rules above rather than guessing.
- One sheet holds one book size; do not mix.
- preflight.py --measure counts a dark band as content, so bottom gaps read near zero there. Measure band text directly and trust the overlay sheet.
- safe_margin.py takes --bright-cut (default 190, about 250 for cream or white paper).

## Checks before sending (do all of them)
0. Run preflight.py and fix or knowingly accept every flag. Report each accepted flag (soft source, small offset that a fix would make wonky) to the user.
0b. Open preview.py's three images and preflight_sheet_seams.png. Look for bands where fill meets a photo, white lines along spine edges, clipped plaques.
1. Render the PDF at 300 dpi and look at each fold at zoom: `render_pdf.py ../book-wraps-setN.pdf --out-dir DIR` writes the page and a _folds.png (every fold, 3 mm each side, 2x). No vertical lines at spine edges, no streaks, no rectangles, no color band between back, spine and front.
2. Numerically confirm spine text centers (text center within 1 px of strip center).
3. Sample plain-background medians on back, spine and front from the rendered page and compare.
4. Confirm the page count and that nothing prints outside Letter margins.
5. Put new covers on paper with sheets.py add (fills the open set to 6, then starts the next). Do not make one-off sheets. Never rebuild a locked set. Offer a 1-page test sheet (test_page.pdf, 2 wraps, one bright and one dark cover) only if the user wants a test before a full set.

## Reply style
Lead with the result, short bullets. Image work runs long: send a one-line progress update before each long step (folds found, panels cut, spine rebuilt). Mention only changes that affect the print: what was cropped, squeezed, rebuilt or repaired, and any weak cover (low res, sideways spine text). Give one next step.
