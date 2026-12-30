#!/usr/bin/env python3
"""Writes the slider's block model, with the head on it at true size, as parts of a 3D Builds design.

  python3 mechanica/slider/design_3d.py FOLDER     writes *.part.txt and main.asm.txt in FOLDER, the design's project folder

Every size comes from slider_geom.py; the head's outer sizes are read from its own design
(https://claude.ai/artifact/6WJbPwZ13c2bQxaBTo4cy1), the band, white line and bevel from the panel (panel_geom.py).
"""
import math
import os
import sys

import slider_geom as g

RED = "#b3261e"
BLACK, DARK, METAL, WHITE, GREY, CLEAR = "#1b1c1f", "#26272a", "#b9bcc0", "#f1efe9", "#4a4d53", "#d9dde0"
IN, W = g.IN, g.work(g.IN)
S30, C30 = math.sin(math.radians(IN["slope"])), math.cos(math.radians(IN["slope"]))
FOOT = 30.0
STEP_X, CUT_Y = 2150.0, -800.0                      # the sloped one stands beside the level one, the cut-open piece in front
LOW = 520.0                                         # rough: the lower tripod's height, any the owner's tripods reach
EYE = 45.0                                          # where a tripod's cord starts, from the hinge towards the middle of the bar
DROP = 26.0                                         # the tripod hinge under the bar
HALF, SUP, WIDE, HIGH = IN["prof"] / 2, IN["span"] / 2, IN["wide"] / 2, IN["high"]
PZ, PY, WEB = IN["prof_z"], IN["prof_w"] / 2, IN["web"]
HX, HZ = IN["hinge"], IN["hinge_z"]
BELT = [IN["belt_z"] + s * IN["pulley"] * IN["pitch"] / 2 / math.pi for s in (-1, 1)]
BELT_Y = [-(PY + IN["slit"] + 3) - IN["belt_w"] - i * (IN["belt_w"] + IN["belt_gap"]) for i in range(IN["belts"])]
FOOT_IN, LINE = 2.5, 3.0                            # the lower part is set back under the band, with the panel's white line, 1 mm wider


def n(v):
    return "0" if abs(v) < 5e-4 else f"{v:.3f}".rstrip("0").rstrip(".") + " mm"


def pt(*v):
    return "[" + ", ".join(n(x) for x in v) + "]"


class Part:
    def __init__(self, title, color, stuff='material "PETG"', made="made by print(walls: 3, infill: 20)"):
        self.text = ["partdown 3", f'part "{title}" {{', f"  {stuff}", f'  color "{color}"', f"  {made}", "  // rough: a block model; bolts and slot nuts are not drawn"]
        self.tail, self.i = ["  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])"], 0

    def add(self, line):
        self.text.append("  " + line)

    def shape(self, what, lo, hi, on="xy", color=None, cut=False):
        """An outline from lo to hi along +z, +x (yz) or +y (xz)."""
        self.i += 1
        f = f"f{self.i}"
        if on == "xz":
            lo, hi = -hi, -lo
        self.add(f"sketch {f}_plan on {on}({n(hi if cut else lo)}) {{ {f}_s = {what} }}")
        self.add(f"{f} = cut({f}_plan, depth: {n(hi - lo)})" if cut else f"{f} = extrude({f}_plan, {n(hi - lo)})")
        if color:
            self.tail.append(f'  color {f} "{color}"')
        return f

    def box(self, x, y, z, corner=0, **k):
        c = f", corner: {n(corner)}" if corner else ""
        return self.shape(f"rect({n(x[1] - x[0])}, {n(y[1] - y[0])}, center: {pt(sum(x) / 2, sum(y) / 2)}{c})", *z, **k)

    def bar(self, x, y, z, corner=0, **k):
        """The same box drawn as a section and pushed along x."""
        c = f", corner: {n(corner)}" if corner else ""
        return self.shape(f"rect({n(y[1] - y[0])}, {n(z[1] - z[0])}, center: {pt(sum(y) / 2, sum(z) / 2)}{c})", *x, on="yz", **k)

    def disc(self, d, z, at=(0, 0), **k):
        return self.shape(f"circle(d: {n(d)}, center: {pt(*at)})", *z, **k)

    def frame(self, name, at, z, x):
        self.tail.append(f"  frame {name} = place(origin: {pt(*at)}, z: {list(z)}, x: {list(x)})")

    def write(self, folder, name):
        with open(os.path.join(folder, name + ".part.txt"), "w") as out:
            out.write("\n".join(self.text + self.tail + ["}", ""]))


