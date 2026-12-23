#!/usr/bin/env python3
"""Preliminary mechanical checks. Python 3.8+, standard library only.

Units: mm, N, MPa, N*mm, degC. Convert every input first.
Every check prints: check | formula | data | result | limit | SF | OK/NO
Exit code: 0 = calculation done (read RESULT, it can be NO), 2 = bad input.

Sections (load acts along h):
  rect:b,h   round:d   tube:D,t   box:b,h,t   I:b,h,tw,tf   custom:A,Ix,Wx,Iy,Wy

Help: python mech.py <command> --help
"""
import argparse
import math
import sys

CASES = {  # case: (moment, shear, deflection) coefficients; force = TOTAL load
    "cantilever-end": (1, 1, 1 / 3),
    "cantilever-udl": (1 / 2, 1, 1 / 8),
    "simple-center": (1 / 4, 1 / 2, 1 / 48),
    "simple-udl": (1 / 8, 1 / 2, 5 / 384),
    "fixed-center": (1 / 8, 1 / 2, 1 / 192),
    "fixed-udl": (1 / 12, 1 / 2, 1 / 384),
}
ENDS = {"fixed-free": 2.1, "pinned-pinned": 1.0, "fixed-pinned": 0.8, "fixed-fixed": 0.65}
# Coarse thread tensile stress areas, mm2 (ISO 898-1)
BOLT_AREA = {3: 5.03, 4: 8.78, 5: 14.2, 6: 20.1, 8: 36.6, 10: 58.0, 12: 84.3, 14: 115,
             16: 157, 18: 192, 20: 245, 22: 303, 24: 353, 27: 459, 30: 561, 33: 694, 36: 817}
# Minimum yield / 0.2 % proof stress, MPa (ISO 898-1, ISO 3506-1)
BOLT_YIELD = {"4.6": 240, "5.6": 300, "8.8": 640, "10.9": 940, "12.9": 1100,
              "A2-70": 450, "A4-70": 450, "A2-80": 600, "A4-80": 600}
SHEAR = 1 / math.sqrt(3)  # von Mises shear yield / tensile yield


class InputError(ValueError):
    pass


def number(text):
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a number")
    if not math.isfinite(value):
        raise argparse.ArgumentTypeError("value must be finite")
    return value


def positive(text):
    value = number(text)
    if value <= 0:
        raise argparse.ArgumentTypeError("value must be greater than 0")
    return value


def nonneg(text):
    value = number(text)
    if value < 0:
        raise argparse.ArgumentTypeError("value must be 0 or greater")
    return value


def fmt(value):
    """Four significant digits, without 1e+04 notation for everyday values."""
    if math.isinf(value):
        return "inf"
    text = f"{value:.4g}"
    return f"{float(text):.0f}" if 1e4 <= abs(value) < 1e9 else text


def ratio(limit, value):
    return math.inf if value == 0 else limit / abs(value)


