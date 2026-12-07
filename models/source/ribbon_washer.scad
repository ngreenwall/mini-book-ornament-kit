// Ribbon washer for the mini book ornament stack
// Sits under the bottom book. Both ribbon strands pass through the slot,
// and the knot goes underneath. Print flat, no supports.
// Printer: Bambu Lab P1S, PLA, 0.2 mm layers

$fn = 96;

washer_d = 14;     // outer diameter, bigger than the book slot (2.5 x 7.5 mm) so it can't slip in
washer_t = 2.0;    // thickness (10 layers at 0.2)
edge_c   = 0.4;    // 45 degree chamfer on the outer top edge (the bottom stays flat on the plate)

// Slot: slightly smaller than the book slot (2.5 x 7.5 mm) so the knot can't pull through.
// Printed holes run about 0.1 to 0.2 mm small. For thick ribbon (grosgrain, velvet),
// set hole_w = 2.5 and hole_l = 7.5 to match the book.
hole_w = 2.2;      // across the slot
hole_l = 7.2;      // along the slot (ribbon width 6.35 mm + clearance)

module washer() {
    difference() {
        // body with chamfered top edge
        union() {
            cylinder(d = washer_d, h = washer_t - edge_c);
            translate([0, 0, washer_t - edge_c])
                cylinder(d1 = washer_d, d2 = washer_d - 2 * edge_c, h = edge_c);
        }
        // rounded slot, long axis along X
        translate([0, 0, -1]) hull() {
            translate([-(hole_l - hole_w) / 2, 0, 0]) cylinder(d = hole_w, h = washer_t + 2);
            translate([ (hole_l - hole_w) / 2, 0, 0]) cylinder(d = hole_w, h = washer_t + 2);
        }
    }
}

washer();