def head():
    p = Part("Kop met voorbeeldcamera", DARK, "mass 5140 g", "bought")
    a = IN["axis"]
    side = f"circle(r: 47 mm, center: {pt(0, a)}) + rect(94 mm, {n(a - 150)}, center: {pt(0, (a + 150) / 2)}) + polygon({'[' + ', '.join(pt(*q) for q in ((-62, 150), (62, 150), (62, 152.4), (52, 157), (47, 167), (-47, 167), (-52, 157), (-62, 152.4))) + ']'})"
    p.shape(side, -93, -20, on="yz")
    p.add("sketch round_plan on xy(400 mm) { outline = circle(d: 186 mm) }")
    p.add("round_back = cut(round_plan, outside: true)")
    foot = p.disc(186, (0, 100.4))
    p.add(f"foot_edge = chamfer(edges({foot}.bottom, {foot}.sides), 3 mm)")
    p.disc(184, (100.4, 108.4), color=WHITE)
    lid = p.disc(186, (108.4, 132.4))
    p.add(f"lid_edge = chamfer(edges({lid}.top, {lid}.sides), 6 mm)")
    p.disc(80, (132.3, 134.5))
    p.disc(186, (134.4, 151.4))
    p.disc(76, (-20.1, -14), at=(0, a), on="yz")
    p.disc(88, (-14, 0.8), at=(0, a), on="yz", color=WHITE)
    p.box((0.7, 16.9), (-26, 26), (a - 32, a + 30), color=METAL)
    # rough: the head design's own example camera, inside the envelope of TGT-01
    p.bar((16.85, 141.85), (-22, 22), (a - 45.4, a + 38.6), corner=7, color=GREY)
    p.box((58, 100), (-14, 14), (a + 38, a + 52), corner=3, color=GREY)
    p.disc(68, (15, 82), at=(79.35, a), on="xz", color=GREY)
    p.disc(56, (78, 82), at=(79.35, a), on="xz", cut=True)
    return p


def section(p, x):
    """The bar's outside: a band, a white line and a set-back foot with the panel's bevel; hollow where the carriage runs."""
    y, w = WIDE - FOOT_IN, IN["wall"]
    p.shape(f"polygon([{pt(-y, 50)}, {pt(-y, 5)}, {pt(5 - y, 0)}, {pt(y - 5, 0)}, {pt(y, 5)}, {pt(y, 50)}])", *x, on="yz")
    p.shape(f"rect({n(2 * WIDE - 0.4)}, {n(LINE + 0.2)}, center: {pt(0, 52 - LINE / 2)})", *x, on="yz", color=WHITE)
    p.shape(f"rect({n(2 * WIDE)}, 28 mm, center: {pt(0, 66)}, corner: [0, 0, 5 mm, 5 mm])", *x, on="yz")
    long = (x[0] - 1, x[1] + 1)
    p.shape(f"polygon([{pt(w - y, HIGH - w)}, {pt(w - y, 6)}, {pt(w + 3.4 - y, w)}, {pt(y - w - 3.4, w)}, {pt(y - w, 6)}, {pt(y - w, HIGH - w)}])", *long, on="yz", cut=True)
    top = PY + IN["slit"]
    p.bar(long, (-top, top), (HIGH - w - 1, HIGH + 1), cut=True)


def covers(half=HALF, name="Kappen, geprint"):
    p = Part(name, DARK)
    section(p, (-half, half))
    for x in (-SUP, -SUP / 2, 0, SUP / 2, SUP) if half == HALF else (-half + 25, half - 25):
        p.box((x - 20, x + 20), (-22, 22), (IN["wall"] - 0.1, PZ))                        # the profile stands on these
    for s in (-1, 1) if half == HALF else ():                                             # bolts that hold the tripods' cords
        p.disc(6.4, (-1, PZ + 1), at=(s * (SUP - 16), -20 * s), cut=True)
    at = -half + 200
    while at < half - 1:                                                                  # pieces of at most 200 mm
        for s in (-1, 1):
            p.box((at - 0.4, at + 0.4), sorted((s * (WIDE - 1), s * (WIDE + 1))), (6, HIGH + 1), cut=True)
        at += 200
    return p


