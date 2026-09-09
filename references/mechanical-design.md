# Mechanical Design Checks

Read and apply only the relevant sections. This reference does not require a comprehensive review for a simple CAD operation.

## Requirements and intent

For a production deliverable, distinguish:

- **provided:** data explicitly supplied by the user or an approved source;
- **derived:** a result calculated using a stated method;
- **assumed:** a provisional, visible, parametric value;
- **to be confirmed:** information that prevents a conclusion or release.

Connect geometry to function, interfaces, envelope, datums, material/process, and the success criterion. Ask for loads, environment, service life, standards, or tolerances only when they are genuinely needed for the deliverable. A conceptual model may remain explicitly incomplete.

## Robust modeling

- Separate requirement parameters, design decisions, and derived values.
- Distinguish functional mating, sealing, or guiding surfaces from free surfaces.
- Use stable master references, symmetries, and patterns; reduce dependencies on generated faces or edges.
- Consider tool access, workholding, inspection, and assembly when the process is known.
- Keep fillets, chamfers, and nonfunctional details at the end of the feature tree.
- Do not substitute commercial components without confirming their designation and revision.

## Tolerances and fits

For a drawing or functional interface:

1. identify measurable requirements and datums;
2. build the dimension chain in the functional direction;
3. choose tolerances compatible with the process and risk;
4. evaluate clearance or interference using dimensions, materials, temperature, and assembly conditions;
5. verify that the requirement can be inspected.

Do not implicitly mix ISO GPS and ASME Y14.5. Do not invent general tolerances, grades, surface finishes, or "typical" clearances: derive clearances from function, the tolerance stack-up, the process, and operating conditions.

## DFM by process

### Machining

Check stock and setups, tool access, cutter-compatible internal radii, depth, chip evacuation, thin walls, and complete hole/thread definitions.

### Additive manufacturing

Confirm the technology, material, orientation, and post-processing. Check anisotropy, supports, bridges, realistic minimum wall thicknesses, holes, enclosed cavities, and manifold meshes. Do not invent machine compensation or clearances.

### Sheet metal

Check uniform thickness, bend radii and reliefs, hole-to-bend distance, sequence, and collisions. Use a qualified K-factor or bend table; if neither is available, mark the flat pattern as not validated.

### Casting, molding, and plastics

Define the pull direction and parting line; check draft, radii, transitions, shrinkage, undercuts, and ejection. Keep the nominal part separate from mold compensation.

### Weldments

Check preparation and access, sequence, distortion, inspection, and subsequent machining. Do not size a weld from its CAD representation alone.

### Standard features and lead-ins

Use standardized holes, threads, and seats only against the applicable standard; distinguish through/blind, usable depth, counterbore, countersink, and thread engagement. Add lead-in chamfers or radii when they aid assembly or machining, sizing them from the actual fit rather than default values.

## Assemblies

- Define the fixed base, kinematic chain, and expected degrees of freedom.
- Check collisions throughout travel, minimum clearance, and assembly order.
- Consider fastener access, maintenance, tolerances, deflection, and temperature when relevant.
- Distinguish nominal contact, B-Rep interference, and behavior under load.

## Calculations and FEA

Every verification requires a physical model, load case, traceable material, boundary conditions, result, and acceptance criterion. Do not use one safety factor for different failure modes.

An FEA is preliminary without documented material, loads, constraints, contacts, mesh/convergence, and acceptance criterion. If inputs are insufficient, mark performance as `not verified`; do not infer it from geometry.

## Drawings

- Use the minimum number of views needed, plus sections or details that remove ambiguity.
- State projection, units, and scale; dimension from stable datums without duplication.
- Specify threads, holes, finishes, treatments, and edges according to the selected standard.
- After recomputing, check for empty views, broken references, legibility, and 2D/3D consistency.

A drawing is production-ready only when it contains enough approved information to manufacture and inspect the part.
