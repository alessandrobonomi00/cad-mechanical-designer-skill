# 🛠️ CAD Mechanical Designer

A lightweight skill that guides an AI agent to work like a CAD designer, not just a geometry generator.

It is independent of the CAD software and connection method being used. Its instructions prioritize design intent, robust parametric structure, manufacturability, and verification proportional to risk.

## What it offers

- translation of requirements into verifiable geometry;
- deliberate selection of datums, parameters, and dependencies;
- a stable, editable feature sequence;
- CAD, dimensional, and functional checks;
- conditional guidance for DFM, tolerances, assemblies, and drawings;
- concise behavior suitable even for small AI models.

The skill does not replace engineering calculations, testing, approvals, or certifications.

## 📦 Installation

Download or clone this repository and place the entire `cad-mechanical-designer` folder in the skills directory used by your client. Keep `SKILL.md` and `references/` together because references are loaded only when relevant.

The format requires a client that can load `SKILL.md`-based skills. The operating instructions remain agnostic to the CAD system, MCP server, API, plugin, or automation being used.

## Usage

Invoke the skill explicitly if your client supports it:

```text
$cad-mechanical-designer Design a parametric bracket for this available space and verify its holes, wall thicknesses, and manufacturability.
```

It can also review an existing model:

```text
$cad-mechanical-designer Review this assembly, fix fragile dependencies, and check for interference and assembly sequence issues.
```

When available, provide dimensions, units, interfaces, material, manufacturing process, and final format. The skill limits clarification requests to information that would materially change the result.

## Structure

```text
cad-mechanical-designer/
├── SKILL.md
└── references/
    ├── cad-documentation.md
    └── mechanical-design.md
```

- `SKILL.md` contains the essential workflow.
- `references/mechanical-design.md` is consulted only for relevant in-depth guidance.
- `references/cad-documentation.md` defines optional documentation for work that requires traceability.

## Design principles

The skill avoids universal technical values and hidden assumptions. Clearances, tolerances, wall thicknesses, radii, and standardized details must be derived from function, process, and applicable standards. Outcomes are distinguished among CAD validity, manufacturability, engineering verification, and physical validation.

## License

Distributed under the MIT License. See [LICENSE](LICENSE).
