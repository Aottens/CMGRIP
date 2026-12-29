#!/usr/bin/env python3
"""Writes the parts of the controller's 3D design that follow from the numbers: the hollow housing, both boards with every
module, plug and lead, the saddle, the clamp and the screws.

Run with KiCad's Python, which reads the places from both board files, on a folder that holds the design's own files:
  KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
  $KP mechanica/controller/design_3d.py FOLDER
The design: https://claude.ai/artifact/CqqEobKaxWPNZzfuh7VoRP. Its kernel builds the folder and looks for overlaps (CBX-77).
Every size comes from panel_geom.py, board_geom.py or housing_geom.py; a stand-in shape is marked "rough".
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "hardware", "controller")]
import board_geom as b  # noqa: E402
import housing_geom as h  # noqa: E402
import panel_geom as p  # noqa: E402
import pcbnew  # noqa: E402

BOARDS = os.path.join(HERE, "..", "..", "hardware", "controller")
PCB_GREEN, BLACK, WHITE, METAL = "#1f4a35", "#1b1c1f", "#e9e6dc", "#b9bcc0"
BOTTOM = b.BOARD_TOP + b.BOARD_T            # depth of the main board's underside
R_TOP = b.FLOOR + b.POST + b.BOARD_T        # the rear board's top above the table
FIELD = f"origin: [0, 0, {b.Z0:.3f} mm], z: [0, {-b.S:.6f}, {b.C:.6f}], x: [1, 0, 0]"
LEVEL = "origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0]"
BOSS, INSERT, INSERT_DEEP = 7.0, 4.0, 6.0   # M2.5 heat-set inserts
ARM = (14.0, 20.0)                          # depth of the arm to a boss that stands under the screen or a knob
CAP_LOW, STOP_LOW = 3.0, 4.0                # caps end here under the deck's top, so that a pressed one clears its switch
TRAVEL = 3.5                                # a key goes down this far; at 3.6 its roof meets the switch
DOME = 13.4                                 # rough: the stick's rubber boot as a ball round its pivot, so that the hole stays closed at every lean
PLATE = (8.5, 10.0)                         # floor of the key wells, with a hole for each switch


def n(v):
    return "0" if abs(v) < 5e-4 else f"{v:.3f}".rstrip("0").rstrip(".") + " mm"


def pt(*v):
    return "[" + ", ".join(n(x) for x in v) + "]"


class Part:
    def __init__(self, title, color, material="PETG", made="made by print"):
        self.head = ["partdown 3", f'part "{title}" {{', f'  material "{material}"', f'  color "{color}"', f"  {made}", ""]
        self.lines, self.tail, self.i = [], [], 0

    def add(self, *lines):
        self.lines += ["  " + x for x in lines]

    def shape(self, what, z0, z1, on="xy", color=None, cut=False, name=None):
        """An outline from z0 to z1 along the plane's normal."""
        self.i += 1
        name = name or f"f{self.i}"
        self.add(f"sketch {name}_plan on {on}({n(z0)}) {{ {name}_s = {what} }}" if on in ("xy", "xz", "yz") else f"sketch {name}_plan on {on} {{ {name}_s = {what} }}")
        if on in ("xy", "xz", "yz"):
            self.add(f"{name} = cut({name}_plan, depth: {n(z0 - z1)})" if cut else f"{name} = extrude({name}_plan, {n(z1 - z0)})")
        elif cut:
            self.add(f"{name} = cut({name}_plan, from: {n(-z1)}, depth: {n(z1 - z0)})")
        else:
            self.add(f"{name} = extrude({name}_plan, {n(z1 - z0)}, from: {n(z0)})")
        if color:
            self.tail.append(f'  color {name} "{color}"')
        return name

    def box(self, x0, y0, z0, x1, y1, z1, corner=0, **k):
        c = f", corner: {n(corner)}" if corner else ""
        return self.shape(f"rect({n(x1 - x0)}, {n(y1 - y0)}, center: {pt((x0 + x1) / 2, (y0 + y1) / 2)}{c})", z0, z1, **k)

    def gone(self, x0, y0, z0, x1, y1, z1, corner=0, **k):
        """The same box taken away; a cut goes down from its plane."""
        c = f", corner: {n(corner)}" if corner else ""
        return self.shape(f"rect({n(x1 - x0)}, {n(y1 - y0)}, center: {pt((x0 + x1) / 2, (y0 + y1) / 2)}{c})", *((z1, z0) if k.get("on", "xy") == "xy" else (z0, z1)), cut=True, **k)

    def rods(self, at, d, z0, z1, cut=False, **k):
        what = f"repeat(circle(d: {n(d)}), at: [{', '.join(pt(*a) for a in at)}])" if len(at) > 1 else f"circle(d: {n(d)}, center: {pt(*at[0])})"
        return self.shape(what, *((z1, z0) if cut and k.get("on", "xy") == "xy" else (z0, z1)), cut=cut, **k)

    def tube(self, d, bend, *pts, color=None):
        self.i += 1
        b_ = f", bend: {n(bend)}" if len(pts) > 2 else ""
        self.add(f"t{self.i} = tube(along: [{', '.join(pt(*q) for q in pts)}], d: {n(d)}{b_})")
        if color:
            self.tail.append(f'  color t{self.i} "{color}"')

    def write(self, folder, name):
        text = "\n".join(self.head + self.lines + [f"  frame seat = place({LEVEL})"] + self.tail + ["}", ""])
        open(os.path.join(folder, name + ".part.txt"), "w").write(text)


# ------------------------------------------------------------------ places on the boards

def places(path):
    board = pcbnew.LoadBoard(path)
    out = {}
    for f in board.GetFootprints():
        fab = [d.GetBoundingBox() for d in f.GraphicalItems() if d.GetLayer() == pcbnew.F_Fab and d.GetClass() == "PCB_SHAPE"]
        if fab:
            w = 0.05
            out[f.GetReference()] = (min(q.GetLeft() for q in fab) / 1e6 - b.OX + w, b.OY - max(q.GetBottom() for q in fab) / 1e6 + w,
                                     max(q.GetRight() for q in fab) / 1e6 - b.OX - w, b.OY - min(q.GetTop() for q in fab) / 1e6 - w,
                                     [(q.GetPosition().x / 1e6 - b.OX, b.OY - q.GetPosition().y / 1e6) for q in f.Pads()])
    return out


