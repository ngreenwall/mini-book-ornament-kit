# Printing and assembly guide

This guide covers everything from 3D printing the books to hanging the finished ornament. You don't need Claude for any of it.

## What you need

- **A 3D printer.** These were designed and tested on a Bambu Lab P1S. Any printer that handles small PLA parts well should work.
- **PLA filament in white or cream.** The page edges show, so a paper color looks right.
- **Sticker sheets.** Printable vinyl or thin matte or gloss sticker paper, full sheet, US Letter. Match it to your printer: inkjet paper for inkjet printers, laser paper for laser printers.
- **Ribbon.** 1/4 in (6.35 mm) satin ribbon. Thicker ribbon such as grosgrain or velvet needs the bigger washer setting (see below).
- **An X-Acto or craft knife and a metal ruler**, or a paper trimmer, for cutting the wraps.
- **A large-eye needle** that your ribbon fits through, for threading the stack.

## 1. Pick your models

All files are in [`models/`](../models). STL is the standard 3D print file that any slicer opens. A slicer is the app that turns a model into printer instructions, such as Bambu Studio, PrusaSlicer or Cura.

| File | What it is | Thickness |
|---|---|---|
| `mini_book_regular_taper55.stl` | Stack book (recommended) | 3/8 in |
| `mini_book_thin_taper55.stl` | Stack book, thin | 1/4 in |
| `mini_book_regular_straight.stl` | Stack book, older straight edge | 3/8 in |
| `mini_book_thin_straight.stl` | Stack book, thin, straight edge | 1/4 in |
| `mini_book_hanger_thin_taper55.stl` | Single hanging book | 1/4 in |
| `mini_book_hanger_regular_taper55.stl` | Single hanging book (not test printed yet) | 3/8 in |
| `ribbon_washer.stl` | Washer for the top and bottom of a stack | 2 mm |

**"taper55" or "straight"?** Pick taper55. The page block flares out to each cover at a 55 degree angle, so the underside of the top cover prints cleanly without supports. The straight version is the original design and can sag a little under the top cover.

**Regular or thin?** It's purely a look. Mixing sizes in one stack is fine, but each print sheet holds one size, so you'll print separate sheets for each.

A stack of 6 regular books is about 2.25 in tall. Each book is 2.25 x 1.5 in.

## 2. Print settings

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

## 4. Cut and wrap

Each wrap is one strip: back cover, spine, front cover, left to right. The top of the strip is the top of the book.

1. Cut on the thin outline around each wrap. The small tick marks outside the art show the corners, the two folds and the ribbon slot centers.
2. Peel the backing and line up the spine panel with the book's spine first, using the fold ticks as your guide.
3. Smooth the sticker around onto the front and back covers.
4. On stack books, cut a slit through the sticker over the ribbon slot with an X-Acto knife, on both the front and back covers. The slot sits in the center of each cover.

## 5. Assemble the stack

1. Cut the ribbon. Length = 2 x (hanging drop + 2.25 + 2) + 3 inches. The drop is how far above the stack you want the loop to reach.
2. Thread one end of the ribbon through the eye of a large needle. The needle makes it easy to push through the slits.
3. Going up: thread through the bottom washer, then up through the bottom book. Keep going up through each book, front covers up and spines facing the same way. Finish by going through the top washer.
4. Make the hanging loop above the top washer at the size you want.
5. Going down: thread back down through the top washer, each book in reverse order, and the bottom washer.
6. Tie a double knot under the bottom washer and trim the ends. The washers stop the knot pulling through and protect the ribbon at the top slot.
7. Twist the books slightly so every front cover peeks out.

## Single hanging book

The hanger books have no center slot. A pocket is cut into the top edge with a bar across it, like a belt loop.

1. Thread the ribbon down into one side of the pocket, under the bar and out the other side.
2. Knot the two ends above the book to make the loop.
3. The book hangs upright with the front cover facing out. Its wrap needs no slot cut.

## Changing the models

The models come from [`models/mini_book.scad`](../models/mini_book.scad), written in [OpenSCAD](https://openscad.org), a free app that builds 3D models from code. All the sizes are named settings at the top of the file. Run `models/make_models.sh v2` (pick any new tag) to export all six book variants with the tag in their names. Your earlier files are never overwritten.

For thick ribbon, open `ribbon_washer.scad` and set `hole_w = 2.5` and `hole_l = 7.5`.