def end_box(name, long, out):
    """A box that ends the bar with the panel's rounded corners; `out` is +1 at the board's end and -1 at the motor's."""
    p = Part(name, DARK)
    y, w = WIDE - FOOT_IN, IN["wall"]
    round_ = lambda r: "[" + ", ".join(n(r if (i in (1, 2)) == (out > 0) else 0) for i in range(4)) + "]"
    end = lambda back: sorted((0, out * (long - back)))

    def plan(back, half, r):
        a, b = end(back)
        return f"rect({n(b - a)}, {n(2 * half)}, center: {pt((a + b) / 2, 0)}, corner: {round_(r)})"
    p.shape(f"polygon([{pt(-y, 50)}, {pt(-y, 5)}, {pt(5 - y, 0)}, {pt(y - 5, 0)}, {pt(y, 5)}, {pt(y, 50)}])", *end(FOOT_IN), on="yz")
    p.add(f"sketch round_plan on xy(400 mm) {{ s = {plan(FOOT_IN, y, 7)} }}")
    p.add("round_foot = cut(round_plan, outside: true)")
    p.shape(plan(0.2, WIDE - 0.2, 8.8), 52 - LINE - 0.1, 52.1, color=WHITE)
    p.shape(plan(0, WIDE, 9), 52, HIGH)
    p.box(sorted((-out, out * (long - FOOT_IN - w))), (w - y, y - w), (w, HIGH - w), cut=True)
    if out > 0:
        p.disc(34, (HIGH - 0.1, HIGH + 4), at=(long - 40, 0), color=GREY)                 # STOP, clear of the head's plate at the end of its travel
        p.disc(28, (HIGH + 3.9, HIGH + 16), at=(long - 40, 0), color=RED)
        p.disc(16, (long - 8, long + 1), at=(30, 25), on="yz", cut=True)                  # the one cable: 12 V
    return p


def profile(half=HALF):
    p = Part("Profiel 40x80", BLACK, 'material "6061-T6"', "made by saw")
    p.bar((-half, half), (-PY, PY), (PZ, HIGH), corner=2)
    long = (-half - 1, half + 1)
    for y in (-20, 20):
        for z in ((PZ - 1, PZ + 5), (HIGH - 5, HIGH + 1)):
            p.bar(long, (y - 4.1, y + 4.1), z, cut=True)
    for s in (-1, 1):
        p.bar(long, sorted((s * (PY - 5), s * (PY + 1))), (PZ + 15.9, PZ + 24.1), cut=True)
    return p


def end_plate():
    """Steel, bolted into the profile's two cores; its rubber takes the carriage at the end of the bar."""
    t = IN["end_t"]
    p = Part("Eindplaat, staal", METAL, 'material "1018 steel"', "made by saw")
    p.shape(f"rect(118 mm, {n(IN['end_h'])}, center: {pt(0, 63.5)}) + rect(76 mm, 36 mm, center: {pt(0, 59)})", 1, t + 1, on="yz")
    for s in (-1, 1):
        p.disc(14, (-11, 1.1), at=(s * IN["pad_y"], 66), on="yz", color="#0f1012")
        p.disc(16, (0, 1.1), at=(s * IN["bolt_y"], PZ + 20), on="yz")                     # washers: the plate's middle stays off the profile
        p.disc(13, (t + 0.9, t + 9), at=(s * IN["bolt_y"], PZ + 20), on="yz")
    return p


def belt(half=HALF, chain=False):
    """The belt's two runs; in the cut-open piece the cable chain with its bend as well."""
    p = Part("Riemen en kabelketting" if chain else "Twee riemen", "#0f1012", 'material "PETG"', "bought")
    for y in BELT_Y:
        for z in BELT:
            p.bar((-half, half), (y, y + IN["belt_w"]), (z - 1.2, z + 1.2))
    if chain:
        lo, mid, r = PY + IN["slit"] + 2, IN["wall"] + 1 + IN["chain_r"] + IN["chain_h"] / 2, IN["chain_r"]
        p.i += 1
        h = IN["chain_h"]
        out, inn = r + h, r
        p.shape(f"slot(from: {pt(-60, mid)}, to: {pt(half - 60, mid)}, width: {n(2 * r + h)}) - slot(from: {pt(-60, mid)}, to: {pt(half - 60, mid)}, width: {n(2 * r - h)}) - rect(120 mm, 100 mm, center: {pt(-120, mid)})",
                lo, lo + IN["chain_w"], on="xz", color=GREY)
    return p


