# 🛠️ CAD Mechanical Designer

A skill that makes an AI agent work like a mechanical and structural engineer: requirements, loads, concept, calculations, CAD, drawings, and review.

It is written for **small models**, and stronger models can use it too. It does not depend on any AI vendor, company, CAD system, or connection method.

## Why it suits small models

- **Short orders.** One instruction per line, with numbers where possible.
- **Fixed formats.** The agent fills in tables and does not have to invent a structure.
- **Hard stops.** It asks when critical data is missing and waits for approval of the concept.
- **Tested formulas.** `scripts/mech.py` does the common calculations, so the model only chooses the check and enters the data.
- **Little context.** `SKILL.md` is short. Each step opens one small file.
- **No endless loops.** Corrections stop after 3 rounds.

## 📦 Installation

Place this folder, named `cad-mechanical-designer`, in the skills directory of your client. Keep `references/` and `scripts/` next to `SKILL.md`.

If your agent does not support skills, use the content of `SKILL.md` as its instructions and give it access to the other files.

The calculator needs Python 3.8 or later and no packages. CAD work needs an agent connected to a CAD system.

## Usage

```text
Design a steel wall bracket for a 500 N static load, 300 mm from the wall, fixed with 4 M8 bolts.
```

```text
Review this assembly: check strength, interference, drawings, and bill of materials.
```

Give loads, sizes, interfaces, material, process, and required files when you know them. This avoids questions.

## Calculator

| Command | Checks |
|---|---|
| `beam` | bending, shear, deflection |
| `stress` | combined axial, bending, torsion, shear |
| `torsion` | stress, twist |
| `buckling` | Euler and Johnson columns |
| `fatigue` | Goodman, non-welded parts |
| `boltgroup` | load on each bolt from forces and moments |
| `bolt` | yield, separation, slip, tightening torque |
| `pin` | shear, bending, bearing, net tension, tear-out |
| `weld` | static fillet welds |
| `thermal` | growth, blocked stress |
| `stack` | worst-case and statistical tolerances |
| `section` | area, inertia, section moduli |

```bash
python scripts/mech.py beam --case simple-center --force 2000 --length 800 --section box:40,60,3 --E 210000 --Sy 235 --sf 2 --max_defl 3
```

The output is a ready-made table with `OK` or `NO`. Units are mm, N, and MPa.

## Best results with a small model

A compact prompt does not replace reasoning ability. A small model suits guided modeling, bills of materials, and checklists. It is risky for load cases, concept choice, and failure modes.

- Give it one step or one part at a time.
- Use a stronger model or an engineer for **loads (2), concept (3), and final review (8)**. They use few tokens, and mistakes there cost the most.
- `references/job-sheet.md` has the project file and the handover form.

## Structure

```text
cad-mechanical-designer/
├── SKILL.md                  workflow
├── references/
│   ├── loads.md              load cases, supports, required checks
│   ├── calculations.md       commands, safety factors, materials, FEA
│   ├── cad.md                modeling rules and checks
│   ├── manufacturing.md      limits by process, assembly
│   ├── drawings.md           drawings, tolerances, bill of materials
│   ├── review.md             independent review
│   └── job-sheet.md          project file, handover between agents
├── scripts/mech.py           calculator
└── tests/test_mech.py        calculator and documentation tests
```

Run the tests:

```bash
python -m unittest discover tests
```

## Limits

Calculations are preliminary. The skill does not replace applicable standards, physical tests, certification, or review by a qualified engineer.

## License

Distributed under the MIT License. See [LICENSE](LICENSE).
