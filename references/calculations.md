# Calculations

## Procedure

1. Take the loads from the load cases. Use the worst one for each part.
2. Choose the command below. Replace the example numbers.
3. Run it. Copy the rows into your report. Read every `NOTE`.
4. `RESULT: NO` means the design fails. Change it. Do not change the limit.
5. `INPUT ERROR` means your input is wrong. Fix it. Do not guess the result.

Run commands from the skill folder. Options and units: `python scripts/mech.py beam --help`.
Cannot run code? Show each calculation step and mark every result `TO VERIFY`.

## Sections

`rect:b,h` | `round:d` | `tube:D,t` | `box:b,h,t` | `I:b,h,tw,tf` | `custom:A,Ix,Wx,Iy,Wy`

The load acts along **h**. Sizes in mm.

## Commands

Beam. Cases: `cantilever-end`, `cantilever-udl`, `simple-center`, `simple-udl`, `fixed-center`, `fixed-udl`. `udl` = distributed load. Force = total load.

```bash
python scripts/mech.py beam --case cantilever-end --force 1000 --length 500 --section rect:20,40 --E 210000 --Sy 235 --sf 2 --max_defl 2
```

Axial + bending + torsion + shear at one section:

```bash
python scripts/mech.py stress --section round:30 --axial 5000 --bending 200000 --torque 300000 --Sy 355 --sf 2 --Kt 1.5
```

Torsion and twist:

```bash
python scripts/mech.py torsion --section round:20 --torque 100000 --length 300 --G 81000 --Sy 355 --sf 2 --max_twist 2
```

Buckling. Ends: `fixed-free`, `pinned-pinned`, `fixed-pinned`, `fixed-fixed`.

```bash
python scripts/mech.py buckling --section tube:40,3 --force 10000 --length 1200 --ends pinned-pinned --E 210000 --Sy 235 --sf 3
```

Fatigue, non-welded parts:

```bash
python scripts/mech.py fatigue --smax 80 --smin=-80 --Kf 1.6 --Se 150 --Su 600 --Sy 355 --sf 1.5
```

Bolt group. Do this first when there is more than one bolt. It gives the load on each bolt. The plate is in the x-y plane:

```bash
python scripts/mech.py boltgroup --points "0,0;100,0;0,80;100,80" --shear_y=-500 --moment_x 150000
```

One preloaded bolt, the most loaded one. `share` = part of the tension that the bolt takes. Stiff steel plates in full contact: 0.3, as an `ASSUMPTION`. Gasket, soft plates, or not sure: 1.

```bash
python scripts/mech.py bolt --size 10 --grade 8.8 --tension 4000 --shear 800 --mu 0.12 --share 0.3 --sf 1.5
```

Pin, or bolt in bearing:

```bash
python scripts/mech.py pin --force 10000 --pin 12 --planes 2 --thickness 10 --width 40 --edge 20 --fork 6 --gap 1 --Sy_pin 640 --Sy 235 --sf 2
```

Fillet welds, static. The moment is carried by two parallel welds:

```bash
python scripts/mech.py weld --force 5000 --moment 500000 --count 2 --length 80 --throat 4 --distance 60 --Su 360 --beta 0.8 --sf 1.5
```

Temperature. Free part: `--gap`. Blocked part: `--E --Sy --sf`.

```bash
python scripts/mech.py thermal --alpha 12e-6 --length 1000 --dT 40 --gap 1
```

Tolerance stack. Gap = sum of signed sizes. Format `size:tol` or `size:upper/lower`:

```bash
python scripts/mech.py stack --dims=50:0.1,-49.5:0/-0.2 --min 0.2 --max 1
```

Section properties:

```bash
python scripts/mech.py section --section box:60,40,3
```

## Safety factor

Use the first one available:

1. the value in the applicable standard;
2. the value from the user;
3. the table below, written as an `ASSUMPTION`.

If failure can hurt someone, do not use the table: ask.

| Check | Minimum SF |
|---|---|
| Yield, ductile metal, known static load | 2 |
| Yield, uncertain load | 3 |
| Fracture, brittle material or casting (compare with Su) | 4 |
| Buckling | 3 |
| Fatigue, with corrected Se | 1.5 |
| Bolt yield, separation, slip | 1.5 |
| Fillet weld, static | 1.5 |

The script compares with yield. For a brittle material, put Su in place of Sy, include Kt, and do not use the shear rows.

No deflection limit given? Assume span/300 for a beam and length/150 for a cantilever. Write it as an `ASSUMPTION`.

## Materials

Use the supplier certificate or the standard. These are typical minimum values for a first calculation. Write them as an `ASSUMPTION`. Strength falls with thickness, and near welds in aluminium.

| Material | E MPa | Sy MPa | Su MPa | Density kg/dm³ | alpha 1/K |
|---|---:|---:|---:|---:|---:|
| Steel S235 (t ≤ 16) | 210000 | 235 | 360 | 7.85 | 12e-6 |
| Steel S355 (t ≤ 16) | 210000 | 355 | 470 | 7.85 | 12e-6 |
| Steel 42CrMo4 +QT (d 40 to 100) | 210000 | 650 | 900 | 7.85 | 12e-6 |
| Stainless 1.4301 / 304 | 200000 | 210 | 520 | 7.9 | 16e-6 |
| Aluminium 6082-T6 | 70000 | 250 | 290 | 2.70 | 23e-6 |
| Aluminium 5083-H111 | 70000 | 125 | 275 | 2.66 | 24e-6 |

Shear modulus G: steel 81000, stainless 77000, aluminium 26000 MPa.
Plastics and 3D prints: use the data sheet for the real temperature, print direction, and load duration. No data sheet: ask.

## Fatigue strength Se

- Use tested or standard data first.
- Machined steel, no weld, no corrosion, Su ≤ 800: first estimate `Se = 0.25 × Su`. Write it as an `ASSUMPTION`.
- Aluminium has no endless-life limit. Use the strength at the required number of cycles.
- Welds: use the detail class from a standard. Never use the `fatigue` command.

## Stress concentration

- Take Kt from a handbook or FEA.
- Small round hole in a wide plate in tension: Kt = 3 on the gross stress.
- Fatigue: use Kf. If unknown, use Kf = Kt.

## FEA

Use FEA when no command fits the shape. Report: material, loads, supports, contacts, mesh size.

1. Compare the reactions with the applied loads. They must be equal.
2. Compare with a simple hand calculation. If the difference is above 20 %, explain it.
3. Halve the mesh size. If the peak stress changes by more than 5 %, refine again.
4. Stress keeps growing at a sharp corner or a point support? It is not real. Model the radius and read the stress there.

## Sanity check

Before you accept a result, ask: is the order of magnitude possible? Did I use mm and not m, MPa and not GPa, N and not kg?