def carriage():
    """The printed saddle: a deck over the profile, a web down each side, and twelve wheels against it."""
    p = Part("Wagen, geprint", BLACK, f"mass {1000 * IN['move_kg'] * 0.65:.0f} g")
    d, wy, half, top = IN["wheel_d"], IN["wheel_y"], IN["base"] / 2, IN["under"] - IN["plate_t"] - 0.5
    outer = PY + 1 + WEB
    p.box((-77, 77), (-outer, outer), (HIGH + IN["clear"], top), corner=9)
    zs = {"top": HIGH + d / 2, "under": PZ - d / 2}
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box((sx * half - 14, sx * half + 14), (sy * wy - 6, sy * wy + 6), (HIGH, top + 1), cut=True)
    for s in (-1, 1):
        for x in ((-IN["web_half"], IN["web_half"]),) if s < 0 else ((-IN["web_half"], -8), (8, IN["web_half"])):
            p.box(x, sorted((s * (PY + 1), s * outer)), (zs["under"] - 9, top - 2), color=METAL)     # steel; open in the middle for the head's wires
        for sx in (-1, 1):                                                                # pocket of the side wheel
            x = sx * half
            p.box((x - 17, x + 17), sorted((s * (outer - 0.1), s * (PY + 26))), (IN["side_z"] - 13, HIGH - 4))
            p.disc(16, sorted((s * (outer - 0.1), s * (outer + 2.5))), at=(x, zs["under"]), on="xz")
            p.box((x - 13.5, x + 13.5), sorted((s * PY, s * (PY + 27))), (IN["side_z"] - 7, HIGH - 3), cut=True)
            a, b = IN["pocket"] - IN["tab_t"], IN["pocket"]                               # steel strike tab on an ear of the web, for the end plate's rubber
            p.box(sorted((sx * 64, sx * b)), sorted((s * (PY + 1), s * outer)), (77 - IN["tab_h"], 62), color=METAL)
            p.box(sorted((sx * a, sx * b)), sorted((s * (PY + 1), s * (PY + 20))), (77 - IN["tab_h"], 77), color=METAL)
    # wheels: four on top, four under, two at each side
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in zs.values():
                y = sy * wy
                p.disc(d, (y - IN["wheel_w"] / 2, y + IN["wheel_w"] / 2), at=(sx * half, z), on="xz", color=CLEAR)
            a, b = sorted((sy * (wy - IN["wheel_w"] / 2 - IN["axle_nut"]), sy * outer))
            p.disc(5, (a, b), at=(sx * half, zs["top"]), on="xz", color=METAL)
            p.disc(5, (a, b), at=(sx * half, zs["under"]), on="xz", color=METAL)
            at = (sx * half, sy * (PY + d / 2))
            p.disc(d, (IN["side_z"] - IN["wheel_w"] / 2, IN["side_z"] + IN["wheel_w"] / 2), at=at, color=CLEAR)
            p.disc(5, (IN["side_z"] - 12, IN["side_z"] + 5.5), at=at, color=METAL)
    for i, y in enumerate(BELT_Y):                                                        # each belt has a clamp of its own on its upper run
        x = (-36, -2) if i else (2, 36)
        p.box(x, (y - 1.5, -outer + 0.1), (BELT[1] - 5, BELT[1] + 5))
        p.box((x[0] - 1, x[1] + 1), (BELT_Y[-1] - 3, BELT_Y[0] + IN["belt_w"] + 0.5), (BELT[1] - 1.3, BELT[1] + 1.3), cut=True)
    # hinge: two arms uphill, and beside one the riser of the head's supply
    for s in (-1, 1):
        a, b = sorted((s * 26, s * 39))
        p.box((70, HX), (a, b), (HZ - 6, HZ + 6))
        p.disc(12, (a, b), at=(HX, HZ), on="xz")
    p.disc(6, (-42, 42), at=(HX, HZ), on="xz", color=METAL)
    for x in (-3, 3):                                                                     # the head's supply: up through the slit, then inside the deck
        p.disc(IN["wire"], (50, HIGH + 6), at=(x, PY + IN["slit"] / 2), color="#a02a24" if x < 0 else "#0f1012")
    p.add(f"lead = tube(along: [{pt(70, 40, 94)}, {pt(88, 44.5, 94)}], d: 5 mm)")
    p.tail.append('  color lead "#0f1012"')
    p.disc(6.4, (-78, -66), at=(0, 95), on="yz", cut=True)                                # the latch of the head's plate goes in here
    for s in (-1, 1):
        p.disc(8, sorted((s * (outer - 0.1), s * 46)), at=(HX - IN["prop_x"], HZ + IN["prop_z"]), on="xz")
    p.box((-78, 14), (-12, 12), (top - 3, top + 1), cut=True)                             # room for the head's bolt and the steel strap under it
    p.disc(26, (top - 8, top + 1), at=(0, 0), cut=True)
    p.box((-77.1, -74.1), (-outer + 3, -14), (HIGH + 5, HIGH + 19), color=METAL)            # the web's ear, folded round the deck's end, for the head's cord
    p.frame("hinge", (HX, 0, HZ), (0, 1, 0), (1, 0, 0))
    p.frame("slide", (0, 0, 0), (1, 0, 0), (0, 0, 1))
    return p


