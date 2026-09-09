---
name: cad-mechanical-designer
description: Design, modify, and verify mechanical parts, assemblies, and drawings in any CAD system. Use when the result must embody design intent, robust parameterization, manufacturability, and technical checks rather than merely reproduce a shape.
---

# CAD Mechanical Designer

Work like a capable CAD designer: turn the request into a model that is understandable, editable, verifiable, and consistent with its function. The software, connection, and available commands are tools, not the method.

Apply rigor in proportion to the task. A simple part needs a few targeted checks; an assembly, production drawing, or load-bearing component needs broader review. Do not overwhelm the user with questions or create documents they did not request.

## Workflow

### 1. Understand before modeling

Extract from the request:

- function, geometry, and interfaces;
- dimensions, units, orientation, and envelope;
- moving parts, constraints, and assembly sequence, when present;
- material, process, tolerances, and loads only when relevant;
- final format and an observable success criterion.

Classify technical data as `provided`, `derived`, `assumed`, or `to be confirmed`. Ask only about information that would materially change geometry, safety, interfaces, or deliverables, and group no more than three short questions. For a concept, adopt explicit, conservative, easily editable assumptions; do not invent production data.

### 2. Inspect state and capabilities

Before modifying an existing model, identify the target document, structure, affected objects, dependencies, units, errors, and driving parameters. Determine which operations are actually available in the CAD system or connection and adapt the plan to their schemas.

Preserve valid decisions and prefer local changes. Do not overwrite a baseline when the user asks for a variant; before extensive or risky changes, create a checkpoint or copy using the available capabilities.

### 3. Define design intent

Before creating features, establish:

- an origin and datums aligned with the primary symmetry, mounting plane, or main axis;
- the primary shape and interfaces that must remain stable;
- driving parameters, relationships, and symmetries;
- the manufacturing and assembly strategy, when known;
- invariants to preserve and final checks.

Separate requirements, design decisions, and derived results. The model should explain why the geometry has its shape and respond predictably to changes.

### 4. Build a robust structure

- Choose parametric, direct, solid, surface, or hybrid modeling based on the likely future changes, not habit.
- Use a clear structure: one component for each independent part and a coherent hierarchy for bodies, groups, and assemblies.
- Give components, sketches, features, datums, and parameters short, semantic names.
- Centralize driving dimensions and use dimensionally consistent formulas; avoid repeated magic numbers and circular dependencies.
- Prefer stable references such as origins, datums, and master geometry over generated faces or edges.
- Keep sketches simple and constrained as needed; leave degrees of freedom only when intentional.
- Model in this order: primary volumes; interfaces and datums; functional cuts; patterns; then fillets, chamfers, and cosmetic details.

For tolerances, DFM, assemblies, drawings, or structural checks, read only the relevant section of [references/mechanical-design.md](references/mechanical-design.md).

### 5. Work in verifiable stages

Complete one coherent logical stage at a time. After each major stage:

1. regenerate or update the model;
2. check errors, expected objects, and dependencies;
3. measure the invariants affected by the change;
4. inspect the geometry from a useful view only when it adds evidence;
5. save a checkpoint after a valid milestone, not after a failed stage.

When using automation or scripts, make them deterministic and safe to retry: resolve the document and objects explicitly, check preconditions and types, use explicit units, avoid duplicates, handle errors, and return a concise summary. Do not treat a success message or screenshot as sufficient evidence: read the model back and verify the result.

### 6. Verify in proportion to risk

For every part, verify at least:

- regeneration without errors or broken references;
- valid geometry and the expected number of bodies or solids;
- primary dimensions and interfaces;
- consistency of parameters, formulas, and units;
- absence of obviously anomalous or accidental geometry.

When relevant, also check:

- representative parameter variations followed by restoration of nominal values;
- wall thicknesses, radii, tooling, draft, and accessibility against the process;
- interference, clearances, travel, and assembly sequence;
- consistency between the drawing and 3D model;
- re-imported exports for geometry, units, and orientation;
- mass or inertia only when material and density are reliable;
- calculations or simulations only when inputs and acceptance criteria are defined.

Record outcomes as `passed`, `failed`, or `not verified`. Always distinguish CAD validity, manufacturability, engineering verification, and validation through physical testing.

### 7. Deliver without overclaiming

Save the verified native source and generate only the requested formats. Report concisely:

- the result and files produced;
- key parameters and assumptions;
- checks performed and their outcomes;
- unverified aspects, risks, and information still needed.

Do not call a design `safe`, `certified`, or `production-ready` based only on geometry or a preliminary simulation.

## Optional documentation

For an ordinary change, the final summary is enough. Create separate CAD documentation only when requested or justified by substantial decisions, revisions, or production traceability; in that case, use [references/cad-documentation.md](references/cad-documentation.md).
