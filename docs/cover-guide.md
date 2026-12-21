# Cover guide

There are three ways to make covers, from easiest to most powerful.

| Way | You need | Best for |
|---|---|---|
| A. Draw by hand | A printer and pens | Kids, quick gifts |
| B. Design in any app | Canva, Figma, Photoshop, Procreate... | Your own original designs |
| C. Ask Claude | Claude Code, plus this repo | Real book covers from scans or photos |

## A. Draw by hand

Print [`templates/blank-wraps-regular.pdf`](../templates/blank-wraps-regular.pdf) or [`blank-wraps-thin.pdf`](../templates/blank-wraps-thin.pdf) on sticker paper at 100% scale. Each sheet has 6 blank wraps with the folds dashed and the ribbon slot outlined. Draw, then follow [Cut and wrap](printing-guide.md#4-cut-and-wrap), including the ribbon slits on stack books.

## B. Design in any app

### Sizes

| Part | Finished size | With bleed |
|---|---|---|
| Front and back panels | 1.5 x 2.25 in (38.1 x 57.15 mm) | 38.7 x 58.35 mm |
| Spine, regular book | 3/8 x 2.25 in (9.525 x 57.15 mm) | 9.525 x 58.35 mm |
| Spine, thin book | 1/4 x 2.25 in (6.35 x 57.15 mm) | 6.35 x 58.35 mm |
| Full wrap, regular | 3.375 x 2.25 in | |

**Bleed** is 0.6 mm of extra art past the cut line, so a slightly off cut never leaves a white edge. Keep text at least 1.5 mm inside the cut line.

1. Start from the guide images in [`templates/`](../templates):
   - `guide-front.png` and `guide-back.png`: 1592 x 2400 px
   - `guide-spine-regular.png`: 392 x 2400 px
   - `guide-spine-thin.png`: 261 x 2400 px
2. Put the guide on its own layer and design underneath it.
   - Gray = bleed, which gets trimmed off. Fill it with your background.
   - Red = cut line.
   - Orange dashed = keep text inside this line.
   - Blue = fold.
   - Rounded box = where the ribbon slot goes on stack books. Keep important art away from it.
3. Hide the guide and export each panel as PNG at the same pixel size.
4. Name them `NAME_front.png`, `NAME_spine.png` and `NAME_back.png`, where NAME is a short word with no spaces, such as `gatsby`. Put them in `cover-art/panels/`.
5. Build the print sheet. You can ask Claude, or run it yourself after [setup](claude-setup.md):

```bash
cd cover-art/scripts
../../.venv/bin/python sheets.py add gatsby          # regular book
../../.venv/bin/python sheets.py add gatsby --thin   # thin book
```

What it does and why: `sheets.py` adds your book to the first print sheet with a free slot, up to 6 per page, so you don't waste sticker paper. It writes `cover-art/book-wraps-set1.pdf` (then set2, set3...) and keeps a backup of the previous version in `cover-art/sheet-backups/`. Run `sheets.py list` to see what's on each sheet.

Making just one or two covers at a time? Give the book its own sheet, and lock a sheet once you've printed it:

```bash
../../.venv/bin/python sheets.py add gatsby --new   # start a new sheet for this book
../../.venv/bin/python sheets.py lock 5             # sheet 5 is printed: don't add to it
```

What it does and why: `--new` starts a fresh sheet instead of waiting to fill one up. `lock` marks a sheet as printed, so later books never land on a sheet you've already used.

To print several sheets at once, for example a thin sheet and a regular sheet:

```bash
../../.venv/bin/python sheets.py print 3 4
```

What it does and why: it joins `book-wraps-set3.pdf` and `book-wraps-set4.pdf` into one file, `book-wraps-set3-4.pdf`, so you send one print job. Each page still holds only one book size, because thin and regular wraps have different spine widths.

The spine text should read top to bottom, as on a real book on a shelf. If your spine image is wider than it is tall, the script rotates it for you.

## C. Ask Claude

Real dust jacket scans are messy, so the `mini-book-ornament` skill and its scripts handle the fixing for you.

1. Scan or photograph the cover. Ideally scan the whole dust jacket flat (back, spine and front in one image), with a little margin past the edges. If your scanner is too small, scan it in overlapping pieces. Phone photos of a real book work too: one straight-on photo per panel.
2. Save the image(s) into `cover-art/cover-art-base/`.
3. Ask Claude something like:
   > Make a mini book cover from cover-art-base/gatsby.jpg. Regular size.
4. Claude will confirm the book size and where it sees the folds, then:
   - straighten the scan
   - cut the panels
   - rebuild the spine if the text is too wide
   - pull text away from the cut edges
   - check everything
   - add the cover to a print sheet
5. Look at the preview images it shows you before printing.

Good inputs make good covers:

- **Resolution.** Scans should be at least 1000 px tall for the cover. Low-res images print soft, and Claude will warn you.
- **One kind of source for all three panels** is easiest. If the panels come out different (one darker, one more saturated), Claude can match them to the front with `match_panels.py`.
- **Glossy covers and glare.** Shiny paperbacks reflect light, and those bright patches hide the art underneath. Before you shoot:
  - Light the book from the side at about 45 degrees, not from above, and turn the phone's flash off.
  - Tilt the book slightly away from the light, or shoot by a window on an overcast day.
  - Check the photo zoomed in before you put the book away.
  
  If glare is already in the photo, look online for a clean image of the same art: a publisher image, another edition or a box set cover. The text on it can differ. Claude lines it up with your photo and swaps in clean pixels only where the glare is (`patch_from_ref.py`). Fixing glare from a single photo alone usually fails on light or misty art.
- **Spine photos at least 150 px wide.**
- **Wood grain and other textures that run one way.** When a photo is a little short of the book's shape, Claude fills the missing edge. On wood grain, a made-up fill shows as a flat band, so Claude stretches the plain wood at the edge in the direction the grain runs instead (`stretch_edges.py`). A grain line that's a bit longer still looks like wood. What to expect: if the photo is cropped tight, Claude may also pull edge text in slightly so it clears the cut.
- **Black or flat-color covers in separate photos.** Each photo picks up its own light, so a black cover can come out charcoal on the back, brown-grey on the front and bluish on the spine. On the book they sit side by side, and the folds show the difference. Claude sets the plain background on all three to one shared color and keeps the paper grain, the text and any pictures (`even_bg.py`). What to expect: the cover art itself (a painting, a photo) is left alone.
- **Bands that wrap around the book.** Some covers have a stripe or band that runs across the back, spine and front (the cream Penguin Classics band, for example). Separate photos put it at slightly different heights, so on the wrap it steps at each fold. Claude measures the band on each panel and lines them up: it moves the front a little and squeezes plain rows on the spine (`row_remap.py`), so no text gets close to the cut.
- **Line-art plates work too.** Some special editions publish the stamped or debossed cover art as a line drawing. Claude can recolor it to the cloth color with a pressed-in look (`recolor_plate.py`).

Book cover art belongs to its publisher and artist. Covers made this way are for your own ornaments, not for sale.
