# CAD

## Before you model

1. List the CAD commands you can really use.
2. Set units to mm.
3. Put the origin on the main axis, symmetry plane, or mounting face.
4. List the parameters: `name | value | unit | from R/A/calculation`.

## Build order

1. Parameters.
2. Main solid.
3. Mounting faces and interfaces.
4. Holes, slots, cuts.
5. Patterns and mirrors.
6. Fillets and chamfers last.

## Rules

- One component for each real part.
- Give clear names: `plate_thickness`, `hole_mount_M8`. Not `Sketch12`.
- Write each dimension once, as a parameter. Link the others with formulas.
- Constrain sketches fully.
- Attach features to origin planes and datums, not to generated edges or faces.
- Put a radius in loaded inner corners.
- Use supplier models for bought components. Write the exact part code.

## After each stage

1. Rebuild. Errors must be 0.
2. Count the solids. It must be the number you expect.
3. Measure the sizes you just made.
4. OK? Save. Not OK? Go back to the last good save.

A success message or a picture is not proof. Read the values back from the model.

## Assemblies

- Fix one base part.
- Check that each moving part has only the movements it needs.
- Run the interference check. Unwanted interference must be 0.
- Threads and press fits can show intended interference. List them.
- Moving parts: check the start, middle, and end positions, and the closest point.

## Final test

1. Change one main parameter up and down. The model must rebuild. Restore the value.
2. Export STEP. Import it again. Compare size, volume, and number of solids.
3. Read the mass, with the correct material assigned.

## Scripts

- Set the document, objects, and units explicitly.
- Make the script safe to run twice: no duplicate objects.
- Print the final measures.
- Same error twice? Change method. Do not run the same code again.
