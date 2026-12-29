#!/usr/bin/env python3
"""The controller's carrier board, written as data. Run it to (re)write the schematic:  python3 hardware/controller/circuit.py

Everything here follows specs/modules/controller-board.md; the GPIO of each net comes from PINS in hardware/calc/controller.py.
It writes ptz-controller.kicad_sch with its four sheets, controller.kicad_sym and bom.csv. LCSC number, value and footprint
are fields on each symbol; a part without an LCSC number is a module or plug the owner fits, or bare copper.
After a change here, rerun this script, then hardware/controller/check_controller.py.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(HW, "tools"), os.path.join(HW, "calc")]
from controller import PINS  # noqa: E402
import schgen  # noqa: E402
from schgen import G, Circuit, Part, kicad_symbol, make_symbol, write, write_symbol_lib  # noqa: E402
from sexp import find, find_all  # noqa: E402

c = Circuit("ptz-controller")
c.title, c.rev, c.date = "PTZ controller board", "A", "2026-12-29"

# ------------------------------------------------------------------ parts catalogue

# value -> LCSC, all 0603 unless named: JLC's Basic library, spec table "Parts"
RES = {"560R": "C23204", "1M": "C22935", "10k": "C25804", "4.7k": "C23162", "330R": "C23138", "1k": "C21190"}
CAP = {"10 nF": ("C57112", "0603_1608"), "100 nF 50 V": ("C14663", "0603_1608"), "22 µF 25 V": ("C45783", "0805_2012"),
       "10 µF 25 V": ("C15850", "0805_2012")}

S = {k: kicad_symbol(v) for k, v in dict(
    R="Device:R", C="Device:C", DS="Device:D_Schottky", JP3="Jumper:SolderJumper_3_Bridged12", TP="Connector:TestPoint",
    FLG="power:PWR_FLAG", MCP="Interface_Expansion:MCP23017x-x-SO").items()}
OWN = []  # the board's own symbols, written to controller.kicad_sym
P = "passive"


def own(name, left, right, ref):
    s = make_symbol(f"controller:{name}", left, right, ref)
    OWN.append(s)
    return s


def plug(name, names):
    s = own(name, [(i + 1, n, P) for i, n in enumerate(names)], [], "J")
    if len(names) == 2:   # schgen writes a two-pin part's reference and value over its origin: move the drawing below them
        for sub in find_all(s.node, "symbol"):
            for at in [find(x, k) for x in sub[2:] for k in ("at", "start", "end") if find(x, k)]:
                at[2] -= 3 * G
        s.__init__(s.lib_id, s.node)
    return s


def add(ref, value, sym, fp, sheet, lcsc="", mpn="", nets=(), what=""):
    p = c.add(Part(ref, value, sym, fp, sheet, lcsc, mpn, bom=not ref.startswith(("TP", "JP", "#")), fields={"Description": what}))
    for i, n in enumerate(nets):
        p.net(i + 1, n)
    return p


def res(ref, value, a, b, sheet):
    return add(ref, value, S["R"], "Resistor_SMD:R_0603_1608Metric", sheet, RES[value], nets=(a, b))


def cap(ref, value, a, b, sheet):
    lcsc, pkg = CAP[value]
    return add(ref, value, S["C"], f"Capacitor_SMD:C_{pkg}Metric", sheet, lcsc, nets=(a, b))


def xh(ref, sym, sheet, nets, what):
    n = len(nets)
    return add(ref, f"B{n}B-XH-A", sym, f"Connector_JST:JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical", sheet, nets=nets, what=what)


# ------------------------------------------------------------------ symbols, from the spec's pin tables

# Waveshare ESP32-S3-ETH, pads 1 to 20 and 40 down to 21, both from the USB end
LEFT = "GPIO20 GPIO19 GND GPIO48 GPIO47 GPIO46 GPIO45 GND GPIO42 GPIO41 GPIO40 GPIO39 GND GPIO38 GPIO37 GPIO36 GPIO35 GND GPIO34 GPIO33".split()
RIGHT = "VBUS VSYS GND 3V3_EN 3V3 GPIO21 GPIO17 GND GPIO16 GPIO18 RUN GPIO15 GND GPIO3 GPIO2 GPIO1 GPIO0 GND GPIO44 GPIO43".split()
ESP = own("Waveshare_ESP32-S3-ETH", [(i + 1, n, P) for i, n in enumerate(LEFT)], [(40 - i, n, P) for i, n in enumerate(RIGHT)], "A")
ADS = own("ADS1115_Module", [(i + 1, n, P) for i, n in enumerate("VDD GND SCL SDA ADDR ALRT A0 A1 A2 A3".split())], [], "A")
KEY_PADS = ["VDD", "GND", "DIN", "SW", "K"]
NEOKEY = own("NeoKey_4978", [(i + 1, n, P) for i, n in enumerate(KEY_PADS)],
             [(i + 6, "DOUT" if n == "DIN" else n, P) for i, n in enumerate(KEY_PADS)], "A")
J_POT = plug("XH_3_POT", ["H", "W", "L"])
J_SW = plug("XH_2_SWITCH", ["SW", "GND"])
J_OLED = plug("XH_5_OLED", ["GND", "VCC", "SCL", "SDA", "RES"])
J_ENC = plug("XH_4_ENCODER", ["A", "GND", "B", "SW"])
J_STOP = plug("XH_6_STOP_KEY", KEY_PADS + ["DOUT"])      # wires 1 to 5 to pads 1 to 5 of the key module, wire 6 to its pad 8

# KiCad's MCP23017 against the spec's table (Microchip DS20001952D, table 2-1, SOIC)
MCP_PINS = {**{i + 1: f"GPB{i}" for i in range(8)}, **{i + 21: f"GPA{i}" for i in range(8)},
            9: "V_{DD}", 10: "V_{SS}", 11: "NC", 14: "NC", 12: "SCK", 13: "SDA", 15: "A0", 16: "A1", 17: "A2",
            18: "~{RESET}", 19: "INTB", 20: "INTA"}
assert {int(n): v[0] for n, v in S["MCP"].pins.items()} == MCP_PINS, "KiCad's MCP23017 symbol differs from the datasheet's pins"

# ------------------------------------------------------------------ ESP32 board, supply, reset, test points (CBB-01, 02, 11, 12)

sh = c.sheet("ctl_core", "ctl_core")
GPIO_NET = {f"GPIO{g}": net for net, g in PINS.items()}
assert len(GPIO_NET) == len(PINS) and set(GPIO_NET) <= set(LEFT + RIGHT), "PINS must give each net its own GPIO on the header"
FIXED = {"GND": "GND", "VBUS": "VBUS", "VSYS": "VSYS", "3V3": "+3V3"}       # 3V3_EN, RUN and unused GPIOs stay open
esp = add("A101", "ESP32-S3-ETH", ESP, "controller:Waveshare_ESP32-S3-ETH", sh, what="Waveshare ESP32-S3-ETH on two 1x20 sockets, USB-C up, Ethernet jack down behind the board's edge")
for num, (name, *_) in ESP.pins.items():
    esp.net(num, FIXED.get(name, GPIO_NET.get(name)))
add("D101", "SS34", S["DS"], "Diode_SMD:D_SMA", sh, "C8678", "SS34", nets=("VSYS", "VBUS"))     # pad 1 is the cathode
cap("C101", "22 µF 25 V", "+3V3", "GND", sh)
cap("C102", "100 nF 50 V", "+3V3", "GND", sh)
res("R101", "10k", "PERIPH_RST_N", "GND", sh)      # expander and screen stay in reset until the firmware lets go
res("R102", "4.7k", "SDA_IO", "+3V3", sh)
res("R103", "4.7k", "SCL_IO", "+3V3", sh)
TESTPOINTS = ["VBUS", "VSYS", "+3V3", "GND", "GND", "SDA_IO", "SCL_IO", "SDA_OLED", "SCL_OLED", "STOP_N", "LED_DATA", "PERIPH_RST_N"]
for i, net in enumerate(TESTPOINTS):
    add(f"TP{101 + i}", net, S["TP"], "TestPoint:TestPoint_Pad_D1.5mm", sh, nets=(net,))
c.note(sh, 20, 24, "ESP32 board on sockets, USB-C up and its jack down behind the board's edge. USB feeds VBUS; D101 lies beside the module's own diode to VSYS.\n"
                   "The module makes +3V3 from VSYS. R101 holds expander and screen in reset until the firmware lets go.")

# ------------------------------------------------------------------ stick, focus knob, ADC (CBB-03, 04)

sh = c.sheet("ctl_stick", "ctl_stick")
AXES = ["PAN", "TILT", "ZOOM", "FOCUS"]
add("A201", "ADS1115 module", ADS, "controller:ADS1115_Module", sh, what="ADS1115 module on a 1x10 socket, address 0x48",
    nets=("+3V3", "GND", "SCL_IO", "SDA_IO", "GND", None) + tuple(f"{ax}_W" for ax in AXES))
for n, ax in enumerate(AXES, 1):
    res(f"R2{n}1", "560R", "+3V3", f"{ax}_H", sh)      # 560 at both ends: a broken wire reads outside the stick's range
    res(f"R2{n}2", "560R", f"{ax}_L", "GND", sh)
    res(f"R2{n}3", "1M", f"{ax}_W", "GND", sh)         # an open wiper falls to ground
    cap(f"C2{n}1", "10 nF", f"{ax}_W", "GND", sh)
    xh(f"J20{n}", J_POT, sh, (f"{ax}_H", f"{ax}_W", f"{ax}_L"), "Focus knob" if ax == "FOCUS" else f"Joystick {ax.lower()}")
xh("J205", J_SW, sh, ("STICK_SW_N", "GND"), "Joystick button")
c.note(sh, 20, 24, "One row per channel: J201 pan, J202 tilt, J203 zoom (the joystick's three pots), J204 a focus knob. J205 is the joystick's button.\n"
                   "Each pot sits between two 560R, so a broken wire reads outside 5 to 95 %; 1M pulls an open wiper to ground.")

# ------------------------------------------------------------------ keys, expander, lights (CBB-05, 06, 07)

sh = c.sheet("ctl_keys", "ctl_keys")
KEYS = [("STOP", "STOP_N")] + [(f"head {x}", f"KEY_{x}") for x in "ABCD"] + [("head layer", "KEY_HEADS")] + \
       [(f"preset {i}", f"KEY_{i}") for i in range(1, 9)] + [("preset layer", "KEY_PRESETS")]
PORTS = "GPA4 GPA3 GPA2 GPA1 GPA0 GPA6 GPA5 GPB2 GPB5 GPB0 GPB1 GPB3 GPB4 GPB6".split()       # A302 to A315: the side of the chip where the key lies
u = add("U301", "MCP23017-E/SO", S["MCP"], "Package_SO:SOIC-28W_7.5x17.9mm_P1.27mm", sh, "C47023", "MCP23017-E/SO",
        what="Key expander, I2C address 0x20")
u.connect(**{"V_{DD}": "+3V3", "V_{SS}": "GND", "SCK": "SCL_IO", "SDA": "SDA_IO", "A0": "GND", "A1": "GND", "A2": "GND",
             "~{RESET}": "PERIPH_RST_N", "INTA": "KEY_INT_N"})
u.nc("NC", "INTB", "GPA7", "GPB7")                 # GPA7 and GPB7 are outputs only
for port, (_, net) in zip(PORTS, KEYS[1:]):
    u.net(port, net)
xh("J301", J_STOP, sh, ("LED_V", "GND", "LED_D1", "STOP_N", "GND", "LED_D2"), "STOP, a NeoKey module on a cable: it lies on the screen side, out of the board's plane")
for i, (name, net) in enumerate(KEYS[1:], 2):      # one chain of lights, STOP first
    add(f"A{300 + i}", "NeoKey 4978", NEOKEY, "controller:NeoKey_4978", sh, what=f"Key {name}, NeoKey socket breakout on two 1x5 sockets",
        nets=("LED_V", "GND", f"LED_D{i}", net, "GND", "LED_V", "GND", f"LED_D{i + 1}" if i < 15 else None, net, "GND"))
res("R301", "10k", "STOP_N", "+3V3", sh)           # STOP has its own GPIO and pull-up; the other keys use the expander's
res("R302", "330R", "LED_DATA", "LED_D1", sh)
cap("C301", "100 nF 50 V", "+3V3", "GND", sh)
cap("C302", "22 µF 25 V", "LED_V", "GND", sh)
add("JP301", "3V3 | VSYS", S["JP3"], "Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm", sh, nets=("+3V3", "LED_V", "VSYS"),
    what="Supply of the key lights: 3.3 V as delivered, cut and bridge to VSYS")
c.note(sh, 20, 24, "J301 is the cable to STOP: its own GPIO and pull-up R301, and first in the chain of lights. A302 to A315: heads A to D, head layer, presets 1 to 8,\n"
                   "preset layer, on the expander, which pulls them up itself. Each key pulls its net to ground through the diode on its module.\n"
                   "The lights run on 3.3 V as delivered (JP301 pads 1 and 2 closed); JP301 can move them to VSYS.")

# ------------------------------------------------------------------ screen, setup knob, speed knob (CBB-08, 09, 10)

sh = c.sheet("ctl_panel", "ctl_panel")
xh("J401", J_OLED, sh, ("GND", "+3V3", "SCL_OLED", "SDA_OLED", "PERIPH_RST_N"), "Screen, OLED 3.12 inch 256 x 64, I2C address 0x3C")
res("R401", "4.7k", "SDA_OLED", "+3V3", sh)
res("R402", "4.7k", "SCL_OLED", "+3V3", sh)
cap("C401", "10 µF 25 V", "+3V3", "GND", sh)
cap("C402", "100 nF 50 V", "+3V3", "GND", sh)
xh("J402", J_ENC, sh, ("ENC_A", "GND", "ENC_B", "ENC_SW_N"), "Setup knob, rotary encoder with switch")
res("R403", "10k", "ENC_A", "+3V3", sh)
res("R404", "10k", "ENC_B", "+3V3", sh)
res("R405", "10k", "ENC_SW_N", "+3V3", sh)
xh("J403", J_POT, sh, ("SPEED_H", "SPEED_ADC", "GND"), "Speed knob, potentiometer 10 k")
res("R406", "1k", "+3V3", "SPEED_H", sh)           # keeps the wiper at or under 3.05 V, which the ESP32 can still read
res("R407", "1M", "SPEED_ADC", "GND", sh)          # an open wiper reads as slowest
cap("C403", "100 nF 50 V", "SPEED_ADC", "GND", sh)
c.note(sh, 20, 24, "J401 the screen, in the order of its pins: GND VCC SCL SDA RES. J402 the setup knob: A, common, B, switch;\n"
                   "the second pin of its switch goes to the common pin at the knob. J403 the speed knob: R406 above it, wiper to the ESP32's ADC.")

# power flags: every net that has a supply pin gets one, so ERC knows it is driven on purpose
_supply = sorted({net for p in c.parts.values() for num, net in p.nets.items() if net and p.symbol.pins[num][4] == "power_in"})
for i, net in enumerate(_supply):
    add(f"#FLG{i + 1:02d}", "PWR_FLAG", S["FLG"], "", "ctl_core", nets=(net,))

_symbol_node = schgen._symbol_node


def _texts_clear(circ, part, path):
    """schgen, which is Rev B's and stays as it is, writes reference and value through a turned part and through the
    label of a pin at a part's underside. Move those texts clear of the drawing."""
    node = _symbol_node(circ, part, path)
    x, y, rot = part.at
    below = len(part.symbol.pins) > 2 and any(v[3] == 90.0 for v in part.symbol.pins.values())
    for prop in find_all(node, "property"):
        at = find(prop, "at")
        if rot and prop[1] in ("Reference", "Value"):
            at[1:] = [x, y - 3 if prop[1] == "Reference" else y + 3, rot]      # a text's angle counts from the part's
        elif below and prop[1] == "Value":
            at[1] = x + 2.5
    return node