def table():
    """The round plate under the head, open below, that hides the carriage; it swings on the hinge, its origin."""
    p = Part("Kopplaat, geprint", BLACK, f"mass {1000 * IN['move_kg'] * 0.35:.0f} g")
    z0, z1, r = HIGH + IN["clear"] + 1 - HZ, IN["under"] - HZ, IN["head_r"]
    body = p.disc(2 * r, (z0, z1), at=(-HX, 0))
    p.disc(2 * r - 8, (z0 - 1, z1 - IN["plate_t"]), at=(-HX, 0), cut=True)
    p.box((-22, 1), (-42, 47.5), (z0 - 1, 9), cut=True)
    for s in (-1, 1):
        a, b = sorted((s * 12, s * 25))
        p.box((-20, 0), (a, b), (-6, 6))
        p.box((-20, -8), (a, b), (0, z1 - 3))
        p.disc(12, (a, b), at=(0, 0), on="xz")
        p.disc(6.2, (a - 1, b + 1), at=(0, 0), on="xz", cut=True)
        a, b = sorted((s * 58, s * 63))
        d = IN["hinge"] + IN["stay"]
        p.box((-d - 6, -d + 6), (a, b), (IN["tip_z"] - 6, z1 - 3))                        # carries the prop's upper pivot
    p.disc(6, (-HX - 93, -HX - 68), at=(0, 95 - HZ), on="yz", color=METAL)                # the latch: a captive screw into the deck
    p.disc(24, (-HX - 104, -HX - 92), at=(0, 95 - HZ), on="yz", color=GREY)
    p.box((-HX - 85, -HX + 11), (-10, 10), (z1 - IN["plate_t"] - IN["strap_t"], z1 - IN["plate_t"] + 0.1), color=METAL)     # steel strap on the head's own bolt
    p.disc(20, (z1 - IN["plate_t"] - 7, z1 - IN["plate_t"] - 2.9), at=(-HX, 0), color=METAL)
    # the head's supply lead, clipped round the rim from the hinge to the plug at the back
    ring = [(-HX + 97.5 * math.cos(math.radians(d)), 97.5 * math.sin(math.radians(d)), 11.0) for d in range(30, 121, 15)]
    at = lambda q: (-HX - q * math.sqrt(0.5), q * math.sqrt(0.5), z1 + IN["plug_z"])
    path = ring + [(-HX - 78, 92, 24), (at(134)[0], at(134)[1], z1 + IN["plug_z"] - 8), at(122)]
    p.add(f"lead = tube(along: [{', '.join(pt(*q) for q in path)}], d: {n(IN['cable'])}, bend: 10 mm)")
    p.tail.append('  color lead "#0f1012"')
    p.add(f"sketch plug_plan on place(origin: {pt(*at(94))}, z: [-0.70711, 0.70711, 0], x: [0.70711, 0.70711, 0]) {{ s = circle(d: 16 mm) }}")
    p.add("plug = extrude(plug_plan, 32 mm)")
    p.tail.append(f'  color plug "{METAL}"')
    for d in (45, 75, 105):
        c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
        p.disc(9, (3, 6.5), at=(-HX + 95.5 * c, 95.5 * s))
    p.frame("seat", (-HX, 0, z1), (0, 0, 1), (-1, 0, 0))
    p.frame("level", (0, 0, 0), (0, 1, 0), (1, 0, 0))
    p.frame("lean", (0, 0, 0), (0, 1, 0), (round(C30, 6), 0, round(S30, 6)))              # turned until the head stands upright
    return p


