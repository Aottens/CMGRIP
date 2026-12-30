#!/usr/bin/env python3
"""Writes the block models of the slider's three forms, with the head on them at true size, as parts of a 3D Builds design.

  python3 mechanica/slider/forms_3d.py FOLDER      writes *.part.txt and main.asm.txt in FOLDER, the design's project folder

Every size of a form comes from slider_geom.py; the head's outer sizes are read from its own design
(https://claude.ai/artifact/6WJbPwZ13c2bQxaBTo4cy1). Block models: no bolt, slot nut or cable is drawn.
"""
import math
import os
import sys

import slider_geom as g

BLACK, DARK, METAL, WHITE, GREY = "#1b1c1f", "#26272a", "#b9bcc0", "#f1efe9", "#4a4d53"
IN, F = g.IN, g.FORMS
SUP = {k: f["span"] / 2 for k, f in F.items()}
HALF_CAR = IN["base"] / 2 + IN["block_l"] / 2
FOOT = 30.0
S30, C30 = math.sin(math.radians(IN["slope"])), math.cos(math.radians(IN["slope"]))
STEP_Y, STEP_X = 720.0, 2150.0                      # the forms stand this far apart, and the sloped row beside the level one
LOW = 520.0                                         # rough: the lower tripod's height, any the owner's tripods reach


def n(v):
    return "0" if abs(v) < 5e-4 else f"{v:.3f}".rstrip("0").rstrip(".") + " mm"


def pt(*v):
    return "[" + ", ".join(n(x) for x in v) + "]"


class Part:
    def __init__(self, title, color, stuff='material "PETG"', made="made by print(walls: 3, infill: 20)"):
        self.text = ["partdown 3", f'part "{title}" {{', f"  {stuff}", f'  color "{color}"', f"  {made}", "  // rough: a block model for choosing the form"]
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


ALU = 'material "6061-T6"'
WORK = {k: g.work(IN, f) for k, f in F.items()}


def kg(key, what):
    """The weight slider_geom.py counts with, so that a solid block model does not weigh as one."""
    f = F[key]
    car = f["plate_kg"] / 2 + 0.1 * f["rails"]
    return f"mass {1000 * {'car': car, 'table': f['plate_kg'] / 2, 'bar': WORK[key]['bare kg'] - car - f['plate_kg'] / 2 - 1}[what]:.0f} g"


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


def slots(p, x, y, z, width, high):
    """The grooves that make an extrusion look like one, 8.2 wide, one per 40."""
    for i in range(round(high / 40)):
        zi = z + 20 + 40 * i
        for lo, hi in ((y - width / 2, y - width / 2 + 5), (y + width / 2 - 5, y + width / 2)):
            p.bar(x, (lo, hi), (zi - 4.1, zi + 4.1), cut=True)


def bar_a():
    f, p = F["A"], Part("A Balk", BLACK, kg("A", "bar"), "made by saw")
    half, w = f["prof"] / 2, f["sec"][0] / 2
    p.bar((-half, half), (-20, 20), (0, 80), corner=2)
    slots(p, (-half, half), 0, 0, 40, 80)
    p.bar((-half, half), (-6, 6), (79.9, 88), color=METAL)
    for x in ((-half - f["box"][0], -half + 0.1), (half - 0.1, half + f["box"][1])):
        p.box(x, (-w, w), (0, 80), corner=12, color=DARK)
    p.bar((-half, half), (-45, -19.9), (6, 9), color=DARK)                                # tray for the cable chain
    p.bar((-half, half), (-45, -42), (6, 34), color=DARK)
    for z in (44.5, 63.6):                                                                # the open belt round a 20T pulley
        p.bar((-half - 1, half + 1), (23, 38), (z - 1.2, z + 1.2), color="#0f1012")
    return p