class Section:
    """A, Ix, Wx, Iy, Wy; Wt, J = torsion or None; av = peak shear stress / shear force."""

    def __init__(self, text):
        kind, _, rest = text.partition(":")
        sizes = {"rect": 2, "round": 1, "tube": 2, "box": 3, "I": 4, "custom": 5}
        if kind not in sizes:
            raise InputError(f"unknown section '{kind}'. Use: {', '.join(sizes)}")
        try:
            v = [positive(x) for x in rest.split(",")]
        except argparse.ArgumentTypeError as err:
            raise InputError(f"section '{text}': {err}")
        if len(v) != sizes[kind]:
            raise InputError(f"section '{kind}' needs {sizes[kind]} values, got {len(v)}")
        self.kind, self.text = kind, text
        self.Wt = self.J = self.av = self.h = None
        getattr(self, "_" + kind)(*v)

    def _rect(self, b, h):
        self.A, self.h = b * h, h
        self.Ix, self.Iy = b * h**3 / 12, h * b**3 / 12
        self.Wx, self.Wy = b * h**2 / 6, h * b**2 / 6
        self.av = 1.5 / self.A
        lo, hi = min(b, h), max(b, h)
        self.Wt = hi * lo**2 / (3 + 1.8 * lo / hi)
        self.J = hi * lo**3 * (1 / 3 - 0.21 * lo / hi * (1 - lo**4 / (12 * hi**4)))

    def _round(self, d):
        self._ring(d, 0)
        self.av = 4 / 3 / self.A

    def _tube(self, D, t):
        if 2 * t >= D:
            raise InputError("tube: wall t must be less than D/2")
        self._ring(D, D - 2 * t)
        ro, ri = D / 2, D / 2 - t
        self.av = 4 / 3 * (ro**2 + ro * ri + ri**2) / (ro**2 + ri**2) / self.A

    def _ring(self, D, d):
        self.h = D
        self.A = math.pi * (D**2 - d**2) / 4
        self.Ix = self.Iy = math.pi * (D**4 - d**4) / 64
        self.Wx = self.Wy = 2 * self.Ix / D
        self.J, self.Wt = 2 * self.Ix, 4 * self.Ix / D

    def _box(self, b, h, t):
        if 2 * t >= min(b, h):
            raise InputError("box: wall t must be less than half the smaller side")
        bi, hi = b - 2 * t, h - 2 * t
        self.A, self.h = b * h - bi * hi, h
        self.Ix, self.Iy = (b * h**3 - bi * hi**3) / 12, (h * b**3 - hi * bi**3) / 12
        self.Wx, self.Wy = 2 * self.Ix / h, 2 * self.Iy / b
        q = b * h**2 / 8 - bi * hi**2 / 8  # first moment of the half section
        self.av = q / (self.Ix * 2 * t)
        am = (b - t) * (h - t)
        self.Wt, self.J = 2 * am * t, 4 * am**2 * t / (2 * (b + h - 2 * t))

    def _I(self, b, h, tw, tf):
        if 2 * tf >= h or tw >= b:
            raise InputError("I: needs 2*tf < h and tw < b")
        hi = h - 2 * tf
        self.A, self.h = 2 * b * tf + hi * tw, h
        self.Ix = (b * h**3 - (b - tw) * hi**3) / 12
        self.Iy = (2 * tf * b**3 + hi * tw**3) / 12
        self.Wx, self.Wy = 2 * self.Ix / h, 2 * self.Iy / b
        q = b * tf * (h - tf) / 2 + tw * hi**2 / 8
        self.av = q / (self.Ix * tw)

    def _custom(self, A, Ix, Wx, Iy, Wy):
        self.A, self.Ix, self.Wx, self.Iy, self.Wy = A, Ix, Wx, Iy, Wy
        self.h = 2 * Ix / Wx

    def torsion(self):
        if self.Wt is None:
            raise InputError(f"torsion is not supported for section '{self.kind}'")
        return self.Wt, self.J


class Report:
    def __init__(self):
        self.rows, self.notes, self.ok = [], [], True

    def add(self, name, formula, data, result, limit, unit, sf=None, required=None):
        """With sf: OK if sf >= required. Without sf: OK if result <= limit."""
        ok = sf >= required if sf is not None else result <= limit
        self.ok = self.ok and ok
        sf_text = "-" if sf is None else f"{fmt(sf)} (min {fmt(required)})"
        self.rows.append([name, formula, data, f"{fmt(result)} {unit}",
                          f"{fmt(limit)} {unit}", sf_text, "OK" if ok else "NO"])

    def show(self):
        if self.rows:
            print("| check | formula | data | result | limit | SF | OK/NO |")
            print("|---|---|---|---|---|---|---|")
            for row in self.rows:
                print("| " + " | ".join(row) + " |")
        for note in self.notes:
            print("NOTE: " + note)
        if self.rows:
            print("RESULT: " + ("OK" if self.ok else "NO"))


def cmd_section(a, r):
    s = Section(a.section)
    print(f"A={fmt(s.A)} mm2, Ix={fmt(s.Ix)} mm4, Wx={fmt(s.Wx)} mm3, "
          f"Iy={fmt(s.Iy)} mm4, Wy={fmt(s.Wy)} mm3")
    if s.J:
        print(f"J={fmt(s.J)} mm4, Wt={fmt(s.Wt)} mm3")


def check_modulus(E, r):
    if E < 1000:
        r.notes.append(f"E={fmt(E)} MPa is very low. Steel is 210000 MPa, not 210. Check units.")