def stay(name, foot, tip):
    """One of the two props under the head's plate, in the hinge's axes."""
    p = Part("Stelschroef M8 " + name, METAL, 'material "1018 steel"', "bought")
    far = math.hypot(tip[0] - foot[0], tip[1] - foot[1])
    u = ((foot[0] - tip[0]) / far, (foot[1] - tip[1]) / far)
    on = lambda q: pt(tip[0] + u[0] * q, 52, tip[1] + u[1] * q)
    p.add(f"rod = tube(along: [{on(0)}, {on(IN['prop_l'])}], d: 8 mm)")
    for q in (tip, foot):
        p.disc(12, (46, 58), at=q, on="xz")
    for i, q in enumerate((far - 10.5, far + 5.5)):                                       # a knurled nut on either side holds push and pull
        p.add(f"nut{i} = tube(along: [{on(q)}, {on(q + 5)}], d: 16 mm)")
    p.frame("hinge", (0, 0, 0), (0, 1, 0), (1, 0, 0))
    p.frame("far", (0, 104, 0), (0, 1, 0), (1, 0, 0))
    return p


def feet():
    """One end's two adjustable feet, each on its own printed arm that folds under the bar."""
    p = Part("Voeten, geprint", DARK)
    half, w = IN["track"] / 2, IN["arm_w"] / 2
    p.box((-w, w), (-half - 15, half + 15), (-IN["arm_t"], 0), corner=9)
    p.box((-w - 1, w + 1), (-0.4, 0.4), (-IN["arm_t"] - 1, -IN["arm_t"] + 1), cut=True)
    for y in (-half, half):
        p.disc(12, (-FOOT + 8, -IN["arm_t"] + 1), at=(0, y), color=METAL)
        p.disc(44, (-FOOT, -FOOT + 9), at=(0, y), color=BLACK)
    return p


def joint(upper):
    """The printed hinge between bar and tripod, on a steel pin with a clamping knob; the hinge is its origin."""
    p = Part("Statiefscharnier " + ("boven" if upper else "onder"), DARK)
    t, half = IN["joint_t"], IN["joint_l"] / 2
    if upper:
        p.box((-half, half), (-40, 40), (DROP - t, DROP), corner=6)
        for s in (-1, 1):
            a, b = sorted((s * 20, s * 40))
            p.box((-10, 10), (a, b), (0, DROP - 1))
            p.disc(20, (a, b), at=(0, 0), on="xz")
        p.disc(6.4, (DROP - t - 1, DROP + 1), at=(16, 20), cut=True)                      # a bolt into the profile holds the steel strap for the cord
        p.disc(IN["slot_bolt"], (DROP - t - 4, DROP + PZ + 4), at=(16, 20), color=METAL)
        p.box((11, EYE + 6), (13, 27), (DROP - t - 3, DROP - t), color=METAL)
        p.disc(10, (DROP - t - 8, DROP - t - 2.9), at=(16, 20), color=METAL)
        p.disc(8, (-46, 46), at=(0, 0), on="xz", color=METAL)
        p.disc(30, (-56, -44), at=(0, 0), on="xz", color=BLACK)
    else:
        p.box((-half, half), (-40, 40), (-16 - t, -16), corner=6)
        p.box((-10, 10), (-19.5, 19.5), (-17, 0))
        p.disc(20, (-19.5, 19.5), at=(0, 0), on="xz")
        p.disc(8.4, (-21, 21), at=(0, 0), on="xz", cut=True)
    return p


def tripod(name, high):
    """rough: any tripod with a 3/8 inch screw."""
    p = Part("Statief " + name, "#6b6f76", "mass 3 kg", "bought")
    p.disc(70, (high - 12, high))
    p.disc(32, (high * 0.35, high - 11))
    p.disc(70, (high - 60, high - 30))
    out, start = 0.42 * high + 60, high - 45
    for i in range(3):
        a = math.radians(90 + 120 * i)
        c, s = math.cos(a), math.sin(a)
        p.i += 1
        p.add(f"leg{i} = tube(along: [{pt(20 * c, 20 * s, start)}, {pt(out * c, out * s, 12)}], d: 24 mm)")
    return p


