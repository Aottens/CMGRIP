#!/usr/bin/env python3
"""Check the controller's two board files against their spec (CBB-17 to CBB-26), and run DRC with schematic parity.

Run with KiCad's Python, from the repo root:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 hardware/controller/check_layout.py
Places come from mechanica/controller/panel_geom.py through board_geom.py; nothing is stated again here. One function per
criterion (cbb_17_... is CBB-17). Exit code 0 only when everything holds.
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "calc"), os.path.join(HERE, "..", "..", "mechanica", "controller")]
import board_geom as g  # noqa: E402
import controller as calc  # noqa: E402
import housing_geom as housing  # noqa: E402
import pcbnew  # noqa: E402

PCB = os.path.join(HERE, "ptz-controller.kicad_pcb")
REAR = os.path.join(HERE, "rear", "ptz-controller-rear.kicad_pcb")
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
fails = []
# height over the board by footprint name, mm, from the makers' package drawings
HEIGHT = {"R_0603": 0.55, "C_0603": 0.95, "C_0805": 1.45, "CP_EIA-3216-18": 1.8, "SOT-223": 1.8, "SOIC-28W": 2.65, "TestPoint": 0.0, "SolderJumper": 0.0}
UNDER_MODULE = 3.0
ANT_IN, ANT_OUT, ANT_HALF = 6.5, 5.0, 9.5      # the free zone: under the WROOM's antenna and 5 mm beyond its end, as wide as the WROOM
SUPPLY = {"VBUS", "+3V3", "+3V3_ETH", "LED_V"}
# pin names on the silkscreen, in pin order; from the spec's "Nets by circuit"
PIN_NAMES = {**{f"J20{n}": "H W L" for n in range(1, 5)}, "J205": "SW GND", "J301": "V+ GND IN SW K OUT", "J401": "GND 3V3 SCL SDA RES",
             "J402": "A GND B SW", "J403": "H W GND",
             "J101": "5V GND", "J102": "CS SI SO GND SCK 3V3 RST INT"}
PLUG_NAMES = {"J201": "PAN", "J202": "TILT", "J203": "ZOOM", "J204": "FOCUS", "J205": "BUTTON", "J301": "STOP", "J401": "SCREEN",
              "J402": "MENU", "J403": "SPEED", "J101": "POWER", "J102": "NETWORK"}
REAR_PINS = {"J501": PIN_NAMES["J102"], "J502": PIN_NAMES["J101"], "J503": "5V D- D+ GND"}
REAR_NAMES = {"J501": "NETWORK", "J502": "POWER", "J503": "ESP32 USB"}
KEY_NAMES = {"heads layer": "HEADS", "presets layer": "PRESETS"}


def check(ok, text):
    print(("ok    " if ok else "FAIL  ") + text)
    if not ok:
        fails.append(text)


def uv(p):
    return p.x / 1e6 - g.OX, g.OY - p.y / 1e6


def box(b):
    """(u0, v0, u1, v1) of a KiCad box."""
    return (b.GetLeft() / 1e6 - g.OX, g.OY - b.GetBottom() / 1e6, b.GetRight() / 1e6 - g.OX, g.OY - b.GetTop() / 1e6)


def hit(a, b):
    e = 1e-3                    # touching is not overlapping
    return a[0] < b[2] - e and b[0] < a[2] - e and a[1] < b[3] - e and b[1] < a[3] - e


def to_box(p, b):
    return math.hypot(max(b[0] - p[0], 0, p[0] - b[2]), max(b[1] - p[1], 0, p[1] - b[3]))


def to_line(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = 0 if dx == dy == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def load(path=PCB):
    global board, FPS, TRACKS, VIAS, TEXTS, MODULES
    board = pcbnew.LoadBoard(path)
    FPS = {fp.GetReference(): fp for fp in board.GetFootprints()}
    TRACKS = [t for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T]
    VIAS = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    TEXTS = [d for d in board.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)]
    MODULES = {r: body(r) for r in FPS if r.startswith("A")}


def pad(ref, num):
    return next(p for p in FPS[ref].Pads() if p.GetNumber() == str(num))


def body(ref):
    """A part's outline on the fab layer: of a module, the module that plugs in there."""
    bs = [box(d.GetBoundingBox()) for d in FPS[ref].GraphicalItems() if d.GetLayer() == pcbnew.F_Fab and d.GetClass() == "PCB_SHAPE"]
    if not bs:                  # a test point or a jumper: its pads
        bs = [box(p.GetBoundingBox()) for p in FPS[ref].Pads()]
    w = 0.05                    # half the width of the drawn line
    return (min(b[0] for b in bs) + w, min(b[1] for b in bs) + w, max(b[2] for b in bs) - w, max(b[3] for b in bs) - w)


