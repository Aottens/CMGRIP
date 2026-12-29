#!/usr/bin/env python3
"""Independent netlist check and ERC for the controller's two boards, the main one and the rear one.

Expectations come from specs/modules/controller-board.md and the makers' pinouts named there, never from the schematic.
One function per criterion (cbb_01_... is CBB-01). The runner and its conventions are Rev B's, in hardware/check_netlist.py;
the GPIO of every net comes from PINS in hardware/calc/controller.py.

Run from the repo root:  python3 hardware/controller/check_controller.py [--list]     Exit 0 only when everything holds.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
sys.path[:0] = [HW, os.path.join(HW, "calc")]
import check_netlist as rb  # noqa: E402
from check_netlist import ordered, same, setp, two  # noqa: E402
from controller import FREE, PINS  # noqa: E402

rb.SCH = SCH = os.path.join(HERE, "ptz-controller.kicad_sch")
REAR = os.path.join(HERE, "rear", "ptz-controller-rear.kicad_sch")
rb.BRIDGE12 = {"JP301"}

# the DOIT board's pin chart: pad -> name, pads 1 to 15 and 30 down to 16, both from the USB end
LEFT = ["3V3", "GND", 15, 2, 4, 16, 17, 5, 18, 19, 21, 3, 1, 22, 23]
RIGHT = ["VIN", "GND", 13, 12, 14, 27, 26, 25, 33, 32, 35, 34, 39, 36, "EN"]
A101 = {i + 1: v for i, v in enumerate(LEFT)}
A101.update({30 - i: v for i, v in enumerate(RIGHT)})
LEAD = ["ETH_CS_N", "ETH_MOSI", "ETH_MISO", "GND", "ETH_SCK", "+3V3_ETH", "ETH_RST_N", "ETH_INT_N"]      # J102 to J501
AXES = ["PAN", "TILT", "ZOOM", "FOCUS"]
KEYS = ["STOP_N", "KEY_A", "KEY_B", "KEY_C", "KEY_D", "KEY_HEADS"] + [f"KEY_{i}" for i in range(1, 9)] + ["KEY_PRESETS"]


def cbb_01_pins():
    d = {}
    by_gpio = {g: n for n, g in PINS.items()}
    if len(by_gpio) != 19 or not set(by_gpio) <= FREE:
        d[("A101", "pins.h:PINS")] = "19 signals on 19 different clean GPIOs"
    for pad, name in A101.items():
        if isinstance(name, int):
            d[("A101", str(pad))] = by_gpio.get(name)
    same(d, "A101", [p for p, n in A101.items() if n == "GND"], "GND")
    same(d, "A101", [1, 30, 16], None)          # its own 3.3 V, VIN and EN: it is fed over its own USB socket
    return d


def cbb_02_supply():
    d = {}
    setp(d, "J101", {1: "VBUS", 2: "GND"})
    for reg, out, cin, tantalum in (("U101", "+3V3", "C101", ("C103", "C104", "C105")), ("U102", "+3V3_ETH", "C102", ("C106", "C107", "C108"))):
        setp(d, reg, {1: "GND", 2: out, 3: "VBUS"})         # AMS1117, SOT-223: 1 ground, 2 and tab out, 3 in
        two(d, cin, "VBUS", "GND", "10 µF")
        for ref in tantalum:                                # its sheet asks for 22 µF of tantalum or more; pad 1 is plus
            ordered(d, ref, out, "GND", "10 µF")
    rb.NET_ONLY["cbb_02_supply"] = [("VBUS", {"J101", "U101", "U102", "C101", "C102", "TP101", "JP301"}),
                                    ("+3V3_ETH", {"U102", "C106", "C107", "C108", "TP102", "J102"})]
    return d


def _channel(d, n):
    ax = AXES[n - 1]
    two(d, f"R2{n}1", "+3V3", f"{ax}_H", "560")
    two(d, f"R2{n}2", f"{ax}_L", "GND", "560")
    two(d, f"R2{n}3", f"{ax}_W", "GND", "1M")
    two(d, f"C2{n}1", f"{ax}_W", "GND", "10 nF")
    setp(d, f"J20{n}", {1: f"{ax}_H", 2: f"{ax}_W", 3: f"{ax}_L"})
    d[("A201", str(6 + n))] = f"{ax}_W"
    return [(f"{ax}_H", {f"R2{n}1", f"J20{n}"}), (f"{ax}_L", {f"R2{n}2", f"J20{n}"}),
            (f"{ax}_W", {f"R2{n}3", f"C2{n}1", f"J20{n}", "A201"})]


def cbb_03_stick():
    d = {}
    rb.NET_ONLY["cbb_03_stick"] = _channel(d, 1) + _channel(d, 2) + _channel(d, 3)
    setp(d, "A201", {1: "+3V3", 2: "GND", 3: "SCL_IO", 4: "SDA_IO", 5: "GND", 6: None})
    two(d, "R102", "SDA_IO", "+3V3", "4.7k")
    two(d, "R103", "SCL_IO", "+3V3", "4.7k")
    setp(d, "J205", {1: "STICK_SW_N", 2: "GND"})
    return d


def cbb_04_focus():
    d = {}
    rb.NET_ONLY["cbb_04_focus"] = _channel(d, 4)
    return d


def cbb_05_stop():
    d = {}
    setp(d, "J301", {1: "LED_V", 2: "GND", 3: "LED_D1", 4: "STOP_N", 5: "GND", 6: "LED_D2"})     # the cable to STOP's own module
    d[("A101", next(str(p) for p, n in A101.items() if n == PINS["STOP_N"]))] = "STOP_N"
    two(d, "R301", "STOP_N", "+3V3", "10k")
    rb.NET_ONLY["cbb_05_stop"] = [("STOP_N", {"A101", "J301", "R301", "TP110"})]
    return d


def cbb_06_keys():
    """MCP23017 DS20001952D table 2-1, SOIC: GPB0-7 = 1-8, GPA0-7 = 21-28; GPB7 and GPA7 are outputs only."""
    d = {}
    on = [25, 24, 23, 22, 21, 27, 26, 3, 6, 1, 2, 4, 5, 7]        # A to D, head layer, presets 1 to 8, preset layer: spec, "The chip"
    only = []
    for i, (pin, net) in enumerate(zip(on, KEYS[1:])):
        ref = f"A{302 + i}"
        d[("U301", str(pin))] = net
        same(d, ref, (4, 9), net)
        same(d, ref, (5, 10), "GND")
        only.append((net, {"U301", ref}))
    setp(d, "U301", {8: None, 28: None, 9: "+3V3", 10: "GND", 11: None, 14: None, 12: "SCL_IO", 13: "SDA_IO",
                     15: "GND", 16: "GND", 17: "GND", 19: None, 20: "KEY_INT_N"})
    two(d, "C301", "+3V3", "GND", "100 nF")
    rb.NET_ONLY["cbb_06_keys"] = only + [("KEY_INT_N", {"U301", "A101"})]
    return d


def cbb_07_lights():
    d = {}
    two(d, "R302", "LED_DATA", "LED_D1", "330")
    for i in range(2, 16):              # the first light, STOP's, is on J301 (CBB-05)
        ref = f"A{300 + i}"
        same(d, ref, (1, 6), "LED_V")
        same(d, ref, (2, 7), "GND")
        setp(d, ref, {3: f"LED_D{i}", 8: f"LED_D{i + 1}" if i < 15 else None})
    setp(d, "JP301", {1: "+3V3", 2: "LED_V", 3: "VBUS"})
    two(d, "C302", "LED_V", "GND", "22 µF")
    return d


def cbb_08_screen():
    d = {}
    setp(d, "J401", {1: "GND", 2: "+3V3", 3: "SCL_OLED", 4: "SDA_OLED", 5: "PERIPH_RST_N"})
    two(d, "R401", "SDA_OLED", "+3V3", "4.7k")
    two(d, "R402", "SCL_OLED", "+3V3", "4.7k")
    two(d, "C401", "+3V3", "GND", "10 µF")
    two(d, "C402", "+3V3", "GND", "100 nF")
    rb.NET_ONLY["cbb_08_screen"] = [("SDA_OLED", {"A101", "J401", "R401", "TP108"}), ("SCL_OLED", {"A101", "J401", "R402", "TP109"})]
    return d


def cbb_09_speed_knob():
    d = {}
    two(d, "R406", "+3V3", "SPEED_H", "4.7k")
    setp(d, "J403", {1: "SPEED_H", 2: "SPEED_ADC", 3: "GND"})
    two(d, "R407", "SPEED_ADC", "GND", "1M")
    two(d, "C403", "SPEED_ADC", "GND", "100 nF")
    return d


def cbb_10_setup_knob():
    d = {}
    setp(d, "J402", {1: "ENC_A", 2: "GND", 3: "ENC_B", 4: "ENC_SW_N"})
    for ref, net in (("R403", "ENC_A"), ("R404", "ENC_B"), ("R405", "ENC_SW_N")):
        two(d, ref, net, "+3V3", "10k")
    return d


def cbb_11_reset():
    d = {("U301", "18"): "PERIPH_RST_N", ("J401", "5"): "PERIPH_RST_N"}
    two(d, "R101", "PERIPH_RST_N", "GND", "10k")
    rb.NET_ONLY["cbb_11_reset"] = [("PERIPH_RST_N", {"A101", "U301", "J401", "R101", "TP112"})]
    return d


def cbb_12_test_points():
    nets = ["VBUS", "+3V3_ETH", "+3V3", "GND", "GND", "SDA_IO", "SCL_IO", "SDA_OLED", "SCL_OLED", "STOP_N", "LED_DATA", "PERIPH_RST_N"]
    return {(f"TP{101 + i}", "1"): net for i, net in enumerate(nets)}


def cbb_27_lead():
    d = {}
    setp(d, "J102", dict(enumerate(LEAD, 1)))
    rb.NET_ONLY["cbb_27_lead"] = [(n, {"A101", "J102"}) for n in LEAD if n.startswith("ETH")]
    return d


def cbb_28_rear():
    """WIZ850io datasheet V1.0 p5-6: GND GND MOSI SCLK SCNn INTn, GND 3.3V 3.3V NC RSTn MISO. Pololu 3411, its photo
    and drawing: GND SBU2 SBU1 CC2 CC1 D+ D- VBUS, seen from above with the socket up."""
    d = {}
    setp(d, "A501", {1: "GND", 2: "GND", 3: "ETH_MOSI", 4: "ETH_SCK", 5: "ETH_CS_N", 6: "ETH_INT_N",
                     7: "GND", 8: "+3V3_ETH", 9: "+3V3_ETH", 10: None, 11: "ETH_RST_N", 12: "ETH_MISO"})
    setp(d, "A502", {1: "GND", 2: None, 3: None, 4: None, 5: None, 6: "USB_DP", 7: "USB_DN", 8: "VBUS"})
    setp(d, "J501", dict(enumerate(LEAD, 1)))
    setp(d, "J502", {1: "VBUS", 2: "GND"})
    setp(d, "J503", {1: "VBUS", 2: "USB_DN", 3: "USB_DP", 4: "GND"})     # the order of the wires in a USB lead: red, white, green, black
    return d


rb.FUNCS = sorted((n, f) for n, f in list(globals().items()) if n.startswith("cbb_") and n != "cbb_28_rear")

# ---------------------------------------------------------------- CBB-13: what each part is, from the spec's parts table
MODULES = {"A101": "ESP32_DevKit_30pin", "A201": "ADS1115_Module", **{f"A{300 + i}": "NeoKey_4978" for i in range(2, 16)}}
PLUGS = {**{f"J20{n}": 3 for n in range(1, 5)}, "J205": 2, "J102": 8, "J301": 6, "J401": 5, "J402": 4, "J403": 3}
LCSC = {"C47023": "U301", "C6186": "U101 U102", "C7171": "C103 C104 C105 C106 C107 C108", "C23204": "R211 R212 R221 R222 R231 R232 R241 R242", "C22935": "R213 R223 R233 R243 R407",
        "C25804": "R101 R301 R403 R404 R405", "C23162": "R102 R103 R401 R402 R406", "C23138": "R302",
        "C57112": "C211 C221 C231 C241", "C14663": "C301 C402 C403", "C45783": "C302", "C15850": "C101 C102 C401"}
PACKAGE = {"U301": "SOIC-28W_7.5x17.9mm_P1.27mm", **dict.fromkeys(("U101", "U102"), "SOT-223-3_TabPin2"),
           **dict.fromkeys(LCSC["C7171"].split(), "CP_EIA-3216-18_Kemet-A"), "C101": "C_0805_2012Metric", "C102": "C_0805_2012Metric", "C302": "C_0805_2012Metric",
           "C401": "C_0805_2012Metric"}


def cbb_13_modules(comps):
    want = {r: (fp, "") for r, fp in MODULES.items()}
    want.update({r: (f"JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical", "") for r, n in PLUGS.items()})
    want["J101"] = ("JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical", "")      # another family than the button's J205, so 5 V never lands there
    for lcsc, refs in LCSC.items():
        want.update({r: (PACKAGE.get(r, f"{r[0]}_0603_1608Metric"), lcsc) for r in refs.split()})
    bad = []
    for r, (fp, lcsc) in want.items():
        got = (comps[r]["footprint"].split(":")[-1], comps[r]["fields"].get("LCSC", "")) if r in comps else None
        if got != (fp, lcsc):
            bad.append(f"CBB-13 {r}: expected {fp} {lcsc or 'without LCSC number'}, is {got}")
    bad += [f"CBB-13 {r}: not in the spec's parts table" for r in comps if r not in want and r[:2] not in ("TP", "JP")]
    return bad


def cbb_14_erc(sch):
    if not os.path.exists(sch):
        return ["CBB-14: no schematic"]
    from netlist import CLI
    out = os.path.join(tempfile.mkdtemp(), "erc.json")
    subprocess.run([CLI, "sch", "erc", "--severity-all", "--format", "json", "-o", out, sch], check=True, capture_output=True)
    return [f"CBB-14 {v['severity']} {v['type']}: " + "; ".join(i["description"] for i in v["items"])
            for s in json.load(open(out))["sheets"] for v in s["violations"]]


if __name__ == "__main__":
    status = rb.main()
    if "--list" not in sys.argv:
        parts = cbb_13_modules(rb.load_netlist()[1])
        rb.SCH, rb.FUNCS = REAR, [("cbb_28_rear", cbb_28_rear)]
        status = rb.main() or status
        for name, bad in (("cbb_13_modules", parts), ("cbb_14_erc", cbb_14_erc(SCH)), ("cbb_14_erc, rear board", cbb_14_erc(REAR))):
            print(f"{name}: {len(bad)} problems")
            print("\n".join(bad[:40]), end="\n" if bad else "")
            status = status or bool(bad)
        print("controller board check", "RED" if status else "ok")
    sys.exit(1 if status else 0)