def bar_b():
    f, p = F["B"], Part("B Spoor", BLACK, kg("B", "bar"), "made by saw")
    half, w, open_half = f["prof"] / 2, f["sec"][0] / 2, f["open_half"]
    for s in (-1, 1):
        y = s * (w - 20)
        p.bar((-half, half), (y - 20, y + 20), (0, 80), corner=2)
        slots(p, (-half, half), y, 0, 40, 80)
        p.bar((-IN["rail"] / 2, IN["rail"] / 2), (y - 6, y + 6), (79.9, 88), color=METAL)
        inner = sorted((s * (w - 40 + 0.1), s * (w - 40 - f["side"] - 3)))
        p.bar((-open_half, open_half), inner, (8, 74), corner=4, color=DARK)              # belt on one side, chain on the other
    for x in ((-half, -open_half), (open_half, half)):
        p.box(x, (-w + 39.9, w - 39.9), (0, 80), color=DARK)
    return p


def bar_c():
    f, p = F["C"], Part("C Bar", DARK, kg("C", "bar"))
    half, w, h = f["prof"] / 2, f["sec"][0] / 2, f["sec"][1]
    x0, x1 = -half - f["box"][0], half + f["box"][1]
    p.shape(f"rect({n(2 * w)}, {n(h)}, center: {pt(0, h / 2)}, corner: [6 mm, 6 mm, 16 mm, 16 mm])", x0, x1, on="yz")
    p.bar((-half, half), (-36, 36), (f["top"] - 13, h + 1), cut=True)                            # the rails lie sunk in the top
    for s in (-1, 1):
        p.bar((-half, half), (s * 46 - 4, s * 46 + 4), (h - 12, h + 1), cut=True)         # slits for belt clamp and chain arm
        p.bar((-half, half), (s * 20 - 6, s * 20 + 6), (f["top"] - 13.1, f["top"] - 5), color=METAL)
        p.bar((x0 + 1, x1 - 1), sorted((s * (w - 1), s * (w + 0.3))), (40, 42.5), color=WHITE)
    at = -half
    while at < half + 1:                                                                  # covers of at most 200 mm
        for s in (-1, 1):
            p.box((at - 0.4, at + 0.4), sorted((s * (w - 1), s * (w + 1))), (6, 39), cut=True)
        at += 200
    return p


def carriage(key):
    f = F[key]
    p = Part(f"Wagen {key}", BLACK, kg(key, "car"), "made by machine")
    ys = {"A": (0,), "B": (-155, 155), "C": (-20, 20)}[key]
    top = f["top"]
    for y in ys:
        for s in (-1, 1):
            x = s * IN["base"] / 2
            p.box((x - IN["block_l"] / 2, x + IN["block_l"] / 2), (y - 13.5, y + 13.5), (top - 10, top + 0.1), color=METAL)
        p.bar((-100, 100), (y - 6.3, y + 6.3), (top - 11, top - 4.6), cut=True)
    if key == "B":
        for s in (-1, 1):
            p.box((-HALF_CAR, HALF_CAR), sorted((s * 108, s * 175)), (top, top + 8), corner=4, color=BLACK)
            p.shape(f"polygon([{pt(-45, top + 7.9)}, {pt(45, top + 7.9)}, {pt(18, 128)}, {pt(-18, 128)}], corner: 6 mm)", *sorted((s * 108, s * 118)), on="xz", color=BLACK)
            p.disc(16.4, sorted((s * 107, s * 119)), at=(0, g.TRUNNION), on="xz", cut=True)
        p.frame("hinge", (0, 0, g.TRUNNION), (0, 1, 0), (1, 0, 0))
    else:
        hx = f["shift"] + f["hinge"]
        p.box((-HALF_CAR, hx + 8), (-50, 50), (top, top + 8), corner=6, color=BLACK)
        p.box((hx - 8, hx + 9), (-26, 26), (top - 1, top + 9), cut=True)
        for s in (-1, 1):
            p.disc(12, sorted((s * 26, s * 50)), at=(hx, top + 9), on="xz", color=METAL)
        if key == "A":
            p.box((-30, 30), (39, 43), (40, top + 0.1), color=BLACK)
            p.box((-20, 20), (-40, -36), (30, top + 0.1), color=BLACK)
        else:
            for s in (-1, 1):
                p.box((-20, 20), (s * 46 - 2, s * 46 + 2), (60, top + 0.1), color=BLACK)
        p.frame("hinge", (hx, 0, top + 9), (0, 1, 0), (1, 0, 0))
    p.frame("slide", (0, 0, 0), (1, 0, 0), (0, 0, 1))
    return p


