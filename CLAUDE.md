# Mini book ornament kit

3D-printed mini books with printed sticker-paper wrap covers, stacked on a ribbon as an ornament. Also a single hanging book.

## Read first
- Skills live in .claude/skills/: mini-book-ornament (covers, models, sheets), openscad-p1s-model and bambu-print-checklist (generic printing rules). Use mini-book-ornament for any cover, model or sheet request.
- docs/printing-guide.md covers printing and assembly. docs/cover-guide.md covers making covers.
- The scripts in cover-art/scripts and models/source/mini_book.scad are the source of truth. Read and patch them; do not rewrite from memory.

## Setup
- Run `./setup.sh` once. It makes the Python venv at .venv and installs requirements.txt.
- Run scripts in place: `cd cover-art/scripts && ../../.venv/bin/python SCRIPT.py ...`. Keep them together; preflight.py and make_templates.py import make_wrap_sheet.
- If there is no .venv (for example in a cloud session), `pip install -r requirements.txt` and use python3.

## Folders
- models/stacked/ (mini-book-stacked-regular, -thin, ribbon-washer), models/hanging/ (mini-book-hanging-regular, -thin), models/source/ (mini_book.scad, ribbon_washer.scad, make_models.sh, make_3mf.py). models/mini-book-ornament.3mf is the Bambu Studio project: after new STLs, rebuild it with `python3 models/source/make_3mf.py TAG`. All books use the 55 degree taper. Never overwrite STLs; `models/source/make_models.sh TAG` exports new files with -TAG added.
- cover-art/: cover-art-base/ (the user's scans and photos), panels/ (finished NAME_front, NAME_spine, NAME_back PNGs; example_* is a sample book), scripts/, print sheets book-wraps-setN.pdf, sheets.txt.
- templates/: panel guide PNGs and blank wrap sheets, rebuilt by scripts/make_templates.py.

## Print sheets
- Sets of up to 6 wraps on one Letter page. One book size per set: regular = 3/8 in spine, thin = 1/4 in.
- New cover: save its panels, then `sheets.py add NAME` (add --thin for 1/4 in books). `sheets.py list` shows the sets. `sheets.py print 3 4` joins sets into one PDF to print in one go.
- Fill sets to 6 to save paper, or give a cover its own sheet with `sheets.py add NAME --new` when printing a few at a time. Ask the user which.
- Once a set is printed, `sheets.py lock N` so new covers skip it.

## New cover, in order
1. Confirm book size (regular or thin) and the layout read from the scan.
2. Save the scan to cover-art-base/ (stitch.py if in pieces), deskew.py, ruler.py on each fold, split_jacket.py. The skill has a which-tool table for photos, digital flats, separate panel scans, line-art plates (recolor_plate.py), glare on photos (patch_from_ref.py, match_panels.py) wood grain or other one-way texture (stretch_edges.py), flat black backgrounds that differ across photos (even_bg.py) and bands that must line up across the folds (row_remap.py).
3. Fix spine and back (flat_panel.py) and edge text (safe_margin.py or squeeze_edge.py).
4. preview.py NAME and open its three images. preflight.py --books NAME and open preflight_sheet.png, preflight_sheet_edges.png and preflight_sheet_seams.png.
5. sheets.py add NAME, then render_pdf.py on the set PDF and look at the _folds.png.

## Rules that matter
- Inches in, mm in code. Print sheets at 100% scale, never fit to page.
- Keep stains and wear on covers: they give the mini book character. Remove only stickers, price tags and library labels, unless the user asks for a clean cover.
- No wonky covers: leave small offsets that would need risky fixes, and report them.
- Seams are an eye check: always open preflight_sheet_seams.png and the preview images.
- Book cover art is usually copyrighted. Keep the user's covers on their computer; .gitignore already keeps them out of git.
