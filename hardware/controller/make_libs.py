#!/usr/bin/env python3
"""Write the controller board's own footprints (controller.pretty), the library tables and a minimal project file.

Run once, and again after a change here:  python3 hardware/controller/make_libs.py
The three footprints are sockets for modules: rows of 1.0 mm holes on a 2.54 mm grid with the module's outline.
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


# --- Waveshare ESP32-S3-ETH: drawing on docs.waveshare.com/ESP32-S3-ETH. 21.00 x 72.80 mm, two rows of 20 at 2.54 mm,
# 17.78 mm apart and centred in the width; pads 1 and 40 lie 19.87 mm from the USB end.
# Seen from above with USB-C towards the viewer and the jack down: USB end at -y, pad 40 at the origin, pad 1 opposite it.
W, L, ROW, USB = 21.00, 72.80, 17.78, 19.87
pads = [tht(40 - i, 0, i * P) for i in range(20)] + [tht(i + 1, ROW, i * P) for i in range(20)]
body = (-(W - ROW) / 2, -USB, ROW + (W - ROW) / 2, L - USB)
footprint("Waveshare_ESP32-S3-ETH", "Socket for a Waveshare ESP32-S3-ETH, 2 x 20 pins, rows 17.78 mm apart, USB-C up and the jack down, "
          "behind the edge of the board. 1 = GPIO20 and 40 = VBUS at the USB end; the ceramic antenna is at the other end", body, pads,
          [(0, 0, 0, 19 * P), (ROW, 0, ROW, 19 * P)], (ROW + 1.35, -1.35), (ROW / 2, 19 * P / 2),
          [fab_text("USB", ROW / 2, body[1] + 2.0), fab_text("ANTENNA", ROW / 2, body[3] - 2.0)],
          marks=(body[0], -2.4, body[2], body[3]))    # the board ends 2.7 mm behind the first pads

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

for name, kind, uri in (("sym-lib-table", "sym_lib_table", "${KIPRJMOD}/controller.kicad_sym"),
                        ("fp-lib-table", "fp_lib_table", "${KIPRJMOD}/controller.pretty")):
    open(os.path.join(HERE, name), "w").write(dump([kind, ["version", 7], ["lib", ["name", Q("controller")], ["type", Q("KiCad")], ["uri", Q(uri)],
                                                                         ["options", Q("")], ["descr", Q("PTZ controller board")]]]) + "\n")

# ERC checks that KiCad leaves off by default and Rev B switches on: a symbol or footprint that is not in its library
# Design rules: Rev B's, inside JLC's limits (hardware/tools/project.py). The supplies get wide tracks (CBB-25).
# One heat spoke per layer is enough: a ground pin of a socket has both layers.
CLASS = dict(bus_width=12, wire_width=6, line_style=0, diff_pair_gap=0.2, diff_pair_via_gap=0.25, diff_pair_width=0.2, microvia_diameter=0.3,
             microvia_drill=0.1, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)", tuning_profile="", clearance=0.2)
PRO = dict(meta=dict(filename="ptz-controller.kicad_pro", version=3),
           board=dict(design_settings=dict(rules=dict(project.RULES, min_resolved_spokes=1), rule_severities={})),
           net_settings=dict(meta=dict(version=5), net_colors=None, netclass_assignments=None,
                             classes=[dict(CLASS, name="Default", track_width=0.25, via_diameter=0.6, via_drill=0.3, priority=2147483647),
                                      dict(CLASS, name="Supply", track_width=0.6, via_diameter=0.8, via_drill=0.4, priority=0)],
                             netclass_patterns=[dict(netclass="Supply", pattern=n) for n in ("VBUS", "VSYS", "+3V3", "LED_V")]),
           erc=dict(rule_severities=dict(lib_symbol_issues="warning", lib_symbol_mismatch="warning", footprint_link_issues="warning")))
open(os.path.join(HERE, "ptz-controller.kicad_pro"), "w").write(json.dumps(PRO, indent=2) + "\n")
print("controller.pretty, sym-lib-table, fp-lib-table and ptz-controller.kicad_pro written")