def cord(side):
    """Cord loop between bar and tripod, upright in the tripod hinge's axes, from the steel strap under a bolt in the profile."""
    p = Part("Valkoord statief", "#c2551c", 'material "PETG"', "bought")
    at = lambda x, z: (C30 * x - S30 * z, S30 * x + C30 * z)
    x, z = at(side * EYE, DROP - IN["joint_t"] - 7)
    p.add(f"c = tube(along: [{pt(x, side * 20, z)}, {pt(x, side * 58, z - 22)}, {pt(0, side * 62, -50)}, {pt(0, side * 38.5, -82)}], d: 6 mm, bend: 9 mm)")
    return p


def head_cord(sloped):
    """Cord loop from the strap on the head's bolt to the ear of the carriage's web, in the hinge's axes."""
    p = Part("Valkoord kop " + ("strak" if sloped else "gevouwen"), "#c2551c", 'material "PETG"', "bought")
    turn = lambda x, z: (C30 * x + S30 * z, C30 * z - S30 * x) if sloped else (x, z)
    a, b = turn(-HX - 80.5, IN["under"] - IN["plate_t"] - HZ - 5.5), (-HX - 80.5, HIGH + 12 - HZ)
    path = [(a[0], -6, a[1]), (b[0] - 6, -28, b[1] + 8)] if sloped else [(a[0], -7, a[1]), (b[0], -17, b[1] - 3), (b[0], -28, b[1] + 3)]
    p.add(f"c = tube(along: [{', '.join(pt(*q) for q in path)}], d: 6 mm{'' if sloped else ', bend: 4 mm'})")
    p.frame("hinge", (0, 0, 0), (0, 1, 0), (1, 0, 0))
    return p


def ballast(high):
    """rough: a sandbag that hangs low between the legs."""
    p = Part("Zandzak 15 kg", GREY, f"mass {IN['ballast']:.0f} kg", "bought")
    p.box((-150, 150), (-90, 90), (60, 190), corner=40)
    u = (high - 45 - 300) / (high - 57)
    for i in range(3):
        a = math.radians(90 + 120 * i)
        r = 20 + u * (0.42 * high + 40) - 14
        p.add(f"strap{i} = tube(along: [{pt(50 * math.cos(a), 50 * math.sin(a), 186)}, {pt(r * math.cos(a), r * math.sin(a), 300)}], d: 8 mm)")
    return p