def cmd_beam(a, r):
    s = Section(a.section)
    km, kv, kd = CASES[a.case]
    M, V = km * a.force * a.length, kv * a.force
    data = f"{a.case}, F={fmt(a.force)} N, L={fmt(a.length)} mm, {s.text}"
    sigma = a.Kt * M / s.Wx
    r.add("bending", "Kt*M/Wx", f"{data}, M={fmt(M)} Nmm, Kt={fmt(a.Kt)}",
          sigma, a.Sy, "MPa", ratio(a.Sy, sigma), a.sf)
    if s.av:
        tau = V * s.av
        r.add("shear", "V*Q/(I*t)", f"V={fmt(V)} N", tau, SHEAR * a.Sy, "MPa",
              ratio(SHEAR * a.Sy, tau), a.sf)
    else:
        r.notes.append("shear not checked for a custom section.")
    defl = kd * a.force * a.length**3 / (a.E * s.Ix)
    r.add("deflection", f"{kd:.4g}*F*L^3/(E*Ix)", f"E={fmt(a.E)} MPa, Ix={fmt(s.Ix)} mm4",
          defl, a.max_defl, "mm")
    check_modulus(a.E, r)
    if a.length < 10 * s.h:
        r.notes.append("short beam (L < 10*h): real deflection is larger. Confirm with FEA.")
    if s.kind in ("I", "rect", "custom") and s.Ix > s.Iy:
        r.notes.append("lateral-torsional buckling is not checked.")
    r.notes.append("self-weight is not included. Add it to the force if relevant.")


def cmd_stress(a, r):
    s = Section(a.section)
    sigma = a.Kt * (abs(a.axial) / s.A + abs(a.bending) / s.Wx + abs(a.bending_y) / s.Wy)
    tau = 0.0
    if a.torque:
        tau += abs(a.torque) / s.torsion()[0]
    if a.shear:
        if not s.av:
            raise InputError("shear is not supported for a custom section")
        tau += abs(a.shear) * s.av
    vm = math.sqrt(sigma**2 + 3 * tau**2)
    r.add("combined stress", "sqrt(sigma^2+3*tau^2)",
          f"{s.text}, sigma={fmt(sigma)}, tau={fmt(tau)} MPa, Kt={fmt(a.Kt)}",
          vm, a.Sy, "MPa", ratio(a.Sy, vm), a.sf)
    r.notes.append("peaks are added at one point: conservative. Buckling is a separate check.")


def cmd_torsion(a, r):
    s = Section(a.section)
    Wt, J = s.torsion()
    tau = a.Kt * a.torque / Wt
    r.add("torsion", "Kt*T/Wt", f"T={fmt(a.torque)} Nmm, {s.text}, Kt={fmt(a.Kt)}", tau,
          SHEAR * a.Sy, "MPa", ratio(SHEAR * a.Sy, tau), a.sf)
    twist = math.degrees(a.torque * a.length / (a.G * J))
    r.add("twist", "T*L/(G*J)", f"L={fmt(a.length)} mm, G={fmt(a.G)} MPa, J={fmt(J)} mm4",
          twist, a.max_twist, "deg")
    check_modulus(a.G, r)


def cmd_buckling(a, r):
    s = Section(a.section)
    imin, k = min(s.Ix, s.Iy), ENDS[a.ends]
    slender = k * a.length / math.sqrt(imin / s.A)
    limit = math.sqrt(2 * math.pi**2 * a.E / a.Sy)
    if slender >= limit:
        name, formula = "buckling (Euler)", "pi^2*E*A/lambda^2"
        crit = math.pi**2 * a.E * s.A / slender**2
    else:
        name, formula = "buckling (Johnson)", "A*Sy*(1-Sy*lambda^2/(4*pi^2*E))"
        crit = s.A * a.Sy * (1 - a.Sy * slender**2 / (4 * math.pi**2 * a.E))
    r.add(name, formula, f"{s.text}, L={fmt(a.length)} mm, {a.ends}, K={fmt(k)}, "
          f"lambda={fmt(slender)}", a.force, crit, "N", ratio(crit, a.force), a.sf)
    check_modulus(a.E, r)
    r.notes.append("centred load on a straight bar. Eccentric load or thin walls need more checks.")


