# Manufacturing and assembly

Read "All parts", your process, and "Assembly".
The limits below are starting values. The supplier's limits win. Write each one you use as an `ASSUMPTION`.

## All parts

- Can it be made from a standard bar, plate, tube, or profile?
- Can each surface be reached by the tool?
- Can the part be held while it is made?
- Can each critical size be measured?
- Is every tight tolerance needed for the function? If not, loosen it.

## Machining

- Inner vertical corners need a radius. Make it larger than the cutter radius.
- Pocket depth: at most 4 × cutter diameter.
- Drilled hole depth: at most 5 × diameter with standard drills.
- Blind threaded hole: drill deeper than the thread.
- Use few setups and few different tools.

## Sheet metal

- Same thickness everywhere.
- Inner bend radius: at least the thickness. Hard alloys need more.
- Hole edge to bend: at least 2 × thickness + bend radius.
- Add reliefs where a bend ends inside the sheet.
- Flat pattern: use the K-factor from the shop. Missing? Write `TO VERIFY`.

## Welding

- Can the torch reach the weld?
- Use weldable materials. Check that they can be welded together.
- Expect distortion. Machine precise faces after welding.
- Do not put welds where the stress is highest.

## 3D printing

- Load across the layers is the weakest direction. Turn the part to avoid it.
- Avoid overhangs above 45° or plan supports.
- No closed cavities that trap powder, resin, or supports.
- Wall and gap limits: use the values for the real machine and material.

## Casting and molding

- Define the parting line and the pull direction.
- Add draft on faces along the pull direction.
- Keep walls uniform. Use radii and gradual changes.
- Avoid undercuts.
- Ask the supplier for shrinkage and minimum wall.

## Assembly

- Write the assembly order: 1, 2, 3...
- Can each screw go in, and can the tool reach it?
- Use few screw types. Use standard sizes and lengths.
- Screw into steel: thread engagement at least 1 × diameter. Into aluminium: at least 2 × diameter.
- Clearance hole for screws, medium fit: M4 4.5 | M5 5.5 | M6 6.6 | M8 9 | M10 11 | M12 13.5 | M16 17.5 mm.
- Vibration? Define how screws are locked.
- Can the part be mounted the wrong way? Prevent it or mark it.
- Different metals in a wet place? Isolate or coat them.
- Can worn parts be replaced?
