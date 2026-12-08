// Mini book for stacked-book ornament
// Printer: Bambu Lab P1S, PLA, 0.2 mm layers
// Print flat: bottom cover on the plate, no supports.

$fn = 64;

// ---- Book size (inches converted to mm) ----
book_len   = 2.25 * 25.4;   // 2.25 in = 57.15 mm, spine length (X)
book_depth = 1.5  * 25.4;   // 1.5 in  = 38.10 mm, cover width (Y)
book_thick = 0.375 * 25.4;  // 0.375 in =  9.525 mm, stack height (Z)

// ---- Construction ----
cover_t   = 0.8;   // top and bottom cover board thickness (4 layers at 0.2)
spine_t   = 1.0;   // spine wall thickness (Y), full height
page_inset = 1.0;  // pages recessed from cover edge on head, tail, fore-edge
taper_h    = 0.70; // height of the flare from the pages out to each cover. Removes the
                   // flat overhang under the top cover so it prints without supports.
                   // Angle from vertical = atan(page_inset / taper_h):
                   //   1.5 -> 33.7 deg, 1.2 -> 39.8 deg, 1.0 -> 45 deg, 0.70 -> 55 deg (current,
                   //   test printed on the thin book and it came out clean)
                   // Set to 0 for the old straight step.

// ---- Ribbon slot ----
// 1/4 in (6.35 mm) polyester ribbon, looped with both ends down = 2 layers through the stack.
ribbon_w   = 0.25 * 25.4;       // 6.35 mm
slot_len   = ribbon_w + 1.15;   // 7.5 mm, ribbon width + clearance
slot_wid   = 2.5;               // 2 layers of ribbon plus clearance. Print holes run small,
                                // so test-print one book before printing all five.

// ---- Single hanging book (hanger = true) ----
// No center slot. A pocket is cut into the head (top) edge of the page block, between the covers,
// with a bar across the middle, like a belt loop. Thread the ribbon down into one side, under the
// bar and out the other side, then knot the ends above to make the hanging loop.
// The ribbon lies flat with its width running cover to cover (7.9 mm room for 6.35 mm ribbon).
hanger   = false;
pocket_w = 14;     // pocket length across the cover width (Y)
pocket_d = 4.5;    // pocket depth into the pages from the head face (X)
bar_w    = 3;      // bar width (Y), centered
bar_t    = 2.5;    // bar thickness (X) at the head face. Ribbon gap under it = pocket_d - bar_t = 2.0 mm
bar_r    = 0.8;    // rounding on the bar's inner corners so the ribbon slides around it

page_h = book_thick - 2 * cover_t;   // page block height = 7.925 mm

// One flat slab of the page block outline, inset i from head, tail and fore-edge.
// The spine side (y = 0) is never inset.
module slab(i, z, t = 0.01) {
    translate([i, 0, z]) cube([book_len - 2 * i, book_depth - i, t]);
}

module page_block() {
    z0 = cover_t;                   // top face of the bottom cover
    z1 = book_thick - cover_t;      // underside of the top cover
    th = min(taper_h, page_h / 2 - 0.01);
    if (th <= 0) {
        translate([page_inset, 0, z0 - 0.01])
            cube([book_len - 2 * page_inset, book_depth - page_inset, page_h + 0.02]);
    } else {
        // bottom flare, widening toward the bottom cover (prints as a normal slope)
        hull() { slab(0, z0 - 0.01); slab(page_inset, z0 + th); }
        // straight middle
        hull() { slab(page_inset, z0 + th); slab(page_inset, z1 - th); }
        // top flare, widening toward the top cover (the part that used to overhang)
        hull() { slab(page_inset, z1 - th); slab(0, z1); }
    }
}

// Wedge that bevels the spine wall's inner face where the head and tail recesses end against it.
module spine_chamfer() {
    if (taper_h > 0) {
        e  = 0.01;
        z0 = cover_t - e;
        h  = book_thick - 2 * cover_t + 2 * e;
        translate([0, 0, z0]) linear_extrude(h)
            polygon([[0, spine_t - e], [0, spine_t], [page_inset, spine_t + taper_h],
                     [page_inset, spine_t - e]]);
        translate([0, 0, z0]) linear_extrude(h)
            polygon([[book_len, spine_t - e], [book_len, spine_t],
                     [book_len - page_inset, spine_t + taper_h],
                     [book_len - page_inset, spine_t - e]]);
    }
}

module book() {
    difference() {
        union() {
            // bottom cover
            cube([book_len, book_depth, cover_t]);
            // top cover
            translate([0, 0, book_thick - cover_t])
                cube([book_len, book_depth, cover_t]);
            // spine wall, full height, flat and flush with the covers (the spine sticker sits on it)
            cube([book_len, spine_t, book_thick]);
            // chamfer on the spine wall's inner face at the head and tail, so the recess has the
            // same bevel on the spine side as the flares on the top and bottom covers.
            // Vertical extrusion, so it prints with no overhang.
            spine_chamfer();
            // page block: recessed in the middle, tapering out to meet each cover
            page_block();
        }
        if (hanger) {
            // pocket in the head edge, between the covers only. Rounded U shape seen from the top:
            // each end curves down to the floor (radius pocket_d) so the ribbon slides in one side,
            // under the bar and out the other. Bar is added back with rounded inner corners.
            hx = book_len - page_inset;   // head face of the page block
            cy = book_depth / 2;
            r  = pocket_d;
            hw = pocket_w / 2;
            n  = 24;
            difference() {
                translate([0, 0, cover_t]) linear_extrude(book_thick - 2 * cover_t)
                    polygon(concat(
                        [[hx + page_inset + 1, cy - hw], [hx, cy - hw]],
                        // left end: quarter arc from the face down to the floor
                        [for (i = [1:n]) let(a = 90 * i / n)
                            [hx - r * sin(a), cy - (hw - r) - r * cos(a)]],
                        // right end: quarter arc from the floor back up to the face
                        [for (i = [0:n-1]) let(a = 90 - 90 * i / n)
                            [hx - r * sin(a), cy + (hw - r) + r * cos(a)]],
                        [[hx, cy + hw], [hx + page_inset + 1, cy + hw]]
                    ));
                // bar: square at the head face, rounded on the side the ribbon wraps under
                translate([0, 0, cover_t - 1]) linear_extrude(book_thick)
                    hull() {
                        translate([hx - 0.01, cy - bar_w / 2]) square([0.02 + 1, bar_w]);
                        translate([hx - bar_t + bar_r, cy - bar_w / 2 + bar_r]) circle(r = bar_r, $fn = 32);
                        translate([hx - bar_t + bar_r, cy + bar_w / 2 - bar_r]) circle(r = bar_r, $fn = 32);
                    }
            }
        } else {
            // rounded ribbon slot, centered in X and Y, long axis along the spine
            translate([book_len / 2, book_depth / 2, -1])
                hull() {
                    translate([-(slot_len - slot_wid) / 2, 0, 0])
                        cylinder(d = slot_wid, h = book_thick + 2);
                    translate([ (slot_len - slot_wid) / 2, 0, 0])
                        cylinder(d = slot_wid, h = book_thick + 2);
                }
        }
    }
}


book();