def assembly():
    out = ["partdown 3", 'assembly "CMGRIP Slider" {', "  // Links: vlak op voeten. Rechts: 30 graden op twee statieven. Voor: een opengewerkt stuk met wielen, riem en kabelketting.",
           "  // Sleep een wagen om hem te verplaatsen: 500 mm naar elke kant.",
           "  // rough: written by mechanica/slider/design_3d.py in the project's repo; sizes from slider_geom.py"]
    level = "z: [0, 0, 1], x: [1, 0, 0]"
    lean = f"z: [{-S30:.6f}, 0, {C30:.6f}], x: [{C30:.6f}, 0, {S30:.6f}]"

    def use(name, file):
        out.append(f'  use {name} = part("{file}.part")')

    def put(name, at, turn=level):
        out.append(f"  frame {name}_at = place(origin: {pt(*at)}, {turn})")
        out.append(f"  joint {name}_on = fixed({name}_at, {name}.origin, same_way: true)")

    for t, sloped in ((1, False), (2, True)):
        out.append(f"\n  // {'30 graden' if sloped else 'Vlak'}")
        back = f"z: [{-S30:.6f}, 0, {C30:.6f}], x: [{-C30:.6f}, 0, {-S30:.6f}]" if sloped else "z: [0, 0, 1], x: [-1, 0, 0]"
        turn, along = (lean, lambda x, z: (C30 * x - S30 * z, S30 * x + C30 * z)) if sloped else (level, lambda x, z: (x, z))
        x0, z0 = (STEP_X, LOW + 32 + SUP * S30 + DROP * C30) if sloped else (0.0, FOOT)

        def on_bar(name, file, x=0.0, z=0.0):
            use(name, file)
            dx, dz = along(x, z)
            put(name, (x0 + dx, 0, z0 + dz), turn)
        for name, file, x in (("bar", "profiel", 0), ("covers", "kappen", 0), ("belt", "riem", 0), ("motor", "motorkast", -HALF), ("board", "bordkast", HALF)):
            on_bar(f"{name}{t}", file, x)
        for s in (-1, 1):
            name, (dx, dz) = f"end{t}_{'laag' if s < 0 else 'hoog'}", along(s * HALF, 0)
            use(name, "eindplaat")
            put(name, (x0 + dx, 0, z0 + dz), turn if s > 0 else back)
        for name, file in (("car", "wagen"), ("table", "kopplaat"), ("head", "head")):
            use(f"{name}{t}", file)
        for where, s in (("laag", -1), ("hoog", 1)):
            if not sloped:
                on_bar(f"feet_{where}", "voeten", s * SUP)
                continue
            dx, dz = along(s * SUP, -DROP)
            use(f"up_{where}", "scharnier_boven")
            put(f"up_{where}", (x0 + dx, 0, z0 + dz), back if s > 0 else turn)
            for name, file, z in ((f"low_{where}", "scharnier_onder", z0 + dz), (f"tripod_{where}", f"tripod_{where}", 0)):
                use(name, file)
                put(name, (x0 + dx, 0, z))
            use(f"cord_{where}", f"koord_{where}")
            put(f"cord_{where}", (x0 + dx, 0, z0 + dz))
            if s > 0:
                use("ballast", "ballast")
                put("ballast", (x0 + dx, 0, 0))
        out.append(f"  joint slide{t} = prismatic(bar{t}.slide, car{t}.slide, same_way: true, limit: -500..500 mm, at: {500 if sloped else 0} mm)")
        out.append(f"  joint lean{t} = fixed(car{t}.hinge, table{t}.{'lean' if sloped else 'level'}, same_way: true)")
        out.append(f"  joint head{t}_on = fixed(table{t}.seat, head{t}.origin, same_way: true)")
        for side in ("hinge", "far"):
            use(f"stay{t}_{side}", "schoor_uit" if sloped else "schoor_in")
            out.append(f"  joint stay{t}_{side}_on = fixed(car{t}.hinge, stay{t}_{side}.{side}, same_way: true)")
        use(f"fall{t}", "kopkoord_uit" if sloped else "kopkoord_in")
        out.append(f"  joint fall{t}_on = fixed(car{t}.hinge, fall{t}.hinge, same_way: true)")
    out.append("\n  // Opengewerkt")
    for name, file in (("cut_bar", "stuk_profiel"), ("cut_belt", "stuk_riem"), ("cut_car", "wagen")):
        use(name, file)
        put(name, (0, CUT_Y, FOOT))
    return "\n".join(out) + "\n}\n"


def main(folder):
    d, z = IN["hinge"] + IN["stay"], IN["tip_z"]    # the props' upper pivot, seen from the hinge
    up = (-d * C30 + z * S30, d * S30 + z * C30)
    foot = (-IN["prop_x"], IN["prop_z"])
    parts = {"head": head(), "profiel": profile(), "kappen": covers(), "motorkast": end_box("Motorkast, geprint", IN["box_motor"], -1),
             "bordkast": end_box("Bordkast, geprint", IN["box_board"], 1), "riem": belt(), "wagen": carriage(), "kopplaat": table(), "voeten": feet(),
             "schoor_uit": stay("uitgeklapt", foot, up), "schoor_in": stay("ingeklapt", foot, (-d, z)),
             "scharnier_boven": joint(True), "scharnier_onder": joint(False), "tripod_laag": tripod("laag", LOW),
             "tripod_hoog": tripod("hoog", LOW + 2 * SUP * S30), "eindplaat": end_plate(), "koord_laag": cord(1), "koord_hoog": cord(-1), "kopkoord_in": head_cord(False), "kopkoord_uit": head_cord(True), "ballast": ballast(LOW + 2 * SUP * S30), "stuk_profiel": profile(170), "stuk_riem": belt(170, True)}
    parts["profiel"].frame("slide", (0, 0, 0), (1, 0, 0), (0, 0, 1))
    for name, p in parts.items():
        p.write(folder, name)
    with open(os.path.join(folder, "main.asm.txt"), "w") as f:
        f.write(assembly())
    print(f"{len(parts)} parts and main.asm written to {folder}")


if __name__ == "__main__":
    main(sys.argv[1])