def name(ref):
    return FPS[ref].GetFPID().GetLibItemName().wx_str()


def holes():
    return {r: uv(fp.GetPosition()) for r, fp in FPS.items() if re.fullmatch(r"H\d", r)}


def outline_and_holes(what, u0, v0, u1, v1, at):
    pts = [uv(p) for d in board.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts for p in (d.GetStart(), d.GetEnd())]
    out = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
    check(max(abs(a - b) for a, b in zip(out, (u0, v0, u1, v1))) < 0.01, f"{what} outline {out[2] - out[0]:.1f} x {out[3] - out[1]:.1f} mm")
    check(sorted((round(u, 2), round(v, 2)) for u, v in holes().values()) == sorted(at)
          and all(p.GetDrillSize().x == 3200000 and p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH for h in holes() for p in FPS[h].Pads()),
          f"{what} {len(holes())} unplated holes of 3.2 mm in their places")


def cbb_17_places():
    off = {ref: math.dist(uv(FPS[ref].GetPosition()), g.key(k)) for ref, k in g.KEYS.items()}
    check(len(off) == 14 and max(off.values()) <= 0.05, f"CBB-17 the {len(off)} keys are at most {max(off.values()):.3f} mm from their place in panel_geom.py")
    turned = {ref for ref in g.KEYS if abs(FPS[ref].GetOrientationDegrees()) != 180}
    check(not turned, "CBB-17 every key module has its light at the far side" + (f", not {turned}" if turned else ""))
    outline_and_holes("CBB-17", g.U0, g.V0, g.U1, g.V1, g.HOLES)
    b = MODULES["A101"]
    want = (g.ESP_U - g.ESP_W / 2, g.ESP_USB_V - g.ESP_L, g.ESP_U + g.ESP_W / 2, g.ESP_USB_V)
    check(max(abs(x - y) for x, y in zip(b, want)) <= 0.1 and uv(pad("A101", 1).GetPosition())[0] < g.ESP_U,
          "CBB-17 the ESP32 board is in its place, USB to the rear, pad 1 on the left")


def cbb_18_19_room():
    u0, u1 = g.STICK[0] - g.panel.STICK_BODY / 2, g.STICK[0] + g.panel.STICK_BODY / 2
    stick = (u0, g.STICK[1] - g.panel.STICK_BODY / 2, u1, g.STICK[1] + g.panel.STICK_BODY / 2)

    def gap(b):
        return math.hypot(max(stick[0] - b[2], 0, b[0] - stick[2]), max(stick[1] - b[3], 0, b[1] - stick[3]))
    parts = {r: body(r) for r in FPS if not r.startswith(("H", "TP", "JP"))}
    near = min(parts, key=lambda r: gap(parts[r]))
    check(gap(parts[near]) >= g.MIN["stick"], f"CBB-18 {near} comes closest to the stick's body: {gap(parts[near]):.1f} mm, at least {g.MIN['stick']}")
    edge = (g.U0, g.V0, g.U1, g.V1)
    over = [r for r, b in parts.items() if r not in MODULES and (b[0] < edge[0] or b[1] < edge[1] or b[2] > edge[2] or b[3] > edge[3])]
    check(not over, "CBB-19 no part but a module reaches over the edge" + (f": {over}" if over else ""))
    out = [r for r, b in MODULES.items() if min(b[0] + g.IN_X, g.IN_X - b[2], g.world(b[1], g.MODULE_TOP)[0] - g.IN_FRONT) < g.MIN["module"]]
    check(not out, "CBB-19 every module is inside the housing" + (f", not {out}" if out else ""))
    clash = [(a, b) for a in parts for b in parts if a < b and not (a in MODULES) ^ (b in MODULES) and hit(parts[a], parts[b])]
    clash += [(a, b) for a in MODULES for b in parts if b.startswith("J") and hit(MODULES[a], parts[b])]
    plug = (g.ESP_U - g.PLUG_W / 2, g.ESP_USB_V, g.ESP_U + g.PLUG_W / 2, g.ESP_USB_V + g.PLUG_L)
    clash += [("the micro-USB plug", b) for b in parts if b.startswith("J") and hit(plug, parts[b])]
    check(not clash, "CBB-19 no two modules, and no module and plug, in the same place" + (f": {clash}" if clash else ""))