MAIN = places(os.path.join(BOARDS, "ptz-controller.kicad_pcb"))
REAR = places(os.path.join(BOARDS, "rear", "ptz-controller-rear.kicad_pcb"))


def mid(ref):
    return (MAIN[ref][0] + MAIN[ref][2]) / 2, (MAIN[ref][1] + MAIN[ref][3]) / 2


def plug_top(ref):
    """World place of the top of a plug on the main board, 9.8 mm over it with its mating half on; 8 mm for the small PH."""
    u, v = mid(ref)
    y, z = b.world(v, b.BOARD_TOP - (8.0 if ref == "J101" else 9.8))
    return u, y, z + 0.3


# ------------------------------------------------------------------ the housing

def kap():
    """The deck keeps its outside line for line; it becomes hollow and gets key wells with a floor, and bosses for the main board."""
    t = Part("Bovenschaal", "#26272a", made='made by print\n  or made by print(process: "SLS"), material "PA12"')
    t.add("// One folded sheet: the key field, a tight bend, and the screen side",
          "sketch side_view on yz(-109 mm) { fold = polygon([[-68 mm, 31.5 mm], [20 mm, 40.749 mm], [60.407 mm, 55.456 mm], [60.407 mm, 43.75 mm], [22.493 mm, 29.951 mm], [-68 mm, 20.439 mm]], corner: [0, 6 mm, 0, 0, 14 mm, 0]) }",
          "sheet = extrude(side_view, 218 mm)",
          "sketch plan on xy { outline = rect(218 mm, 128.407 mm, center: [0, -3.797 mm], corner: 9 mm) }",
          "corners = cut(plan, outside: true)",
          f"hollow = shell(open: sheet.side(fold.edge[3]) + sheet.side(fold.corner[4]) + sheet.side(fold.edge[4]), wall: {n(b.DECK_T)})",
          "crisp = chamfer(edges(sheet.side(fold.edge[0]) + sheet.side(fold.corner[1]) + sheet.side(fold.edge[1]), corners), 1 mm)",
          f"frame field = place({FIELD})",
          "frame rise = place(origin: [0, 20 mm, 40.749 mm], z: [0, -0.34202, 0.939693], x: [1, 0, 0])")
    t.add("// The keys lie in wells, so only 3.5 mm of each cap shows; the floor of a well has a hole for each switch")
    well_a = "rect({w}, {a}, center: [-48.4 mm, 2.614 mm], corner: 2.6 mm)"
    well_b = "rect({w}, {b}, center: [-48.4 mm, -37.405 mm], corner: 2.6 mm)"
    notch = "rect({x}, {x}, center: [{cx}, {cy}], corner: [2 mm, 0, 0, 0])"
    r = 1.5
    t.shape(well_a.format(w=n(95.6 + 2 * r), a=n(21.9 + 2 * r)), -PLATE[1], -1.5, on="field", name="tray_a")
    t.shape(well_b.format(w=n(95.6 + 2 * r), b=n(43.5 + 2 * r)) + " - " + notch.format(x=n(30), cx=n(-4.65 + r), cy=n(-52.638 - r)), -PLATE[1], -1.5, on="field", name="tray_b")
    bosses(t)
    t.shape(well_a.format(w=n(95.6), a=n(21.9)), -PLATE[0], 5, on="field", cut=True, name="well_a")
    t.shape(well_b.format(w=n(95.6), b=n(43.5)) + " - " + notch.format(x=n(30), cx=n(-4.65), cy=n(-52.638)), -PLATE[0], 5, on="field", cut=True, name="well_b")
    keys = [b.key(k) for k in b.KEYS.values()]
    t.shape(f"repeat(rect({n(14.6)}, {n(14.6)}), at: [{', '.join(pt(*k) for k in keys)}])", -PLATE[1] - 0.5, 0, on="field", cut=True, name="switches")
    u, v = b.STICK
    t.add("// rough: opening for the body of the assumed stick; its ring of 54 mm covers it")
    t.shape(f"rect({n(p.STICK_BODY + 0.8)}, {n(p.STICK_BODY + 0.8)}, center: {pt(u, v)}, corner: {n(6)})", -4, 5, on="field", cut=True, name="stick_hole")
    t.add("// Flush seat for the screen's glass, as wide as the row of keys, with a window under it",
          "sketch glass_plan on rise { seat_g = rect(93.6 mm, 27.4 mm, center: [-48.4 mm, 19 mm], corner: 2.2 mm) }",
          "glass = cut(glass_plan, depth: 1.5 mm)",
          "sketch window_plan on rise { window = rect(80 mm, 21 mm, center: [-48.4 mm, 19 mm]) }",
          "window = cut(window_plan, depth: 4 mm)")
    t.shape("rect(27.4 mm, 27.4 mm, center: [84 mm, 19 mm], corner: 3 mm)", -PLATE[1], -1.5, on="rise", name="stop_tray")
    t.add("sketch stop_plan on rise { well = rect(24.4 mm, 24.4 mm, center: [84 mm, 19 mm], corner: 2.6 mm) }",
          f"stop_well = cut(stop_plan, depth: {n(PLATE[0])})",
          "sketch stop_switch on rise { sq = rect(14.6 mm, 14.6 mm, center: [84 mm, 19 mm]) }",
          f"stop_hole = cut(stop_switch, depth: {n(PLATE[1] + 0.5)})",
          "sketch shafts_plan on rise { shafts = repeat(circle(d: 7.2 mm), at: [[17.5 mm, 19 mm], [36 mm, 19 mm]]) }",
          "shafts = cut(shafts_plan, depth: 4 mm)",
          "// Closed place for a focus knob, beside STOP",
          "sketch focus_plan on rise { ring = circle(d: 15 mm, center: [54.5 mm, 19 mm]) - circle(d: 14.4 mm, center: [54.5 mm, 19 mm]) }",
          "focus = cut(focus_plan, depth: 0.6 mm)",
          "sketch words on rise {",
          '  speed = text("SNELHEID", height: 2.5 mm, font: sans, at: [17.5 mm, 4 mm], align: center)',
          '  menu = text("MENU", height: 2.5 mm, font: sans, at: [36 mm, 4 mm], align: center)',
          "}", "print = extrude(words, 0.15 mm)")
    t.tail.append(f'  color print "#f1efe9"')
    return t