def table(key):
    """Carries the head; its origin is the hinge or the trunnion, and `seat` the head's underside."""
    f = F[key]
    p = Part(f"Kantelplaat {key}", BLACK, kg(key, "table"), "made by machine")
    if key == "B":
        z = f["under"] - g.TRUNNION
        p.disc(192, (z - 8, z))
        for s in (-1, 1):
            p.shape(f"polygon([{pt(-60, z - 8)}, {pt(60, z - 8)}, {pt(16, 16)}, {pt(-16, 16)}], corner: 5 mm)", *sorted((s * 94.5, s * 102)), on="xz")
            p.disc(16, sorted((s * 95, s * 124)), at=(0, 0), on="xz", color=METAL)
        p.box((-60, 60), (-102, 102), (z - 8, z - 2))
        p.frame("seat", (0, 0, z), (0, 0, 1), (-1, 0, 0))
    else:
        z = f["under"] - f["top"] - 9
        d = f["hinge"]
        p.shape(f"circle(d: 186 mm, center: {pt(-d, 0)}) + rect({n(d - 9)}, 100 mm, center: {pt(-d / 2 - 4.5, 0)}) + rect({n(d)}, 50 mm, center: {pt(-d / 2, 0)})", z - 8, z)
        p.shape("circle(d: 12 mm) + rect(12 mm, 9 mm, center: [0, 4.5 mm])", -25, 25, on="xz")
        p.frame("seat", (-d, 0, z), (0, 0, 1), (-1, 0, 0))       # the lens looks to the front
    return p


def stay():
    """One of the two stays that hold the table at 30 degrees, in the hinge's axes; level they lie beside the plate."""
    p = Part("Schoor", METAL, ALU, "made by saw")
    a, b = 150.0, 110.0
    s = a * C30 - math.sqrt(b * b - (a * S30) ** 2)
    drop = 9.0                                      # both ends lie this far under the hinge, below the table and beside the plate
    foot, tip = (-s, -drop / 2), (-a * C30 - drop * S30, a * S30 - drop * C30)
    p.shape(f"slot(from: {pt(*foot)}, to: {pt(*tip)}, width: 12 mm)", 51, 58, on="xz")
    return p


def feet(key):
    """One end's two adjustable feet on their fold-out arm; B is wide enough for loose feet."""
    f = F[key]
    p = Part(f"Voeten {key}", DARK, ALU, "made by saw")
    half = f["track"] / 2
    if key != "B":
        p.box((-15, 15), (-half - 15, half + 15), (-14, 0), corner=6)
    for y in (0,) if key == "B" else (-half, half):
        p.disc(12, (-FOOT + 8, 0 if key == "B" else -13), at=(0, y), color=METAL)
        p.disc(44, (-FOOT, -FOOT + 10), at=(0, y), color=BLACK)
    return p


def joint():
    """The lockable hinged plate between bar and tripod; its origin is the hinge."""
    p = Part("Statiefscharnier", METAL, ALU, "made by machine")
    p.disc(20, (-45, 45), on="xz")
    p.box((-30, 30), (-40, 40), (-22, -14), corner=6)
    p.box((-8, 8), (-40, 40), (-15, 0))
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