def cbb_21_under_modules():
    tall, unknown = [], []
    for r in FPS:
        if r in MODULES or r.startswith(("H", "J2", "J3", "J4")) or not any(hit(body(r), b) for b in MODULES.values()):
            continue
        h = [v for k, v in HEIGHT.items() if name(r).startswith(k)]
        (unknown if not h else tall if h[0] > UNDER_MODULE else []).append(r)
    check(not tall and not unknown, f"CBB-21 parts under a module are at most {UNDER_MODULE} mm high" + (f"; too high {tall}, unknown {unknown}" if tall or unknown else ""))
    rooms = {k: v for k, v in g.rooms().items() if v[0] < v[1] - 1e-9}
    check(not rooms, f"CBB-18 to 21 the {len(g.rooms())} minimums of board_geom.py hold" + (f", not {rooms}" if rooms else ""))


def cbb_22_antenna():
    end = g.ESP_USB_V - g.ESP_L
    zone = (g.ESP_U - ANT_HALF, end - ANT_OUT, g.ESP_U + ANT_HALF, end + ANT_IN)
    free = pcbnew.SHAPE_POLY_SET()
    free.NewOutline()
    for u, v in ((zone[0], zone[1]), (zone[2], zone[1]), (zone[2], zone[3]), (zone[0], zone[3])):
        free.Append(pcbnew.FromMM(g.OX + u), pcbnew.FromMM(g.OY - v))
    bad = [f"track {t.GetNetname()}" for t in TRACKS if free.Collide(pcbnew.SEG(t.GetStart(), t.GetEnd()), t.GetWidth() // 2)]
    bad += [f"via {v.GetNetname()}" for v in VIAS if hit(box(v.GetBoundingBox()), zone)]
    bad += [r for r in FPS if r != "A101" and hit(body(r), zone)]
    bad += [f"A101.{p.GetNumber()}" for p in FPS["A101"].Pads() if hit(box(p.GetBoundingBox()), zone)]
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for layer in z.GetLayerSet().Seq():
            poly = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(layer))
            poly.BooleanIntersection(free)
            if poly.Area() > 1e6:
                bad.append(f"pour {z.GetNetname()} on {board.GetLayerName(layer)}, {poly.Area() / 1e12:.1f} mm2")
    check(not bad, f"CBB-22 {zone[2] - zone[0]:.0f} x {zone[3] - zone[1]:.0f} mm at the antenna is free of copper, parts and holes" + (f": {bad[:6]}" if bad else ""))


def cbb_23_sides_and_holes(plugs=r"J\d"):
    flipped = [r for r, fp in FPS.items() if fp.IsFlipped()]
    check(not flipped, f"CBB-23 all {len(FPS)} footprints are on the top side" + (f", not {flipped}" if flipped else ""))
    hidden = [r for r in FPS if r.startswith(("TP", "JP")) and any(hit(box(p.GetBoundingBox()), b) for p in FPS[r].Pads() for b in MODULES.values())]
    check(not hidden, "CBB-23 no test point or jumper is under a module" + (f": {hidden}" if hidden else ""))
    near = []
    for h, c in holes().items():
        near += [f"{r}.{p.GetNumber()} at {h}" for r, fp in FPS.items() if r != h for p in fp.Pads() if to_box(c, box(p.GetBoundingBox())) < 3.5]
        near += [f"track {t.GetNetname()} at {h}" for t in TRACKS if to_line(c, uv(t.GetStart()), uv(t.GetEnd())) - t.GetWidth() / 2e6 < 3.5 - 1e-3]
        near += [f"via {v.GetNetname()} at {h}" for v in VIAS if math.dist(c, uv(v.GetPosition())) - v.GetWidth(pcbnew.F_Cu) / 2e6 < 3.5 - 1e-3]
        near += [f"{r} at {h}" for r, b in {**MODULES, **{r: body(r) for r in FPS if re.match(plugs, r)}}.items() if to_box(c, b) < 3.5]
    check(not near, "CBB-23 a 7 mm circle round every hole is free, also of modules and plugs above it" + (f": {sorted(set(near))[:6]}" if near else ""))


def near(p, text, far):
    return any(t.GetText() == text and to_box(p, box(t.GetBoundingBox())) <= far for t in TEXTS if t.GetLayer() == pcbnew.F_SilkS)


def title_and_plugs(board_name, pin_names, plug_names):
    title = [t.GetText() for t in TEXTS if all(x in t.GetText() for x in (board_name, "REV A", "TRIAL")) and re.search(r"20\d\d-\d\d-\d\d", t.GetText())]
    check(len(title) == 1, f"CBB-24 board name, revision, date and TRIAL on the board: {title}")
    small = [t.GetText() for t in TEXTS if t.GetTextHeight() < 799000 or t.GetTextThickness() < 149000]
    check(not small, "CBB-24 no text under 0.8 mm with a 0.15 mm stroke" + (f": {small}" if small else ""))
    missing = []
    for ref, pins in pin_names.items():
        for i, n in enumerate(pins.split(), 1):
            if not near(uv(pad(ref, i).GetPosition()), n, 5.0):
                missing.append(f"{ref}.{i} {n}")
        b = body(ref)
        if not near(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), plug_names[ref], 10.0):
            missing.append(f"{ref} {plug_names[ref]}")
    return missing