def bosses(t):
    t.add("// Bosses for the main board, square to it, with M2.5 inserts from below. why: at most 7 mm thick between the modules")
    straight = [x for x in b.HOLES if x[1] < 20]
    t.rods(straight, BOSS, -b.BOARD_TOP, -1.5, on="field", name="bosses")
    t.add("// Two holes lie under the screen and the knobs: those bosses hang on an arm from the deck in front of them")
    for i, (u, v) in enumerate(x for x in b.HOLES if x[1] > 20):
        lo = 14.0 if u < 0 else 20.6
        t.rods([(u, v)], BOSS, -b.BOARD_TOP, -ARM[0], on="field", name=f"boss_{i}")
        t.shape(f"rect({n(BOSS)}, {n(v - lo)}, center: {pt(u, (v + lo) / 2)})", -ARM[1], -ARM[0], on="field", name=f"arm_{i}")
        t.shape(f"rect({n(BOSS)}, {n(6)}, center: {pt(u, lo + 3)})", -ARM[1], -1.5, on="field", name=f"stem_{i}")
    t.rods(b.HOLES, INSERT, -b.BOARD_TOP - 1, -b.BOARD_TOP + INSERT_DEEP, on="field", cut=True, name="inserts")


def lijn():
    t = Part("Witte lijn", "#f1efe9", made='made by print\n  or made by print(process: "SLS"), material "PA12"')
    t.add("// Thin white ring between the two black parts: the shadow line of the head",
          "sketch side_view on yz(-109 mm) { fold = polygon([[-68 mm, 20.439 mm], [22.493 mm, 29.951 mm], [60.407 mm, 43.75 mm], [60.407 mm, 41.622 mm], [22.946 mm, 27.987 mm], [-68 mm, 18.428 mm]]) }",
          "sheet = extrude(side_view, 218 mm)",
          "sketch plan on xy { outline = rect(216 mm, 126.407 mm, center: [0, -3.797 mm], corner: 8 mm) }",
          "corners = cut(plan, outside: true)")
    y0, y1 = h.OUT_FRONT + h.FRONT_WALL, b.IN_REAR
    t.add(f"sketch inner_plan on xy {{ inner = rect({n(2 * b.IN_X)}, {n(y1 - y0)}, center: {pt(0, (y0 + y1) / 2)}, corner: 2.6 mm) }}", "inner = cut(inner_plan)")
    return t


def voet():
    t = Part("Voet", "#26272a", made='made by print\n  or made by print(process: "SLS"), material "PA12"')
    f, r, cut = h.OUT_FRONT, h.OUT_REAR, p.FOOT_BEVEL
    t.add(f"// Set back under the sheet. why: the front stands straight, so both boards fit behind it; its lowest {n(cut)} lean in at 45 degrees, the most that fits (owner)",
          f"sketch side_view on yz({n(-h.OUT_X)}) {{ wedge = polygon([{pt(f, 19.269)}, [22.946 mm, 27.987 mm], {pt(r, 40.894)}, {pt(r, 0)}, {pt(f + cut, 0)}, {pt(f, cut)}]) }}",
          f"body = extrude(side_view, {n(2 * h.OUT_X)})",
          "soft = fillet(edges(body.side(wedge.edge[2]), body.start + body.end) + edges(body.side(wedge.edge[5]), body.start + body.end) + edges(body.side(wedge.edge[4]), body.start + body.end), 5 mm)",
          f"hollow = shell(open: body.side(wedge.edge[0]) + body.side(wedge.edge[1]), wall: {n(b.WALL)})",
          f"frame field = place({FIELD})")
    t.add("// Posts under the main board, square to it; M2.5 x 10 screws from below")
    t.rods(b.HOLES, h.POST_D, -45, -BOTTOM, on="field", name="posts")
    t.rods(b.HOLES, h.POST_D + 2, -45, -BOTTOM - 2.7, on="field", name="post_feet")
    t.add("// Supports under the front keys and one between the rows, 0.2 mm under the board")
    t.rods(h.REST, h.REST_D, -45, -BOTTOM - h.REST_GAP, on="field", name="rests")
    t.add("// Posts under the rear board, 6 mm. why: a finger then fits under the network plug's clip. The fourth has no screw")
    t.rods(b.R_HOLES, h.POST_D + 2, 1, b.FLOOR + b.POST - 2.2, name="rear_feet")
    t.rods(b.R_HOLES, h.POST_D, 1, b.FLOOR + b.POST, name="rear_posts")
    t.rods([h.REAR_REST], h.REST_D, 1, b.FLOOR + b.POST, name="rear_rest")
    t.add("flat = cut(below: xy(0 mm))", "// and nothing of a post in front of the bevel")
    t.shape(f"polygon([{pt(f - 5, cut)}, {pt(f, cut)}, {pt(f + cut, 0)}, {pt(f + cut, -5)}, {pt(f - 5, -5)}])", h.OUT_X + 5, -h.OUT_X - 5, on="yz", cut=True, name="bevel")
    t.rods(b.HOLES, h.BORE, -46, -BOTTOM + 1, on="field", cut=True, name="bores")
    t.rods(b.HOLES, h.HEAD_D, -46, -BOTTOM - 2.7, on="field", cut=True, name="heads")
    t.rods(b.R_HOLES, h.BORE, -1, 12, cut=True, name="rear_bores")
    t.rods(b.R_HOLES, h.HEAD_D, -1, REAR_HEAD, cut=True, name="rear_heads")
    t.add("// The wall is 0.3 mm thinner beside the front key modules, from the inside")
    x0, x1 = h.FRONT_THIN
    t.gone(x0, f + h.FRONT_WALL, 8, x1, f + b.WALL + 0.5, 40, name="front_thin")
    t.add("// The back: two close openings, 0.3 mm round each connector. why: the owner wants no shared recess")
    u, w, z0, z1 = b.connector("ETH")
    g = h.GAP
    t.shape(f"rect({n(2 * w + 2 * g)}, {n(z1 - z0 + 2 * g)}, center: {pt(u, (z0 + z1) / 2)})", -50, -70, on="xz", cut=True, name="eth_opening")
    inside, skin = b.IN_REAR - 0.1, h.OUT_REAR - h.SKIN
    t.shape(f"polygon([{pt(skin, z1 + g)}, {pt(inside, z1 + g + skin - inside)}, {pt(inside, z1 + g)}])", u + w + g, u - w - g, on="yz", cut=True, name="eth_roof")
    u, w, z0, z1 = b.connector("USBC")
    t.shape(f"rect({n(2 * w + 2 * g)}, {n(z1 - z0 + 2 * g)}, center: {pt(u, (z0 + z1) / 2)}, corner: {n((z1 - z0) / 2 + g - 0.01)})", -50, -70, on="xz", cut=True, name="usb_opening")
    t.add("// The wall is 0.8 mm round USB-C, from the inside, under a 45 degree roof: the socket's board lies there")
    t.shape(f"polygon([{pt(inside, h.SKIN_LOW)}, {pt(skin, h.SKIN_LOW)}, {pt(skin, z1 + g)}, {pt(inside, z1 + g + skin - inside)}])", u + h.SKIN_U, u - h.SKIN_U, on="yz", cut=True, name="usb_pocket")
    return t


