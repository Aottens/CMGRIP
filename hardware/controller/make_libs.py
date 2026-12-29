#!/usr/bin/env python3
"""Write the controller board's own footprints (controller.pretty), the library tables and a minimal project file.

Run once, and again after a change here:  python3 hardware/controller/make_libs.py
The footprints are places for modules and wires: rows of 1.0 mm holes on a 2.54 mm grid with the module's outline.
Every dimension names its source; they are the ones in specs/modules/controller-board.md.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
from sexp import Q, dump  # noqa: E402
import project  # noqa: E402

PRETTY = os.path.join(HERE, "controller.pretty")
os.makedirs(PRETTY, exist_ok=True)
for old in os.listdir(PRETTY):
    os.remove(os.path.join(PRETTY, old))
P = 2.54


def line(x1, y1, x2, y2, layer, w):
    return ["fp_line", ["start", x1, y1], ["end", x2, y2], ["stroke", ["width", w], ["type", "solid"]], ["layer", Q(layer)]]


def rect(x1, y1, x2, y2, layer, w):
    return [line(x1, y1, x2, y1, layer, w), line(x2, y1, x2, y2, layer, w), line(x2, y2, x1, y2, layer, w), line(x1, y2, x1, y1, layer, w)]


def text(kind, value, x, y, layer, hide=False):
    p = ["property", Q(kind), Q(value), ["at", x, y, 0], ["layer", Q(layer)],
         ["effects", ["font", ["size", 0.8, 0.8], ["thickness", 0.12]]]]
    if hide:
        p.insert(5, ["hide", "yes"])
    return p


def fab_text(value, x, y):
    return ["fp_text", "user", Q(value), ["at", x, y, 0], ["layer", Q("F.Fab")], ["effects", ["font", ["size", 1.0, 1.0], ["thickness", 0.15]]]]


def tht(n, x, y):
    return ["pad", Q(str(n)), "thru_hole", "rect" if n == 1 else "circle", ["at", x, y], ["size", 1.7, 1.7], ["drill", 1.0],
            ["layers", Q("*.Cu"), Q("*.Mask")]]


def hole(x, y, d):
    return ["pad", Q(""), "np_thru_hole", "circle", ["at", x, y], ["size", d, d], ["drill", d], ["layers", Q("*.Cu"), Q("*.Mask")]]


def corners(x0, y0, x1, y1, n=1.5, w=0.15):
    """Silkscreen corner marks of the module's outline: the outline itself would run through its own pads."""
    out = []
    for cx, cy, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
        out += [line(cx, cy, cx + dx * n, cy, "F.SilkS", w), line(cx, cy, cx, cy + dy * n, "F.SilkS", w)]
    return out


def dot(x, y, r=0.3):
    return ["fp_circle", ["center", x, y], ["end", x + r, y], ["stroke", ["width", 0.15], ["type", "solid"]], ["fill", "yes"], ["layer", Q("F.SilkS")]]


def footprint(name, descr, body, pads, rows, pin1, ref_at, extra=(), marks=None):
    """body = (x0, y0, x1, y1), the module's outline on the fab layer. rows = [(x0, y0, x1, y1)], first and last pad of
    each pin row: only these get a courtyard (pads plus 0.25 mm), so low parts may stand under the module.
    marks: where the corner marks go, if not on the outline."""
    x0, y0, x1, y1 = body
    fp = ["footprint", Q(name), ["version", 20241229], ["generator", Q("make_libs")], ["layer", Q("F.Cu")], ["descr", Q(descr)],
          text("Reference", "REF**", *ref_at, "F.SilkS"), text("Value", name, (x0 + x1) / 2, y1 + 1.0, "F.Fab"),
          text("Datasheet", "", 0, 0, "F.Fab", True), text("Description", "", 0, 0, "F.Fab", True), ["attr", "through_hole"]]
    fp += rect(x0, y0, x1, y1, "F.Fab", 0.1) + corners(*(marks or body)) + [dot(*pin1)]
    for ax, ay, bx, by in rows:
        fp += rect(ax - 1.1, ay - 1.1, bx + 1.1, by + 1.1, "F.CrtYd", 0.05)
    fp += list(extra) + pads + [["embedded_fonts", "no"]]
    open(os.path.join(PRETTY, f"{name}.kicad_mod"), "w").write(dump(fp) + "\n")


