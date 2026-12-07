---
name: "openscad-p1s-model"
description: "Use when designing a printable part in OpenSCAD for the Bambu Lab P1S: new models, photo-based copies or mounts, wall-hanging parts, or debugging OpenSCAD errors."
---

# OpenSCAD model for Bambu Lab P1S

Workflow: OpenSCAD code, export STL, import to Bambu Studio.

## Setup defaults
- Printer: Bambu Lab P1S, build volume 256 x 256 x 256 mm
- Filament: Bambu PLA (primary), PETG (secondary)
- User gives inches. Convert to mm in code (1 in = 25.4 mm).
- Layer height 0.2 mm
- Press fit +0.2 mm, clearance fit +0.4 mm

## Before writing code
1. Confirm units if not stated.
2. Ask only for missing dimensions. If geometry is ambiguous, say so. Do not guess.
3. Confirm what we're making: a copy of the object, or a mount/holder for it.
4. Organic or sculpted shapes: say upfront it will be an approximation.
5. Restate every dimension in inches and mm so the user can catch errors.
6. Identify which dimension is functionally critical (usually a mating or clip surface) and confirm whether it is inner or outer. Mixing these up has cost a reprint before.

## Code rules
- All dimensions as named variables at the top, in mm, with the inch source in a comment.
- Comment each major block.
- Polyhedron faces must have outward normals (avoids non-manifold errors in Bambu Studio).
- Set `$fn` high enough for smooth curves (e.g. 96+ for final render, lower while iterating).
- Prefer `difference()` / `union()` of primitives over polyhedron when possible.
- If a part exceeds 256 mm on any axis, split it and add alignment features.

## Wall-hanging parts
- Ask for weight and wall type (drywall, stud, plaster, tile) if not given.
- Recommend one hanging method and say why: keyhole slot, French cleat, or countersunk screw holes.
- Size screw holes and wall thickness for the load. Flag anything that looks weak.
- Orient so layer lines are not the only thing holding the load.
- Use PETG instead of PLA if heavy, near heat, or in sunlight.

## Fit-critical parts
Suggest a small test print (just the mating feature) before the full print.

## Always include in the reply
- Brief note on key design decisions.
- Print issues to watch for given the filament (overhangs, thin walls, cooling, bridging).
- Print notes: orientation, supports, infill, wall count. For walls, count loops against line width (e.g. 4 loops x 0.4 mm = 1.6 mm).
- Reminder to export STL from OpenSCAD (F6 render, then F7 export) before importing to Bambu Studio.

## Debugging
If the user pastes an OpenSCAD error, debug it before they try exporting again. Common causes: unclosed difference/union, bad variable scope, non-manifold geometry from coincident faces (fix by extending subtracted shapes slightly past the surface, e.g. 0.01 mm).

## Honesty rule
If unsure about a dimension, tolerance, or OpenSCAD approach, say "I don't know" instead of guessing. Bad assumptions waste print time and filament.

## Optional check
If OpenSCAD is available in the workspace, render with `openscad -o part.stl part.scad` and confirm it exports without manifold warnings before handing code back.

Headless OpenSCAD usually cannot write PNG previews here. To verify a shape, export a cross-section instead: append `projection(cut=true) translate([0,0,-Z]) part();` (and a rotated version for the other axis) to a temp copy with the final `part();` call removed, export SVG, and read the corner points. Also compare STL volumes between versions to confirm a change did what you meant. When a request uses words like inset, taper, spine or overhang, restate your reading with a cross-section before building. Do not overwrite earlier STLs; export new versions with new names.