REAR_HEAD = 5.0         # M2.5 x 8 screws under the rear board: their heads end here above the table


# ------------------------------------------------------------------ what lies inside

def hoofdprint():
    t = Part("Hoofdprint", PCB_GREEN, "FR4", "bought")
    top = -b.BOARD_TOP
    t.box(b.U0, b.V0, -BOTTOM, b.U1, b.V1, top, corner=b.CORNER, name="plate")
    t.rods(b.HOLES, 3.2, -BOTTOM - 1, top + 1, cut=True, name="holes")
    t.add("// rough: sockets under the modules, as high as the module lies over the board")
    rows = []
    for ref, (_, _, _, _, pads) in MAIN.items():
        if ref.startswith("A3"):
            u, v = mid(ref)
            rows += [(u, v + 8.89, 12.7), (u, v - 8.89, 12.7)]
    t.shape(f"repeat(rect(12.7 mm, 2.5 mm), at: [{', '.join(pt(*r[:2]) for r in rows)}])", top, top + b.SOCKET, color=BLACK, name="key_sockets")
    for ref in ("A101", "A201"):
        pads = MAIN[ref][4]
        for i, u in enumerate(sorted({round(q[0], 2) for q in pads}) if ref == "A101" else [None]):
            col = [q for q in pads if u is None or abs(q[0] - u) < 0.1]
            x0, x1, y0, y1 = min(q[0] for q in col) - 1.25, max(q[0] for q in col) + 1.25, min(q[1] for q in col) - 1.25, max(q[1] for q in col) + 1.25
            t.box(x0, y0, top, x1, y1, top + b.SOCKET, color=BLACK, name=f"{ref.lower()}_socket_{i}")
    t.add("// Plugs with their mating half on")
    for ref in sorted(MAIN):
        if ref.startswith("J"):
            u0, v0, u1, v1, _ = MAIN[ref]
            t.box(u0, v0, top, u1, v1, top + (8.0 if ref == "J101" else 9.8), color=WHITE, name=ref.lower())
    t.add("// Regulators and port expander")
    for ref, tall in (("U101", 1.8), ("U102", 1.8), ("U301", 2.65)):
        u0, v0, u1, v1, _ = MAIN[ref]
        t.box(u0, v0, top, u1, v1, top + tall, color=BLACK, name=ref.lower())
    return t


def toets():
    t = Part("Toetsmodule", "#17181b", "FR4", "bought")
    face = -b.MODULE_TOP
    t.add("// Adafruit NeoKey 4978 with a switch in it; origin on the deck's top. rough: the switch is a plain MX shape")
    t.box(-9.48, -10.79, face - b.MODULE_T, 9.48, 10.79, face, corner=2.4, name="plate")
    t.box(-6.95, -6.95, face, 6.95, 6.95, face + 5.0, color="#3a3c41", name="low")
    t.box(-7.8, -7.8, face + 5.0, 7.8, 7.8, face + 6.0, color="#3a3c41", name="rim")
    t.shape("rect(13.4 mm, 13.4 mm)", face + 6.0, face + 11.6, color="#3a3c41", name="high")
    t.shape("rect(4.4 mm, 1.6 mm) + rect(1.6 mm, 4.4 mm)", face + 11.6, face + 11.6 - TRAVEL - 0.3, cut=True, name="slot")
    return t


def stempel():
    t = Part("Stempel van de toets", "#8a3b2e", "POM", "bought")
    t.add("// The switch's moving stem; it goes down with its cap. Origin on the deck's top")
    t.shape("rect(4 mm, 1.2 mm) + rect(1.2 mm, 4 mm)", 11.6 - b.MODULE_TOP, b.STEM - b.MODULE_TOP, name="stem")
    return t