def cmd_fatigue(a, r):
    if a.smax < a.smin:
        raise InputError("smax must be greater than or equal to smin")
    amp, mean = a.Kf * (a.smax - a.smin) / 2, max((a.smax + a.smin) / 2, 0)
    use = amp / a.Se + mean / a.Su
    r.add("fatigue (Goodman)", "Kf*sa/Se+sm/Su",
          f"sa={fmt(amp)} (with Kf={fmt(a.Kf)}), sm={fmt(mean)}, Se={fmt(a.Se)}, "
          f"Su={fmt(a.Su)} MPa", use, 1, "", ratio(1, use), a.sf)
    peak = max(abs(a.smax), abs(a.smin))
    r.add("yield at peak", "max(abs(s))", f"smax={fmt(a.smax)}, smin={fmt(a.smin)} MPa",
          peak, a.Sy, "MPa", ratio(a.Sy, peak), a.sf)
    r.notes.append("Se must be the CORRECTED fatigue strength. Not valid for welds.")


def cmd_bolt(a, r):
    if a.size not in BOLT_AREA:
        raise InputError(f"M{a.size} not in table. Use: {', '.join(map(str, BOLT_AREA))}")
    if not a.tension and not a.shear:
        raise InputError("give --tension and/or --shear (load on ONE bolt)")
    if a.shear and a.mu is None:
        raise InputError("--shear needs --mu (friction between the plates)")
    if a.share > 1:
        raise InputError("--share must be between 0 and 1")
    if a.scatter >= 1:
        raise InputError("--scatter must be less than 1 (0.25 = +/-25 %)")
    As, Sy = BOLT_AREA[a.size], BOLT_YIELD[a.grade]
    F0 = a.preload if a.preload else 0.7 * Sy * As
    top, low = F0 * (1 + a.scatter), F0 * (1 - a.scatter)
    spare = Sy * As - top
    if spare <= 0:
        raise InputError(f"max preload {fmt(top)} N is above bolt yield {fmt(Sy * As)} N")
    print(f"M{a.size} {a.grade}: As={fmt(As)} mm2, preload={fmt(F0)} N "
          f"(range {fmt(low)} to {fmt(top)} N), tightening torque="
          f"{fmt(a.k * a.size * F0 / 1000)} Nm with k={fmt(a.k)}")
    if a.tension:
        r.add("bolt yield", "(Sy*As-F0max)/(share*P)", f"P={fmt(a.tension)} N per bolt, "
              f"share={fmt(a.share)}", a.share * a.tension, spare, "N",
              ratio(spare, a.share * a.tension), a.sf)
        r.add("joint separation", "F0min/P", f"F0min={fmt(low)} N",
              a.tension, low, "N", ratio(low, a.tension), a.sf)
    if a.shear:
        grip = a.mu * a.planes * max(low - a.tension, 0)
        r.add("joint slip", "mu*planes*(F0min-P)/V", f"mu={fmt(a.mu)}, planes={a.planes}",
              a.shear, grip, "N", ratio(grip, a.shear), a.sf)
    r.notes.append("prying, bolt fatigue, thread stripping and pressure under the head "
                   "are not checked.")


def cmd_boltgroup(a, r):
    try:
        pts = [tuple(number(v) for v in p.split(",")) for p in a.points.split(";")]
    except argparse.ArgumentTypeError as err:
        raise InputError(f"--points: {err}")
    if len(pts) < 2 or any(len(p) != 2 for p in pts) or len(set(pts)) != len(pts):
        raise InputError('--points needs 2 or more different points: "0,0;100,0;0,80;100,80"')
    n = len(pts)
    cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    pts = [(x - cx, y - cy) for x, y in pts]
    sx, sy = sum(x * x for x, _ in pts), sum(y * y for _, y in pts)
    size = sx + sy
    if (a.moment_x and sy < 1e-9 * size) or (a.moment_y and sx < 1e-9 * size):
        raise InputError("bolts are all on the moment axis: they cannot carry this moment")
    if (a.moment_x or a.moment_y) and abs(sum(x * y for x, y in pts)) > 1e-6 * size:
        raise InputError("a moment needs a bolt pattern symmetric about x or y")
    print("| bolt | x from centre mm | y from centre mm | tension N | shear N |")
    print("|---|---|---|---|---|")
    worst_t = worst_v = 0.0
    for i, (x, y) in enumerate(pts, 1):
        t = a.tension / n
        t += a.moment_x * y / sy if a.moment_x else 0
        t += a.moment_y * x / sx if a.moment_y else 0
        t = max(t, 0)
        v = math.hypot(a.shear_x / n - a.torque * y / size, a.shear_y / n + a.torque * x / size)
        worst_t, worst_v = max(worst_t, t), max(worst_v, v)
        print(f"| {i} | {fmt(x)} | {fmt(y)} | {fmt(t)} | {fmt(v)} |")
    print(f"NEXT: check one bolt with --tension {fmt(worst_t)} --shear {fmt(worst_v)}")
    r.notes.append("moments are taken about the centre of the bolts, with a stiff plate. "
                   "This gives loads only. Run 'bolt' for the verdict.")


