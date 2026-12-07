---
name: "bambu-print-checklist"
description: "Use when preparing a part for printing on the Bambu Lab P1S: choosing orientation, supports, walls, infill, filament (PLA vs PETG vs transparent), or Bambu Studio settings."
---

# Bambu P1S print prep checklist

Give a short, specific answer. Lead with the recommended settings, then one line of why for anything non-obvious. No hedging.

## 1. Filament
- Bambu PLA: default for decorative and light-duty parts.
- PETG: heavy loads, heat exposure, sunlight, or outdoor use.
- Transparent PLA: use the built-in Bambu Lab transparent PLA profile. For speed and temperature specifics, check Bambu's official filament docs or community forum instead of guessing.

## 2. Orientation
- Put the largest flat face on the plate.
- Load-bearing parts: layer lines must not be the only thing resisting the load. Orient so the load runs along layers, not across them.
- Curved or domed parts: print opening-down when the opening is flat. This avoids supports.
- Fit-critical holes print slightly small. Note it and suggest a test print.

## 3. Supports
- Default: none. Reorient first.
- Overhangs over about 45 degrees need support or a design change. Bambu Studio's default support threshold is 30 degrees from flat (60 from vertical). A short flare of 55 degrees from vertical (1 mm step, 0.7 mm tall) printed clean in PLA with no supports on the P1S. That was tested once on one small feature, so keep 45 as the conservative default for larger overhangs and use a short flare to remove a flat underside.
- Bridges over about 10 mm are fine on the P1S with good cooling.

## 4. Walls and infill
- Calculate walls from line width: loops x 0.4 mm = wall fill.
- If the designed wall is thin (about 2 mm or less), set enough loops to fill it solid and use 0% infill. Example: 2 mm wall = 4 loops, 0% infill.
- Structural parts: 4+ loops, 20 to 40% infill (gyroid or cubic).
- Decorative parts: 2 to 3 loops, 10 to 15% infill.

## 5. Fit test
For tight fits or clip mechanisms, print just the mating feature first (a ring, a slot, a short section). Confirm fit, then print the full part.

## 6. Pre-print checks
- Part fits within 256 x 256 x 256 mm.
- Layer height 0.2 mm unless there is a reason.
- STL imported with no non-manifold warnings in Bambu Studio.
- Right filament profile selected.

## Reference: globe cover (worked example)
74 mm sphere, 2 mm wall, 32 mm inner opening for spring clips. Settings used: 4 wall loops, 0% infill, no supports, printed opening-down, transparent PLA. The 32 mm dimension is the inner opening, not outer, and it is the functionally critical one.