def cbb_24_silkscreen():
    words = [t.GetText() for t in TEXTS]
    missing = title_and_plugs("PTZ CONTROLLER", PIN_NAMES, PLUG_NAMES)
    missing += [f"{ref} {k}" for ref, k in g.KEYS.items() if not near(g.key(k), KEY_NAMES.get(k, k), 8.0)]
    volts = {"VBUS": "VBUS 5V", "+3V3_ETH": "3V3 ETH", "+3V3": "3V3"}
    for r in FPS:
        if r.startswith("TP"):
            net = pad(r, 1).GetNetname()
            if not near(uv(pad(r, 1).GetPosition()), volts.get(net, net), 3.0):
                missing.append(f"{r} {net}")
    missing += [f"JP301 {w}" for n, w in ((1, "3V3"), (3, "5V")) if not near(uv(pad("JP301", n).GetPosition()), w, 3.0)]
    missing += [f"A101 {w}" for w in ("USB", "ANTENNA") if w not in words]
    check(not missing, "CBB-24 plugs, pins, keys, test points and the jumper are named" + (f"; missing {missing}" if missing else ""))


def cbb_25_supply():
    for net in sorted(SUPPLY):
        ts = [t for t in TRACKS if t.GetNetname() == net]
        thin = sum(t.GetLength() for t in ts if t.GetWidth() < 499000) / 1e6
        check(bool(ts) and thin <= 5.0, f"CBB-25 {net}: {sum(t.GetLength() for t in ts) / 1e6:.0f} mm of track, {thin:.1f} of it under 0.5 mm wide")
    size = (g.U1 - g.U0) * (g.V1 - g.V0)
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        area = sum(z.GetFilledPolysList(layer).Area() for z in board.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND" and z.IsOnLayer(layer)) / 1e12
        check(area > 0.4 * size, f"CBB-25 ground on {board.GetLayerName(layer)}: {area / size:.0%} of the board")
    caps = [("C301", "U301", 9, 5.0), ("C101", "U101", 3, 12.0), ("C102", "U102", 3, 12.0)]
    caps += [(f"C{103 + i}", "U101" if i < 3 else "U102", 2, 12.0) for i in range(6)]
    for c, ref, num, far in caps:
        d = min(math.dist(uv(pad(c, 1).GetPosition()), uv(p.GetPosition())) for p in FPS[ref].Pads() if p.GetNumber() == str(num))
        check(d <= far, f"CBB-25 {c} is {d:.1f} mm from {ref} pad {num}, at most {far:.0f}")
    for ref, net in (("U101", "+3V3"), ("U102", "+3V3_ETH")):
        area = sum(z.GetFilledPolysList(pcbnew.F_Cu).Area() for z in board.Zones() if not z.GetIsRuleArea() and z.GetNetname() == net and z.IsOnLayer(pcbnew.F_Cu)) / 1e12
        check(area >= 100, f"CBB-25 {ref}'s tab lies on {area:.0f} mm2 of {net}, at least 100")


def cbb_26_drc(path=PCB):
    out = os.path.join(tempfile.mkdtemp(), "drc.json")
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity", "-o", out, path], check=True, capture_output=True)
    d = json.load(open(out))
    for part in ("violations", "unconnected_items", "schematic_parity"):
        kinds = {}
        for v in d[part]:
            kinds[v["type"]] = kinds.get(v["type"], 0) + 1
        check(not d[part], f"CBB-26 DRC: {len(d[part])} {part.replace('_', ' ')} {kinds or ''}")


def cbx_75_supports():
    """The key supports push from below: no lead, via or hole may lie over one."""
    near = [f"{r}.{p.GetNumber()}" for r, fp in FPS.items() for p in fp.Pads() if p.HasHole() for at in housing.REST
            if math.dist(at, uv(p.GetPosition())) - max(p.GetSize(pcbnew.B_Cu).x, p.GetSize(pcbnew.B_Cu).y) / 2e6 < housing.REST_D / 2 + 0.5]
    check(not near, f"CBX-75 no solder joint within 0.5 mm of the {len(housing.REST)} supports under the board" + (f": {near}" if near else ""))


def cbb_15_price():
    size = (math.ceil(g.U1 - g.U0), math.ceil(g.V1 - g.V0))
    check(size == calc.PCB_SIZE, f"CBB-15 the price in calc/controller.py is for {calc.PCB_SIZE[0]} x {calc.PCB_SIZE[1]} mm")
    size = (math.ceil(g.R_U1 - g.R_U0), math.ceil(g.R_V1 - g.R_V0))
    check(size == calc.REAR_SIZE, f"CBB-15 and for a rear board of {calc.REAR_SIZE[0]} x {calc.REAR_SIZE[1]} mm")


def rear_board():
    outline_and_holes("CBB-20 rear board:", g.R_U0, g.R_V0, g.R_U1, g.R_V1, g.R_HOLES)
    for ref, u, w in (("A501", g.ETH_U, g.ETH_W), ("A502", g.USBC_U, g.USBC_W)):
        b = body(ref)
        off = max(abs(b[0] - u + w / 2), abs(b[2] - u - w / 2), abs(b[3] - g.FACE_V))
        check(off <= 0.05 and FPS[ref].GetOrientationDegrees() == 0, f"CBB-20 {ref} is {off:.2f} mm from its place, its face at Y {b[3]:.1f}")
    check(not hit(MODULES["A501"], MODULES["A502"]), "CBB-20 the two modules lie beside each other")
    cbb_23_sides_and_holes()
    missing = title_and_plugs("PTZ CONTROLLER REAR", REAR_PINS, REAR_NAMES)
    check(not missing, "CBB-24 the leads and their wires are named" + (f"; missing {missing}" if missing else ""))
    for net, least in (("VBUS", 0.99), ("+3V3_ETH", 0.49)):
        ts = [t.GetWidth() / 1e6 for t in TRACKS if t.GetNetname() == net]
        check(bool(ts) and min(ts) >= least, f"CBB-25 {net} in tracks of at least {min(ts or [0]):.1f} mm")
    cbb_26_drc(REAR)


if __name__ == "__main__":
    for path in (PCB, REAR):
        if not os.path.exists(path):
            sys.exit(f"controller layout RED: there is no {os.path.basename(path)}")
    load()
    for n, f in sorted((n, f) for n, f in list(globals().items()) if n.startswith(("cbb_", "cbx_"))):
        f()
    print("\nrear board")
    load(REAR)
    rear_board()
    print(f"\ncontroller layout {'RED: ' + str(len(fails)) + ' failures' if fails else 'ok'}")
    sys.exit(1 if fails else 0)