def cmd_pin(a, r):
    if a.width <= a.pin or 2 * a.edge <= a.pin:
        raise InputError("plate needs width > pin and edge > pin/2 "
                         "(edge = hole centre to free edge, along the load)")
    F, d, t = a.force, a.pin, a.thickness
    tau = F / (a.planes * math.pi * d**2 / 4)
    lim = SHEAR * a.Sy_pin
    r.add("pin shear", "F/(planes*pi*d^2/4)", f"F={fmt(F)} N, d={fmt(d)} mm, planes={a.planes}",
          tau, lim, "MPa", ratio(lim, tau), a.sf)
    if a.fork:
        if a.planes != 2:
            raise InputError("--fork needs --planes 2")
        M = F / 8 * (t + 2 * a.fork + 4 * a.gap)
        s = 32 * M / (math.pi * d**3)
        r.add("pin bending", "32*M/(pi*d^3)", f"M=F/8*(t+2*fork+4*gap)={fmt(M)} Nmm",
              s, a.Sy_pin, "MPa", ratio(a.Sy_pin, s), a.sf)
    else:
        r.notes.append("pin bending is not checked. With 2 planes give --fork and --gap.")
    for name, formula, area, limit in (
            ("plate bearing", "F/(d*t)", d * t, min(a.Sy, a.Sy_pin)),
            ("plate net tension", "F/((w-d)*t)", (a.width - d) * t, a.Sy),
            ("plate tear-out", "F/(2*t*(e-d/2))", 2 * t * (a.edge - d / 2), SHEAR * a.Sy)):
        s = F / area
        r.add(name, formula, f"t={fmt(t)}, w={fmt(a.width)}, e={fmt(a.edge)} mm",
              s, limit, "MPa", ratio(limit, s), a.sf)
    if a.fork:
        r.notes.append("this checks the MIDDLE plate. Check each fork plate too: half force, "
                       "--planes 1, thickness = fork.")


def cmd_weld(a, r):
    eff = a.length - 2 * a.throat
    if eff <= 0:
        raise InputError("weld too short: length must be greater than 2*throat")
    if a.moment and (a.count != 2 or not a.distance):
        raise InputError("--moment needs --count 2 and --distance (between the two welds)")
    direct = a.force / (a.count * eff)
    couple = a.moment / (a.distance * eff) if a.moment else 0
    stress = (direct + couple) / a.throat
    limit = a.Su * SHEAR / a.beta
    r.add("fillet weld", "(F/(n*Leff)+M/(dist*Leff))/throat",
          f"F={fmt(a.force)} N, M={fmt(a.moment)} Nmm, n={a.count}, throat={fmt(a.throat)} mm, "
          f"Leff={fmt(eff)} mm", stress, limit, "MPa", ratio(limit, stress), a.sf)
    r.notes.append("throat = 0.707*leg. Static load only. Fatigue of welds needs a detail class. "
                   "Aluminium: use Su of the heat-affected zone.")


def cmd_thermal(a, r):
    grow = a.alpha * a.length * abs(a.dT)
    if a.gap is not None:
        r.add("thermal growth", "alpha*L*dT", f"alpha={a.alpha:g}/K, L={fmt(a.length)} mm, "
              f"dT={fmt(a.dT)} K", grow, a.gap, "mm")
        return
    if a.E is None or a.Sy is None or a.sf is None:
        raise InputError("give --gap (free part) or --E --Sy --sf (blocked part)")
    s = a.E * a.alpha * abs(a.dT)
    r.add("blocked thermal stress", "E*alpha*dT", f"E={fmt(a.E)} MPa, alpha={a.alpha:g}/K, "
          f"dT={fmt(a.dT)} K", s, a.Sy, "MPa", ratio(a.Sy, s), a.sf)
    check_modulus(a.E, r)