def stick():
    """The joystick in three parts that move: its body, the neck that leans and the knob that twists."""
    w = p.STICK_BODY
    body = Part("Joystick", "#1d1e21", "PA12", "bought")
    body.add("// rough: sizes of the JH-D400X-R4; the owner's own stick is still to be measured. Ring on the deck, body under it",
             "sketch side on xz { half = polygon([[0, -2 mm], [27 mm, -2 mm], [27 mm, -1.2 mm], [25.8 mm, 0], [22 mm, 0], [21 mm, 1.2 mm], [16.5 mm, 2.6 mm], [14 mm, 4.2 mm], [0, 4.2 mm]]) }",
             "ring = revolve(side, axis: y)")
    body.box(-w / 2, -w / 2, -p.STICK_DOWN, w / 2, w / 2, -2, corner=5, name="under")
    body.rods([(0, 0)], 2 * DOME + 0.4, -10, 5, cut=True, name="room")
    arc = [(math.sqrt(DOME ** 2 - z * z), z) for z in (-4 + i * 15.9 / 14 for i in range(15))]
    neck = Part("Joystickhals", "#1d1e21", "PA12", "bought")
    neck.add("// Leans round the origin; the boot moves with it",
             f"sketch side on xz {{ half = polygon([[0, -4 mm], {', '.join(pt(*a) for a in arc)}, [6 mm, 12.4 mm], [6 mm, 23 mm], [0, 23 mm]]) }}", "neck = revolve(side, axis: y)")
    knob = Part("Joystickknop", "#1d1e21", "PA12", "bought")
    knob.add(f'param height = {n(p.STICK_UP)} in 40..70 mm "Height above its panel"',
             "sketch side on xz { half = polygon([[0, 23 mm], [16 mm, 23 mm], [17.5 mm, 24.5 mm], [17.5 mm, 35.4 mm], [16.7 mm, 35.4 mm], [16.7 mm, 36.6 mm], [17.2 mm, 36.6 mm], "
             "[15.6 mm, height - 1.5 mm], [14.6 mm, height - 0.5 mm], [0, height - 0.5 mm]]) }", "knob = revolve(side, axis: y)", "// Fine grip on the ring that twists, which is zoom",
             "sketch flute_plan on xy(35.4 mm) { flutes = spin(circle(d: 1.2 mm, center: [17.7 mm, 0]), count: 48) }", "flutes = cut(flute_plan, depth: 10.9 mm)",
             "sketch button_plan on xy(height - 0.6 mm) { button = circle(d: 9 mm) }", "button = extrude(button_plan, 0.6 mm)")
    knob.tail.append('  color button "#8f9298"')
    return {"stick": body, "hals": neck, "greep": knob}


def esp32():
    t = Part("ESP32-bordje", "#17181b", "FR4", "bought")
    z = -(b.MODULE_TOP + b.MODULE_T)
    u0, u1, v0, v1 = b.ESP_U - b.ESP_W / 2, b.ESP_U + b.ESP_W / 2, b.ESP_USB_V - b.ESP_L, b.ESP_USB_V
    t.add("// rough: a 30-pin WROOM devkit; its real size is still to be measured")
    t.box(u0, v0, z, u1, v1, z + b.MODULE_T, corner=1.5, name="plate")
    t.box(b.ESP_U - 9, v0 + 6.5, z + b.MODULE_T, b.ESP_U + 9, v0 + 25, z + b.MODULE_T + 3.2, color=METAL, name="shield")
    t.box(b.ESP_U - 4, v1 - 5.5, z + b.MODULE_T, b.ESP_U + 4, v1, z + b.MODULE_T + 2.7, color=METAL, name="usb")
    return t


def adc():
    t = Part("AD-omzetter ADS1115", "#23407a", "FR4", "bought")
    u0, v0, u1, v1, _ = MAIN["A201"]
    z = -(b.MODULE_TOP + b.MODULE_T)
    t.box(u0, v0, z, u1, v1, z + b.MODULE_T, corner=1, name="plate")
    t.box((u0 + u1) / 2 - 2, (v0 + v1) / 2 - 2, z + b.MODULE_T, (u0 + u1) / 2 + 2, (v0 + v1) / 2 + 2, z + b.MODULE_T + 1.2, color=BLACK, name="chip")
    return t


def achterprint():
    t = Part("Achterprint", PCB_GREEN, "FR4", "bought")
    z = R_TOP
    t.box(b.R_U0, b.R_V0, z - b.BOARD_T, b.R_U1, b.R_V1, z, corner=b.CORNER, name="plate")
    t.rods(b.R_HOLES, 3.2, z - 3, z + 1, cut=True, name="holes")
    u = b.USBC_HOLE[0]
    t.rods([(b.USBC_U - u, b.SADDLE_V), (b.USBC_U + u, b.SADDLE_V)], 2.6, z - 3, z + 1, cut=True, name="saddle_holes")
    pads = [q for ref in ("A501",) for q in REAR[ref][4]]
    for i, u in enumerate(sorted({round(q[0], 2) for q in pads})):
        col = [q[1] for q in pads if abs(q[0] - u) < 0.1]
        t.box(u - 1.25, min(col) - 1.25, z, u + 1.25, max(col) + 1.25, z + b.HEADER, color=BLACK, name=f"header_{i}")
    t.add("// Four straight wires between this board and the USB-C board: GND, D+, D-, VBUS")
    x, top = REAR["A502"], b.connector("USBC")[2] - b.USBC_T
    row = sorted(q for q in x[4] if abs(q[1] - (b.FACE_V - 12.42)) < 0.1)
    t.rods([row[i] for i in (0, 5, 6, 7)], 0.9, z, top, color="#c9a14a", name="wires")
    return t


def netwerk():
    t = Part("Netwerkmodule", "#1c2f5e", "FR4", "bought")
    u, w, z0, z1 = b.connector("ETH")
    v1 = b.FACE_V - b.ETH_OVER
    t.add("// WIZ850io. rough: the jack's height is assumed")
    t.box(b.ETH_U - b.ETH_W / 2, v1 - b.ETH_L, z0 - b.MODULE_T, b.ETH_U + b.ETH_W / 2, v1, z0, name="plate")
    t.box(u - w, b.FACE_V - 21.1, z0, u + w, b.FACE_V, z1, color=METAL, name="jack")
    t.add("// Mouth of the jack, with the notch for the clip")
    m = (z0 + z1) / 2
    t.shape(f"rect(11.8 mm, 7.4 mm, center: {pt(u, m + 0.6)}) + rect(6 mm, 2.4 mm, center: {pt(u, m - 4)}) + rect(3.4 mm, 1.6 mm, center: {pt(u, m - 5.6)})", -(b.FACE_V - 13), -(b.FACE_V + 1), on="xz", cut=True, name="mouth", color=BLACK)
    return t