# --- ESP32-WROOM-32 devkit with 30 pins, the DOIT layout: 51.45 x 28.33 mm, two rows of 15 at 2.54 mm, 25.4 mm apart [ASSUMED for the
# owner's own, S5-04], the first pads 9.87 mm from the micro-USB end. Seen from above with USB at -y: pad 1 (3V3) at the origin, pad 30 (VIN) opposite.
W, L, ROW, USB = 28.33, 51.45, 25.4, 9.87
pads = [tht(i + 1, 0, i * P) for i in range(15)] + [tht(30 - i, ROW, i * P) for i in range(15)]
body = (-(W - ROW) / 2, -USB, ROW + (W - ROW) / 2, L - USB)
footprint("ESP32_DevKit_30pin", "Socket for an ESP32-WROOM-32 devkit with 30 pins (DOIT layout), 2 x 15 pins, rows 25.4 mm apart. "
          "1 = 3V3 and 30 = VIN at the micro-USB end; the antenna is at the other end", body, pads,
          [(0, 0, 0, 14 * P), (ROW, 0, ROW, 14 * P)], (-1.9, -1.2), (ROW / 2, 14 * P / 2),
          [fab_text("USB", ROW / 2, body[1] + 2.0), fab_text("ANTENNA", ROW / 2, body[3] - 2.0)])

# --- ADS1115 module: BerryBase's product photo, about 28.3 x 18 mm, one row of 10 at 2.54 mm centred in the length,
# 1.6 mm from the long edge. Seen from above with the chip up and the row along the lower edge, pad 1 (VDD) is left.
L, D, EDGE = 28.3, 18.0, 1.6
body = (-(L - 9 * P) / 2, EDGE - D, 9 * P + (L - 9 * P) / 2, EDGE)
footprint("ADS1115_Module", "Socket for an ADS1115 module, 1 x 10 pins: VDD GND SCL SDA ADDR ALRT A0 A1 A2 A3 "
          "(BerryBase, Adafruit 1083)", body, [tht(i + 1, i * P, 0) for i in range(10)],
          [(0, 0, 9 * P, 0)], (-1.9, 0), (4.5 * P, -8.0))

# --- Adafruit NeoKey socket breakout 4978: Adafruit's board file. 19.05 x 21.59 mm, two rows of 5 at 2.54 mm,
# 17.78 mm apart, the switch in the middle. Origin in the switch's centre, seen from the key's side with the light
# below the switch (+y): pads 1 to 5 the lower row from right to left, 6 to 10 the upper row from right to left.
XS = [5.08, 2.54, 0, -2.54, -5.08]
pads = [tht(i + 1, x, 8.89) for i, x in enumerate(XS)] + [tht(i + 6, x, -8.89) for i, x in enumerate(XS)]
footprint("NeoKey_4978", "Socket for an Adafruit NeoKey socket breakout 4978, 2 x 5 pins, rows 17.78 mm apart. "
          "Lower row 1-5 and upper row 6-10: VDD GND data SW cathode; data in is 3, data out is 8", (-9.525, -10.795, 9.525, 10.795), pads,
          [(-5.08, 8.89, 5.08, 8.89), (-5.08, -8.89, 5.08, -8.89)], (7.0, 8.89), (0, 0),
          marks=(-8.0, -9.4, 8.0, 9.4))       # inside: neighbours touch, and the front row reaches over the board's edge

# --- Pololu 3411, USB-C breakout usb07b: Pololu's drawing of 2020-07-30. 20.32 x 12.7 mm, one row of 8 at 2.54 mm, 1.27 mm from the edge
# opposite the socket, which sticks out 0.99 mm. Seen from above with the socket up (-y), pad 1 is left. It lies on a printed saddle,
# held from below by two M2 screws through 2.6 mm holes, which leave 0.3 mm to line it up with the wall.
pads = [tht(i + 1, i * P, 0) for i in range(8)] + [hole(1.27, -4.6, 2.6), hole(16.51, -4.6, 2.6)]
body = (-1.27, -12.42, 19.05, 1.27)
footprint("USB_C_Pololu_3411", "Pololu 3411 USB-C breakout (usb07b) on a printed saddle, 1 x 8 pins: GND SBU2 SBU1 CC2 CC1 D+ D- VBUS; "
          "the socket opens away from the pins", body, pads, [(0, 0, 7 * P, 0)], (-1.9, 0), (8.89, -4.0),
          rect(4.42, -12.42, 13.36, -5.12, "F.Fab", 0.1), marks=(-1.27, -8.5, 19.05, 1.27))