def cmd_stack(a, r):
    if a.min > a.max:
        raise InputError("--min must not be greater than --max")
    nominal = low = high = var = 0.0
    try:
        for item in a.dims.split(","):
            size, tol = item.split(":")
            up, _, down = tol.partition("/")
            size, up = number(size), number(up)
            down = number(down) if down else -up
            if down > up:
                raise InputError(f"'{item}': lower tolerance is above upper tolerance")
            sign = -1 if size < 0 else 1
            nominal += size
            ends = sorted((size + sign * up, size + sign * down))
            low, high = low + ends[0], high + ends[1]
            var += ((up - down) / 2) ** 2
    except (argparse.ArgumentTypeError, InputError) as err:
        raise InputError(str(err))
    except ValueError:
        raise InputError("--dims format: 50:0.1,-20:0.05,-29.5:0/-0.2")
    ok = low >= a.min - 1e-9 and high <= a.max + 1e-9
    r.ok = ok
    r.rows.append(["tolerance stack", "sum of worst cases", a.dims, f"{low:.4f} to {high:.4f} mm",
                   f"{a.min:.4f} to {a.max:.4f} mm", "-", "OK" if ok else "NO"])
    mid, rss = (low + high) / 2, math.sqrt(var)
    r.notes.append(f"nominal={nominal:.4f} mm, statistical (RSS)={mid - rss:.4f} to "
                   f"{mid + rss:.4f} mm. The verdict uses the worst case.")