def usbc():
    t = Part("USB-C-bordje", "#1c5c3a", "FR4", "bought")
    u, w, z0, z1 = b.connector("USBC")
    v1 = b.FACE_V - b.USBC_OVER
    t.add("// Pololu 3411 (usb07b), from its drawing")
    t.box(u - b.USBC_W / 2, v1 - b.USBC_L, z0 - b.USBC_T, u + b.USBC_W / 2, v1, z0, name="plate")
    x, y = b.USBC_HOLE
    t.rods([(u - x, v1 - y), (u + x, v1 - y)], 2.18, z0 - 2, z0 + 1, cut=True, name="holes")
    m, r = (z0 + z1) / 2, (z1 - z0) / 2
    t.shape(f"rect({n(2 * w)}, {n(2 * r)}, center: {pt(u, m)}, corner: {n(r - 0.03)})", -b.FACE_V, -(b.FACE_V - 7.3), on="xz", color=METAL, name="shell")
    t.shape(f"rect({n(2 * w - 0.7)}, {n(2 * r - 0.7)}, center: {pt(u, m)}, corner: {n(r - 0.7)}) - rect(6.6 mm, 0.7 mm, center: {pt(u, m)})", -(b.FACE_V - 6), -(b.FACE_V + 1), on="xz", cut=True, color=BLACK, name="mouth")
    return t


def zadel():
    t = Part("Zadel onder USB-C", "#3b3d42")
    u, z0, z1 = b.USBC_U, R_TOP, R_TOP + b.USBC_POST
    lo, face = b.SADDLE_V - 2.7, b.FACE_V - b.USBC_OVER - 0.2
    x, y = b.USBC_HOLE
    t.add("// Carries the USB-C board at the height of the network jack; the middle is lower, clear of the socket's legs",
          "// Two M2 screws from above, and two from below through the rear board")
    base = b.IN_REAR - 0.3
    side = f"polygon([{pt(lo, z0)}, {pt(base, z0)}, {pt(base, h.SKIN_LOW + 0.5)}, {pt(face, h.SKIN_LOW + 0.5 + face - base)}, {pt(face, z1)}, {pt(lo, z1)}])"
    t.shape(side, u - b.USBC_W / 2, u + b.USBC_W / 2, on="yz", name="block")
    t.gone(u - 5.2, lo - 1, z1 - 1.5, u + 5.2, face + 1, z1 + 1, name="low")
    v1 = b.FACE_V - b.USBC_OVER - y
    t.rods([(u - x, v1), (u + x, v1)], 1.7, z1 - 5.6, z1 + 1, cut=True, name="top_screws")
    t.rods([(u - x, b.SADDLE_V), (u + x, b.SADDLE_V)], 1.7, z0 - 1, z0 + 5.2, cut=True, name="low_screws")
    return t


def klem():
    t = Part("Klem voor de snoeren", "#3b3d42")
    z = R_TOP
    (a, v), (c, _) = b.R_HOLES[:2]
    t.add("// Holds the leads on the rear board, so a pull does not reach the solder; M2.5 inserts, screws from below")
    t.box(b.R_U0 + 0.1, b.R_V0, z + 3.0, b.R_U1 - 0.1, b.R_V0 + 6.4, z + 6, name="bar")
    t.box(b.R_U0 + 0.1, b.R_V0, z, a + 3.4, b.R_V0 + 6.4, z + 5, name="left")
    t.box(c - 3.4, b.R_V0, z, b.R_U1 - 0.1, b.R_V0 + 6.4, z + 5, name="right")
    t.box(a, b.R_V0, z + WIRE, c, b.R_V0 + 0.9, z + 5, name="lip")
    t.rods([(a, v), (c, v)], INSERT, z - 1, z + 5, cut=True, name="inserts")
    return t


WIRE = 1.3              # room under the clamp's lip for wires of 1.2 mm

# ------------------------------------------------------------------ the leads, as bundles; rough: their course is a proposal