# --- wires soldered to the board, each first through a hole beside its pad, so a pull does not reach the solder
for n in (2, 4, 8):
    footprint(f"Wires_{n}", f"{n} wires soldered in holes 2.54 mm apart, each led through a 1.7 mm hole first", (-1.0, -1.0, (n - 1) * P + 1.0, 4.4),
              [tht(i + 1, i * P, 0) for i in range(n)] + [hole(i * P, 3.2, 1.7) for i in range(n)], [(0, 0, (n - 1) * P, 3.2)], (-1.9, 0), (4.5, 6.0), marks=(-1.0, 1.4, (n - 1) * P + 1.0, 4.4))

os.makedirs(os.path.join(HERE, "rear"), exist_ok=True)
for folder, up, libs in ((HERE, "", ["controller"]), (os.path.join(HERE, "rear"), "/..", ["controller", "ptz"])):
    for name, kind, end in (("sym-lib-table", "sym_lib_table", "controller.kicad_sym"), ("fp-lib-table", "fp_lib_table", "")):
        uris = [end] if end else ["controller.pretty", "../ptz.pretty"][:len(libs)]       # ptz.pretty is Rev B's: the WIZ850io
        open(os.path.join(folder, name), "w").write(dump([kind, ["version", 7]] + [
            ["lib", ["name", Q(lib)], ["type", Q("KiCad")], ["uri", Q("${KIPRJMOD}" + up + "/" + uri)], ["options", Q("")], ["descr", Q("PTZ controller board")]]
            for lib, uri in zip(libs, uris)]) + "\n")

# ERC checks that KiCad leaves off by default and Rev B switches on: a symbol or footprint that is not in its library
# Design rules: Rev B's, inside JLC's limits (hardware/tools/project.py). The supplies get wide tracks (CBB-25).
# One heat spoke per layer is enough: a ground pin of a socket has both layers.
CLASS = dict(bus_width=12, wire_width=6, line_style=0, diff_pair_gap=0.2, diff_pair_via_gap=0.25, diff_pair_width=0.2, microvia_diameter=0.3,
             microvia_drill=0.1, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)", tuning_profile="", clearance=0.2)
PRO = dict(
           board=dict(design_settings=dict(rules=dict(project.RULES, min_resolved_spokes=1), rule_severities={})),
           net_settings=dict(meta=dict(version=5), net_colors=None, netclass_assignments=None,
                             classes=[dict(CLASS, name="Default", track_width=0.25, via_diameter=0.6, via_drill=0.3, priority=2147483647),
                                      dict(CLASS, name="Supply", track_width=0.6, via_diameter=0.8, via_drill=0.4, priority=0)],
                             netclass_patterns=[dict(netclass="Supply", pattern=n) for n in ("VBUS", "+3V3", "+3V3_ETH", "LED_V")]),
           erc=dict(rule_severities=dict(lib_symbol_issues="warning", lib_symbol_mismatch="warning", footprint_link_issues="warning")))
for path in ("ptz-controller.kicad_pro", "rear/ptz-controller-rear.kicad_pro"):
    pro = json.loads(json.dumps(dict(PRO, meta=dict(filename=os.path.basename(path), version=3))))
    if path.startswith("rear"):         # Rev B's WIZ850io draws its jack on the silkscreen, and here the jack reaches over the edge: the print stops there
        pro["board"]["design_settings"]["rule_severities"]["silk_edge_clearance"] = "ignore"
    open(os.path.join(HERE, path), "w").write(json.dumps(pro, indent=2) + "\n")
print("controller.pretty, and the library tables and project files of both boards written")