schgen._symbol_node = _texts_clear


def layout():
    """Modules, chip and wide plugs in columns on the left, small parts in rows on the right, in the order they were added."""
    for name, _ in c.sheets:
        parts = [p for p in c.parts.values() if p.sheet == name]
        big = [p for p in parts if len(p.symbol.pins) > 4]
        mid = [p for p in parts if 2 < len(p.symbol.pins) <= 4]
        small = [p for p in parts if len(p.symbol.pins) <= 2]
        x, y = 30, 14
        for p in big:
            rows = int((p.symbol.box[3] - p.symbol.box[1]) / G) + 4
            if y + rows > 150:
                x, y = x + 44, 14
            p.at = (x * G, (y + int(p.symbol.box[3] / G)) * G, 0)
            y += rows + 2
        x0 = x + 40
        for i, p in enumerate(mid):
            p.at = (x0 * G, (16 + i * 9) * G, 0)
        x1 = x0 + (30 if mid else 0)
        for i, p in enumerate(small):
            upright = any(v[3] in (90.0, 270.0) for v in p.symbol.pins.values())    # turned, so its labels read left to right
            p.at = ((x1 + (i % 4) * 22) * G, (14 + (i // 4) * 4) * G, 90 if upright else 0)


if __name__ == "__main__":
    layout()
    for old in os.listdir(HERE):                   # sheets of an earlier run
        if old.endswith(".kicad_sch"):
            os.remove(os.path.join(HERE, old))
    root = write(c, HERE)
    write_symbol_lib(OWN, os.path.join(HERE, "controller.kicad_sym"))
    # read the netlist back through KiCad: what was drawn must be what was meant
    import netlist
    want = {k: [x for x in v if not x[0].startswith("#")] for k, v in c.netlist().items()}
    got = {}
    for (ref, pin), net in netlist.pin_nets(netlist.export(os.path.join(HERE, root))).items():
        if not net.startswith("unconnected-"):
            got.setdefault(net, []).append((ref, pin))
    got = {k: sorted(v) for k, v in got.items()}
    assert got == want, "KiCad reads a different netlist: " + ", ".join(sorted(k for k in set(want) | set(got) if want.get(k) != got.get(k))[:10])
    print(f"{root}: {len(c.parts)} parts, {len(want)} nets, read back identical")

    # the parts JLC fits, one line per LCSC number
    lines = {}
    for p in c.parts.values():
        if p.lcsc:
            lines.setdefault(p.lcsc, []).append(p)
    with open(os.path.join(HERE, "bom.csv"), "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["LCSC", "Qty", "Pads", "Refs", "What"])
        for lcsc, ps in lines.items():
            out.writerow([lcsc, len(ps), len(ps[0].symbol.pins), " ".join(p.ref for p in ps), f"{ps[0].value} {ps[0].footprint.split(':')[1]}"])
    print(f"bom.csv: {len(lines)} lines, {sum(len(ps) for ps in lines.values())} parts")