def leads():
    z = R_TOP
    flat = 1.2
    net = Part("Snoer netwerk", "#3f6fb5", "PVC", "bought")
    x0, y0, x1, _, _ = REAR["J501"]
    net.box(x0 + 0.4, b.R_V0 - 1.6, z, x1 - 0.4, b.R_V0 + 2.6, z + flat, name="ribbon")
    x, y, top = plug_top("J102")
    x -= 3.8
    net.tube(3.6, 2.2, (50.4, b.R_V0 - 1.0, z + 1.8), (50.4, 15.5, z + 1.8), (50.4, 15.5, 18.9), (50.4, 25.4, 18.9), (x, 25.4, 18.9), (x, 25.4, 29), (x, y, 29), (x, y, top))
    power = Part("Snoer 5 V", "#a83232", "PVC", "bought")
    power.shape("stroke([[67.4 mm, 35 mm], [67.4 mm, 31.5 mm], [75.2 mm, 29 mm], [75.2 mm, 19.6 mm]], width: 2.6 mm)", z, z + flat, name="ribbon")
    x, y, top = plug_top("J101")
    power.tube(2.4, 2, (75.2, b.R_V0 - 1.0, z + 1.2), (75.2, 10, z + 1.2), (75.2, 10, 6), (34.5, 10, 6), (34.5, 10, 19), (34.5, 17, 19), (3, 17, 19), (3, 17, 23.2), (3, 24.6, 23.2), (3, 24.6, 28), (x, y, 28), (x, y, top))
    usb = Part("USB-snoer naar het ESP32-bordje", "#2b2c30", "PVC", "bought")
    x0, _, x1, _, _ = REAR["J503"]
    usb.box(x0 + 0.4, b.R_V0 - 1.6, z, x1 - 0.4, b.R_V0 + 2.6, z + flat, name="ribbon")
    y, zz = b.world(b.ESP_USB_V + b.PLUG_L - 3.2, b.MODULE_TOP - b.USB_MID)
    usb.tube(3.4, 2.5, (67.4, b.R_V0 - 1.0, z + 1.7), (67.4, 8, z + 1.7), (67.4, 8, 19), (38, 8, 26), (38, y, zz + 0.8), (b.ESP_U + b.PLUG_W / 2 - 1, y, zz + 0.8))
    corner = [b.world(v, d) for v, d in ((b.ESP_USB_V + 0.1, b.MODULE_TOP - b.USB_MID - b.PLUG_H / 2), (b.ESP_USB_V + b.PLUG_L, b.MODULE_TOP - b.USB_MID - b.PLUG_H / 2),
                                         (b.ESP_USB_V + b.PLUG_L, b.MODULE_TOP - b.USB_MID + b.PLUG_H / 2), (b.ESP_USB_V + 0.1, b.MODULE_TOP - b.USB_MID + b.PLUG_H / 2))]
    usb.shape(f"polygon([{', '.join(pt(*q) for q in corner)}])", b.ESP_U - b.PLUG_W / 2, b.ESP_U + b.PLUG_W / 2, on="yz", name="plug")
    out = {"snoer_netwerk": net, "snoer_5v": power, "snoer_usb": usb}

    def panel(ref, title, d, bend, *way):
        """A lead from a plug on the main board: up to the first height, then along the way."""
        sx, sy, sz = plug_top(ref)
        lead = out["snoer_" + ref.lower()] = Part("Snoer " + title, "#55585f", "PVC", "bought")
        lead.tube(d, bend, (sx, sy, sz), (sx, sy, way[0]), *[(sx if x is None else x, sy if y is None else y, z) for x, y, z in way[1:]])
    panel("J401", "scherm", 2.4, 2, 32.6)
    panel("J301", "STOP", 2.6, 2, 29, (None, 41, 29), (60, 41, 30.5), (70, 36.4, 26.5), (77.4, 36.4, 25.4))
    panel("J403", "snelheidsknop", 2.2, 1.6, 31, (3.6, 24.2, 31), (3.6, 24.2, 36.2), (17.5, 24.2, 36.2), (17.5, 31.2, 39))
    panel("J402", "menuknop", 2.2, 1.6, 36, (4, None, 36), (9, 19, 36), (36, 19, 36), (36, 33, 38))
    panel("J205", "joystickknop", 2.2, 1.2, 35.6, (None, 17.4, 35.6), (3, 17.4, 35.6), (9, 15.6, 35.6), (45, 15.6, 35.6), (47, 0.4, 28))
    panel("J202", "joystick tilt", 2.2, 1.6, 25, (37.3, -36, 25))
    panel("J201", "joystick pan", 2.2, 1.6, 28.4, (25.5, -30, 28.4), (37.3, -30, 27.5))
    panel("J203", "joystick zoom", 2.2, 1.6, 22, (30, -47, 22), (37.3, -39, 21.5))
    return out


# ------------------------------------------------------------------ bought bodies under the deck, and the screws

LEADS = leads()


def under_deck():
    out = {}
    for name, title, key in (("potmeter", "Potmeter", "speed"), ("draaigever", "Draaigever", "MENU")):
        wide, half, deep = b.BODIES[key]
        t = Part(title, "#6b6e74", "PA12", "bought")
        t.add("// rough: the largest candidate; origin on the deck's top")
        t.box(-wide, -half, -deep, wide, half, -b.DECK_T, name="body")
        t.rods([(0, 0)], 6.8, -b.DECK_T, 0.5, color=METAL, name="bush")
        out[name] = t
    wide, half, deep = b.BODIES["screen"]
    t = Part("Schermmodule", "#17181b", "FR4", "bought")
    t.add("// rough: the 3.12 inch screen on its board, behind the glass")
    t.box(-wide, -half, -deep, wide, half, -b.DECK_T, name="body")
    out["schermmodule"] = t
    t = Part("Schroef", METAL, "304 stainless", "bought")
    t.add("param d = 2.5 mm in 1.5..3 mm", "param head = 4.5 mm in 3..6 mm", "param tall = 1.6 mm in 1..3 mm", "param long = 10 mm in 4..20 mm",
          "// Head below the origin, shank above it. rough: no thread",
          "sketch head_plan on xy(-tall) { h = circle(d: head) }", "cap = extrude(head_plan, tall)",
          "sketch shank_plan on xy { s = circle(d: d) }", "shank = extrude(shank_plan, long)",
          "sketch drive_plan on xy(-tall) { x = ngon(6, across: d * 0.55) }", "drive = cut(drive_plan, from: -tall * 0.6, depth: tall * 0.6)")
    out["schroef"] = t
    t = Part("Moer M2,5", METAL, "304 stainless", "bought")
    t.shape("ngon(6, across: 5 mm) - circle(d: 2.6 mm)", 0, 2, name="nut")
    out["moer"] = t
    return out


def caps(folder):
    """The keys: the caps keep their top, and become hollow and shorter below."""
    for f in sorted(os.listdir(folder)):
        k = re.match(r"(kop_\w|preset_\d|laag|stop)\.part\.txt$", f)
        if not k:
            continue
        path = os.path.join(folder, f)
        text = open(path).read()
        low, side, inner = (STOP_LOW, "22 mm, 22 mm", "18 mm, 18 mm") if k[1] == "stop" else (CAP_LOW, "17 mm, 19.5 mm", "14 mm, 16.4 mm")
        text = re.sub(r"xy\(-[\d.]+ mm\) \{ cap = rect\([^}]*\}", f"xy({n(-low)}) {{ cap = rect({side}, corner: 2 mm) }}", text)
        text = re.sub(r"extrude\(cap_plan, [\d.]+ mm", f"extrude(cap_plan, {n(low + 3.5)}", text)
        text = re.sub(r"  // Hollow.*?\n  frame seat", "  frame seat", text, flags=re.S)
        roof = 3.5 - b.CAP_ROOF
        text = text.replace("  frame seat", f"  // Hollow over its switch, with a roof of {b.CAP_ROOF} mm. rough: without the cross that grips the stem\n"
                            f"  sketch room_plan on xy({n(roof)}) {{ room = rect({inner}, corner: 1 mm) }}\n  room = cut(room_plan, depth: 20 mm)\n  frame seat")
        open(path, "w").write(text)


