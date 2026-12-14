# Printing and assembly guide

This guide covers everything from 3D printing the books to hanging the finished ornament. You don't need Claude for any of it.

## What you need

- **A 3D printer.** These were designed and tested on a Bambu Lab P1S. Any printer that handles small PLA parts well should work.
- **PLA filament in white or cream.** The page edges show, so a paper color looks right.
- **Sticker sheets.** Printable vinyl or thin matte or gloss sticker paper, full sheet, US Letter. Match it to your printer: inkjet or laser.
- **Ribbon.** 1/4 in (6.35 mm) ribbon. Thick ribbon such as velvet or heavy grosgrain needs the bigger washer setting (see below).
- **An X-Acto or craft knife and a metal ruler**, or a paper trimmer, for cutting the wraps.
- **A large-eye needle** that your ribbon fits through, for threading the stack.

> **What I used**
> - Filament: Bambu PLA Matte, Bone White (11103) for books, Charcoal (11101) for washers
> - [Printable vinyl sticker paper](https://www.amazon.com/dp/B07T83CSCG)
> - Epson ET-3950 inkjet, quality high, paper type glossy photo

## 1. Pick your models

STL is the standard 3D print file that any slicer opens. A slicer is the app that turns a model into printer instructions, such as Bambu Studio, PrusaSlicer or Cura.

**Stacked ornament**: [`models/stacked/`](../models/stacked)

| File | What it is | Thickness |
|---|---|---|
| `mini-book-stacked-regular.stl` | Stack book | 3/8 in |
| `mini-book-stacked-thin.stl` | Stack book, thin | 1/4 in |
| `ribbon-washer.stl` | Washer for the top and bottom of the stack (print 2) | 2 mm |

**Single hanging book**: [`models/hanging/`](../models/hanging)

| File | What it is | Thickness |
|---|---|---|
| `mini-book-hanging-regular.stl` | Hanging book | 3/8 in |
| `mini-book-hanging-thin.stl` | Hanging book | 1/4 in |

Every book has a 55 degree taper: the page block flares out to each cover, so the underside of the top cover prints cleanly without supports.

**Regular or thin?** It's purely a look. Mixing sizes in one stack is fine, but each print sheet holds one size, so you'll print separate sheets for each.

A stack of 6 regular books is about 2.25 in tall. Each book is 2.25 x 1.5 in.

![Bare prints: stack books, hanging books and washers](../photos/blank-prints.jpg)

*Left: stack books, ribbon slot in the center. Right: hanging books, ribbon pocket and bar in the top edge. Front: ribbon washers, printed in black to match the ribbon.*

## 2. Print settings

**On a Bambu P1S?** Open [`models/mini-book-ornament.3mf`](../models/mini-book-ornament.3mf) in Bambu Studio. All parts and settings are ready on three plates (Textured PEI). Otherwise, use these:

| Setting | Value | Why |
|---|---|---|
| Orientation | Flat, bottom cover on the plate | The files are already oriented this way |
| Supports | None | The taper removes the overhang |
| Layer height | 0.2 mm | The cover boards are 4 layers thick |
| Walls | 3 loops | |
| Infill | 15% | |
| Filament | PLA, white or cream | |

**Print one book first.** Small slots print a little tight on many printers. Check that two layers of your ribbon slide through the slot before you print a full set.

## 3. Print the covers

1. Open a print sheet PDF, either one you made (see the [cover guide](cover-guide.md)) or [`templates/blank-wraps-regular.pdf`](../templates/blank-wraps-regular.pdf) to draw your own by hand.
2. Print at **100% / Actual size**. Never use "Fit to page." The sheet has a 50 mm check line at the bottom: measure it.
3. Let the ink dry for a few minutes before cutting.

**Colors often print darker on vinyl than they look on screen,** especially solid backgrounds. When the color matters, print one wrap first and compare it to the real book. If it's too dark, ask Claude to lighten the background and reprint.

## 4. Cut and wrap

Each wrap is one strip: back cover, spine, front cover, left to right. The top of the strip is the top of the book.

1. Cut on the thin outline around each wrap with a sharp X-Acto knife and a metal ruler. The small tick marks outside the art show the corners, the two folds and the ribbon slot centers.
2. Peel back a bit of the backing at the front cover end and line the sticker up on the front cover.
3. Slowly work around from the front, over the spine, to the back, peeling and smoothing as you go.
4. Smooth through a piece of paper, not with bare fingers, which can rub off the ink. Work out all the bubbles.
5. On stack books, cut a slit through the sticker over the ribbon slot, on both the front and back covers. The slot sits in the center of each cover.

## 5. Assemble the stack

1. Cut about 1 yard of ribbon. Cut more if you want a long hanging loop.
2. Thread one end of the ribbon through the eye of a large needle. The needle makes it easy to push through the slits.
3. Going up: thread through the bottom washer, then up through the bottom book. Keep going up through each book, front covers up and spines facing the same way. Finish by going through the top washer.
4. Make the hanging loop above the top washer at the size you want.
5. Going down: thread back down through the top washer, each book in reverse order, and the bottom washer.
6. Tie a double knot under the bottom washer and trim the ends. The washers stop the knot pulling through and protect the ribbon at the top slot.
7. Twist the books slightly so every front cover peeks out, or keep them square to show the spines.

<img src="../photos/stacked-ornament.jpg" width="360" alt="Finished stack: loop on top and trimmed ribbon ends below the bottom washer">

## Single hanging book

The hanger books have no center slot. A pocket is cut into the top edge with a bar across it, like a belt loop.

1. Thread the ribbon down into one side of the pocket, under the bar and out the other side.
2. Knot the two ends above the book to make the loop.
3. The book hangs upright with the front cover facing out. Its wrap needs no slot cut.

<img src="../photos/hanging-ornaments.jpg" width="500" alt="Six finished hanging books with ribbon loops">

## Changing the models

The models come from [`models/source/mini_book.scad`](../models/source/mini_book.scad), written in [OpenSCAD](https://openscad.org), a free app that builds 3D models from code. All the sizes are named settings at the top of the file. Run `models/source/make_models.sh v2` (pick any new tag) to export all five models into `stacked/` and `hanging/` with the tag added to their names. Your earlier files are never overwritten.

For thick ribbon, open `models/source/ribbon_washer.scad` and set `hole_w = 2.5` and `hole_l = 7.5`.