def build_parser():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True, metavar="command")

    def command(name, func, text, *options):
        q = sub.add_parser(name, help=text, description=text, allow_abbrev=False)
        q.set_defaults(func=func)
        for flag, kind, default, note in options:
            extra = {"required": True} if default is REQ else {"default": default}
            if isinstance(kind, (list, dict)):
                extra["choices"] = list(kind)
                extra["type"] = type(list(kind)[0])
            else:
                extra["type"] = kind
            q.add_argument("--" + flag, help=note.replace("%", "%%"), **extra)

    REQ = object()
    sec = ("section", str, REQ, "e.g. rect:20,40 (b,h). See main help")
    sy = ("Sy", positive, REQ, "yield strength, MPa")
    sf = ("sf", positive, REQ, "minimum safety factor required")
    mod = ("E", positive, REQ, "elastic modulus, MPa (steel 210000)")
    kt = ("Kt", positive, 1.0, "stress concentration factor, default 1")
    command("section", cmd_section, "Section properties", sec)
    command("beam", cmd_beam, "Beam: bending, shear, deflection",
            ("case", CASES, REQ, "supports and load. udl = distributed load"),
            ("force", positive, REQ, "TOTAL load, N"), ("length", positive, REQ, "span, mm"),
            sec, mod, sy, sf, ("max_defl", positive, REQ, "allowed deflection, mm"), kt)
    command("stress", cmd_stress, "Combined axial + bending + torsion + shear (von Mises)",
            sec, ("axial", number, 0.0, "N"), ("bending", number, 0.0, "about x, Nmm"),
            ("bending_y", number, 0.0, "about y, Nmm"), ("torque", number, 0.0, "Nmm"),
            ("shear", number, 0.0, "N"), sy, sf, kt)
    command("torsion", cmd_torsion, "Torsion stress and twist", sec,
            ("torque", positive, REQ, "Nmm"), ("length", positive, REQ, "mm"),
            ("G", positive, REQ, "shear modulus, MPa (steel 81000)"), sy, sf,
            ("max_twist", positive, REQ, "allowed twist, deg"), kt)
    command("buckling", cmd_buckling, "Column buckling", sec,
            ("force", positive, REQ, "compression, N"), ("length", positive, REQ, "mm"),
            ("ends", ENDS, REQ, "end supports"), mod, sy, sf)
    command("fatigue", cmd_fatigue, "Infinite-life fatigue (Goodman), non-welded parts",
            ("smax", number, REQ, "max nominal stress, MPa"),
            ("smin", number, REQ, "min nominal stress, MPa (use --smin=-50 if negative)"),
            ("Kf", positive, REQ, "fatigue notch factor, 1 = no notch"),
            ("Se", positive, REQ, "CORRECTED fatigue strength, MPa"),
            ("Su", positive, REQ, "tensile strength, MPa"), sy, sf)
    command("bolt", cmd_bolt, "One preloaded coarse-thread bolt",
            ("size", int, REQ, "10 means M10"), ("grade", BOLT_YIELD, REQ, "property class"),
            ("tension", nonneg, 0.0, "external tension on ONE bolt, N"),
            ("shear", nonneg, 0.0, "shear on ONE bolt, N"),
            ("mu", positive, None, "friction between plates"),
            ("planes", [1, 2], 1, "friction planes"),
            ("preload", positive, None, "N, default 70 % of yield"),
            ("scatter", nonneg, 0.25, "preload scatter, default 0.25"),
            ("share", positive, 1.0, "part of the tension taken by the bolt, 0 to 1. Default 1 "
             "(worst case)"),
            ("k", positive, 0.2, "torque factor, default 0.2 (dry steel)"), sf)
    command("boltgroup", cmd_boltgroup, "Load on each bolt of a group (stiff plate in the x-y plane)",
            ("points", str, REQ, 'bolt positions, mm: "0,0;100,0;0,80;100,80"'),
            ("tension", nonneg, 0.0, "pull-off force at the centre of the bolts, N"),
            ("shear_x", number, 0.0, "N"), ("shear_y", number, 0.0, "N"),
            ("moment_x", number, 0.0, "Nmm. Positive pulls the bolts with larger y"),
            ("moment_y", number, 0.0, "Nmm. Positive pulls the bolts with larger x"),
            ("torque", number, 0.0, "in the plate plane, Nmm"))
    command("pin", cmd_pin, "Pin joint or bolt in bearing: pin and plate",
            ("force", positive, REQ, "N"), ("pin", positive, REQ, "pin diameter, mm"),
            ("planes", [1, 2], REQ, "shear planes"),
            ("thickness", positive, REQ, "plate thickness, mm"),
            ("width", positive, REQ, "plate width across the load, mm"),
            ("edge", positive, REQ, "hole centre to free edge along the load, mm"),
            ("fork", positive, None, "thickness of EACH outer plate, mm"),
            ("gap", nonneg, 0.0, "gap on each side, mm"),
            ("Sy_pin", positive, REQ, "pin yield, MPa"), sy, sf)
    command("weld", cmd_weld, "Fillet welds, static load",
            ("force", nonneg, REQ, "total force, N"), ("moment", nonneg, 0.0, "Nmm"),
            ("count", int, REQ, "number of equal welds"),
            ("length", positive, REQ, "length of EACH weld, mm"),
            ("throat", positive, REQ, "throat thickness, mm"),
            ("distance", positive, None, "between the two welds, mm"),
            ("Su", positive, REQ, "tensile strength of the weaker plate, MPa"),
            ("beta", positive, 1.0, "EN 1993-1-8 factor: S235 0.8, S275 0.85, S355 0.9"), sf)
    command("thermal", cmd_thermal, "Thermal growth or blocked thermal stress",
            ("alpha", positive, REQ, "1/K (steel 12e-6)"), ("length", positive, REQ, "mm"),
            ("dT", number, REQ, "temperature change, K"),
            ("gap", nonneg, None, "free gap, mm"), ("E", positive, None, "MPa"),
            ("Sy", positive, None, "MPa"), ("sf", positive, None, "minimum safety factor"))
    command("stack", cmd_stack, "Tolerance stack: gap = sum of signed dimensions",
            ("dims", str, REQ, "size:tol or size:upper/lower, e.g. --dims=50:0.1,-49.5:0/-0.2"),
            ("min", number, REQ, "smallest allowed gap, mm"),
            ("max", number, REQ, "largest allowed gap, mm"))
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    report = Report()
    try:
        if getattr(args, "count", 1) < 1:
            raise InputError("--count must be 1 or more")
        args.func(args, report)
    except InputError as err:
        print(f"INPUT ERROR: {err}", file=sys.stderr)
        return 2
    report.show()
    return 0


if __name__ == "__main__":
    sys.exit(main())
