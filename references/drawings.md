# Drawings and bill of materials

## Drawing standard

Use one standard: ISO or ASME. Never mix them. Not given? Follow the user's region and write it as an `ASSUMPTION`.

## Each part drawing needs

- title, part number, revision, scale, units, projection method
- material and its condition, for example `6082-T6`
- enough views and sections to understand the shape, no more
- every size once: none missing, none repeated
- dimensions from functional datums
- general tolerance, with its standard
- tight tolerances only on functional sizes
- holes: diameter, depth, quantity
- threads: size, depth, tolerance class if needed
- surface finish, edges, heat treatment, coating
- mass

## Tolerances

1. Find the gaps and fits that matter for the function.
2. Write the chain of sizes for each one.
3. Calculate it with `stack` in `scripts/mech.py`.
4. Choose fits from the standard tables. Do not write limits from memory.
5. Not sure? Write `TO VERIFY`.

## Assembly drawing needs

- a number for each part, matching the bill of materials
- overall size and mounting sizes
- tightening torques
- weld symbols, if there are welds
- assembly notes

## Bill of materials

`No. | part number | name | qty | material | standard or supplier code | mass kg | make/buy`

Count the parts in the CAD assembly. The quantities must be equal.

## After you create it

Open the final PDF or image. Check: no empty views, no overlapping text, readable sizes, values equal to the model.