def assembly():
    out = ["partdown 3", 'assembly "CMGRIP Slider, drie vormen" {', "  // Rij 1: vlak op voeten, kop in het midden. Rij 2: 30 graden op twee statieven, kop boven aan de baan.",
           "  // Sleep een wagen om hem te verplaatsen: 500 mm naar elke kant.",
           "  // rough: written by mechanica/slider/forms_3d.py in the project's repo; sizes from slider_geom.py"]
    level = "z: [0, 0, 1], x: [1, 0, 0]"
    lean = f"z: [{-S30:.6f}, 0, {C30:.6f}], x: [{C30:.6f}, 0, {S30:.6f}]"

    def put(name, at, turn=level):
        out.append(f"  frame {name}_at = place(origin: {pt(*at)}, {turn})")
        out.append(f"  joint {name}_on = fixed({name}_at, {name}.origin, same_way: true)")

    for i, key in enumerate("ABC"):
        k = key.lower()
        y = -i * STEP_Y
        for row, sloped in ((1, False), (2, True)):
            t = f"{k}{row}"
            out.append(f"\n  // Vorm {key}, {'30 graden' if sloped else 'vlak'}")
            out += [f'  use {part}_{t} = part("{file}.part")' for part, file in (("bar", f"bar_{k}"), ("car", f"carriage_{k}"), ("table", f"table_{k}"), ("head", "head"))]
            if not sloped:
                x, z = 0.0, FOOT
                put(f"bar_{t}", (x, y, z))
                spots = [(s * SUP[key], q) for s in (-1, 1) for q in ((0,) if key != "B" else (-F["B"]["track"] / 2, F["B"]["track"] / 2))]
                for j, (sx, sy) in enumerate(spots):
                    out.append(f'  use feet_{t}_{j} = part("feet_{k}.part")')
                    put(f"feet_{t}_{j}", (x + sx, y + sy, z))
            else:
                x, z = STEP_X, LOW + 22 + SUP[key] * S30 + 10 * C30
                put(f"bar_{t}", (x, y, z), lean)
                for where, s in (("laag", -1), ("hoog", 1)):
                    hx, hz = x + s * SUP[key] * C30 + 10 * S30, z + s * SUP[key] * S30 - 10 * C30
                    out.append(f'  use joint_{t}_{where} = part("joint.part")')
                    put(f"joint_{t}_{where}", (hx, y, hz))
                    file = where if where == "laag" else f"hoog_{k}"
                    out.append(f'  use tripod_{t}_{where} = part("tripod_{file}.part")')
                    put(f"tripod_{t}_{where}", (hx, y, 0))
            out.append(f"  joint slide_{t} = prismatic(bar_{t}.slide, car_{t}.slide, same_way: true, limit: -500..500 mm, at: {500 if sloped else 0} mm)")
            out.append(f"  joint lean_{t} = fixed(car_{t}.hinge, table_{t}.{'lean' if sloped else 'level'}, same_way: true)")
            out.append(f"  joint head_{t}_on = fixed(table_{t}.seat, head_{t}.origin, same_way: true)")
            if sloped and key != "B":
                for side in ("hinge", "far"):
                    out.append(f'  use stay_{t}_{side} = part("stay.part")')
                    out.append(f"  joint stay_{t}_{side}_on = fixed(car_{t}.hinge, stay_{t}_{side}.{side}, same_way: true)")
        out.append(f'  use letter_{k} = part("letter_{k}.part")')
        put(f"letter_{k}", (-SUP[key] - 330, y, 0))
    return "\n".join(out) + "\n}\n"


def letter(which):
    p = Part("Letter " + which, BLACK)
    p.add(f'sketch a_plan on xy {{ t = text("{which}", height: 150 mm, font: bold, at: [0, -75 mm], align: center) }}')
    p.add("a = extrude(a_plan, 8 mm)")
    return p


def main(folder):
    parts = {"head": head(), "bar_a": bar_a(), "bar_b": bar_b(), "bar_c": bar_c(), "joint": joint(), "stay": stay(),
             "tripod_laag": tripod("laag", LOW)}
    for key in "ABC":
        k = key.lower()
        parts[f"letter_{k}"] = letter(key)
        parts[f"bar_{k}"].frame("slide", (0, 0, 0), (1, 0, 0), (0, 0, 1))
        parts[f"carriage_{k}"], parts[f"feet_{k}"], parts[f"table_{k}"] = carriage(key), feet(key), table(key)
        parts[f"tripod_hoog_{k}"] = tripod("hoog", LOW + F[key]["span"] * S30)
        parts[f"table_{k}"].frame("level", (0, 0, 0), (0, 1, 0), (1, 0, 0))
        # turned on its hinge until the head stands upright again
        parts[f"table_{k}"].frame("lean", (0, 0, 0), (0, 1, 0), (round(C30, 6), 0, round(S30, 6)))
    parts["stay"].frame("hinge", (0, 0, 0), (0, 1, 0), (1, 0, 0))
    parts["stay"].frame("far", (0, 109, 0), (0, 1, 0), (1, 0, 0))
    for name, p in parts.items():
        p.write(folder, name)
    with open(os.path.join(folder, "main.asm.txt"), "w") as f:
        f.write(assembly())
    print(f"{len(parts)} parts and main.asm written to {folder}")


if __name__ == "__main__":
    main(sys.argv[1])
