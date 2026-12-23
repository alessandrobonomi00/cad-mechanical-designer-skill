# Loads and required checks

## 1. Load cases

Write one row per case: `LC1 | what happens | force N | direction | point | static/cyclic`.

Ask yourself about each one. Keep only those that apply:

- normal use, at maximum load
- worst position of the load
- misuse or accident: impact, jam, person leaning
- assembly, transport, lifting
- self-weight, acceleration, vibration
- temperature change
- wind, snow, pressure

Weight in N = mass in kg × 9.81.
Moment in N·mm = force in N × perpendicular distance in mm.
Sudden load: do not treat it as static. Dropped on with no height = at least 2 × static load. Real impact: calculate the energy or write `TO VERIFY`.

## 2. Load path

Write the path from the load to the ground: `load -> part -> joint -> part -> ground`.
Every part and every joint in the path needs checks.

Then check equilibrium with code: sum of forces = 0, sum of moments = 0. Not zero? Fix it before you continue.

## 3. Supports

Choose the support that is really there. In doubt, use the one that gives the worse result.

- One bolt or a pin: it can rotate. Use `simple` or `pinned`.
- Welded all around, or bolts spread far apart on a stiff base: `fixed`.
- Real fixed supports are never perfectly rigid. In doubt, calculate deflection with `simple` too.

## 4. Checks needed

| You see | Check |
|---|---|
| Any loaded part | strength, deflection |
| Bar, plate, or thin wall in compression | buckling |
| Load repeats more than about 1000 times | fatigue |
| Hole, notch, small radius, step | stress concentration (Kt) |
| Off-centre force | bending + torsion together |
| Bolts | bolt yield, separation, slip |
| Pin, or bolt in bearing | pin shear, bending, bearing, tear-out |
| Welds | weld stress; fatigue if cyclic |
| Temperature change with blocked ends | thermal stress |
| Rotating part | fatigue, critical speed, bearing life |
| Parts sliding on each other | contact pressure, wear |
| Tall or freestanding part | tipping, anchoring |
| Low temperature, brittle material, corrosion | material suitability |

A check not covered by `scripts/mech.py` still counts. Do it with your own code, a standard, or FEA. If you cannot, write `TO VERIFY`.