def assembly(folder):
    path = os.path.join(folder, "main.asm.txt")
    text = open(path).read()
    text = re.sub(r"  // --- inside.*?// --- end\n", "", text, flags=re.S)
    text = re.sub(r"^.*poorten.*\n", "", text, flags=re.M)
    use, put = [], []

    def place(name, part, origin="origin: [0, 0, 0]", axes="z: [0, 0, 1], x: [1, 0, 0]", args=""):
        use.append(f'  use {name} = part("{part}.part"{args})')
        put.append(f"  frame op_{name} = place({origin}, {axes})")
        put.append(f"  joint zet_{name} = fixed(op_{name}, {name}.seat, same_way: true)")
    slope = f"z: [0, {-b.S:.6f}, {b.C:.6f}], x: [1, 0, 0]"
    side = "z: [0, -0.34202, 0.939693], x: [1, 0, 0]"

    def on_board(u, v, d):
        y, z = b.world(v, d)
        return f"origin: {pt(u, y, z)}"
    for x in ("hoofdprint", "esp32", "adc"):
        place(x, x, on_board(0, 0, 0), slope)
    for i, k in enumerate(b.KEYS.values()):
        place(f"toets_{i + 1}", "toets", on_board(*b.key(k), 0), slope)

    def on_deck(k):
        return f"origin: {pt(*p.point(k)[0])}"
    place("toets_stop", "toets", on_deck("STOP"), side)
    for x, k in (("potmeter", "speed"), ("draaigever", "MENU"), ("schermmodule", "screen")):
        place(x, x, on_deck(k), side)
    for x in ("achterprint", "netwerk", "usbc", "zadel", "klem", *LEADS):
        place(x, x)
    for i, (u, v) in enumerate(b.HOLES):
        place(f"schroef_{i + 1}", "schroef", on_board(u, v, BOTTOM + 2.7), slope)
    for i, (u, v) in enumerate(b.R_HOLES):
        place(f"schroef_{i + 6}", "schroef", f"origin: {pt(u, v, REAR_HEAD)}", args=", long: 8 mm")
    place("moer", "moer", f"origin: {pt(*b.R_HOLES[2], R_TOP)}")
    x, y = b.USBC_HOLE
    small = ", d: 1.6 mm, head: 3.8 mm, tall: 1.6 mm, long: 6 mm"
    for i, s in enumerate((-1, 1)):
        place(f"m2_{i + 1}", "schroef", f"origin: {pt(b.USBC_U + s * x, b.FACE_V - b.USBC_OVER - y, b.connector('USBC')[2])}", "z: [0, 0, -1], x: [1, 0, 0]", small)
        place(f"m2_{i + 3}", "schroef", f"origin: {pt(b.USBC_U + s * x, b.SADDLE_V, R_TOP - b.BOARD_T)}", args=small)
    keys = re.findall(r"^  frame op_(kop_\w|preset_\d|laag\w*|stop) ", text, flags=re.M)
    for k in keys:
        text = re.sub(rf"  joint \w+ = \w+\(op_{k}, .*", f"  joint druk_{k} = prismatic(op_{k}, {k}.seat, same_way: true, limit: {-TRAVEL}..0 mm, at: 0 mm)", text)
        use.append(f'  use stempel_{k} = part("stempel.part")')
        put.append(f"  joint zet_stempel_{k} = fixed({k}.seat, stempel_{k}.seat, same_way: true)")
    text = re.sub(r"  joint \w+ = \w+\(op_knop, .*", "  joint draai_snelheid = revolute(op_knop, knop.seat, same_way: true, limit: -135..135 deg, at: 0 deg)", text)
    text = re.sub(r"  joint \w+ = \w+\(op_knop_2, .*", "  joint draai_menu = revolute(op_knop_2, knop_2.seat, same_way: true)", text)
    use += ['  use hals = part("hals.part")', '  use greep = part("greep.part")']
    put += [f"  joint leun = ball(stick.seat, hals.seat, same_way: true, limit: {p.STICK_TILT:.0f} deg, twist: false)",
            "  joint draai_zoom = revolute(hals.seat, greep.seat, same_way: true, limit: -30..30 deg, at: 0 deg)"]
    text = text.replace("  frame op_kap", "  // --- inside: both boards, from design_3d.py in the project's repository\n" + "\n".join(use) + "\n  // --- end\n  frame op_kap", 1)
    text = text.rstrip().rstrip("}") + "  // --- inside, places\n" + "\n".join(put) + "\n  // --- end\n}\n"
    open(path, "w").write(text)


if __name__ == "__main__":
    if len(sys.argv) != 2 or not os.path.exists(os.path.join(sys.argv[1], "main.asm.txt")):
        sys.exit(__doc__)
    folder = sys.argv[1]
    parts = {"kap": kap(), "lijn": lijn(), "voet": voet(), "hoofdprint": hoofdprint(), "toets": toets(), "stempel": stempel(), **stick(), "esp32": esp32(), "adc": adc(), "achterprint": achterprint(),
             "netwerk": netwerk(), "usbc": usbc(), "zadel": zadel(), "klem": klem(), **LEADS, **under_deck()}
    for name, part in parts.items():
        part.write(folder, name)
    caps(folder)
    assembly(folder)
    old = os.path.join(folder, "poorten.part.txt")
    if os.path.exists(old):
        os.remove(old)
    print(f"{len(parts)} parts written to {folder}")
