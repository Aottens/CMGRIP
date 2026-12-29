#!/usr/bin/env python3
"""Numbers behind specs/modules/controller.md (CBX) and head-link.md (LNK): speed steps, link timing, pins, power, cost.

Run: python3 hardware/calc/controller.py
A calculation, not a measurement. Tags as in cost.py: [page] read in a shop or datasheet on 2026-12-29,
[schatting] an estimate. Order fees, VAT and exchange rate come from cost.py.
"""
import csv
import math
import os

import cost

# --- Speed (CBX-20, CBX-21) -----------------------------------------------------------------------------------
V_SLOW, V_FAST = 0.08, 60.0        # deg/s, TGT-02 and TGT-03
KNOB_LOW = 1 / 120                 # knob at its lowest: full stick gives this share of the head's top speed
DEAD = 0.05                        # dead zone, share of the travel; the stick returns to within 1.5 % [page]
R_END, R_POT = 560.0, 10e3         # a resistor at both ends of each axis, so a broken wire reads outside the range (CBX-25)
MARGIN = R_END / (2 * R_END + R_POT)
ADC_SIDE = 3.3 / 4.096 * 32768 / 2 * (1 - 2 * MARGIN)  # ADS1115 at +-4.096 V: counts from centre to end


def speed(travel, knob):
    """Stick travel 0..1 to deg/s: nothing in the dead zone, then linear to the speed the knob allows (knob 0..1, log)."""
    x = max(0.0, (travel - DEAD) / (1 - DEAD))
    return x * V_FAST * KNOB_LOW ** (1 - knob)


def check_speed():
    linear = V_FAST / 2000
    print(f"range {V_FAST / V_SLOW:.0f}:1; without a knob one of 2000 steps is {linear:.3f} deg/s, "
          f"so {V_SLOW} deg/s is step {V_SLOW / linear:.1f}")
    travel = DEAD + (1 - DEAD) * V_SLOW / speed(1, 0)
    step = speed(1, 0) / (ADC_SIDE * (1 - DEAD))
    print(f"knob low: full stick {speed(1, 0):.2f} deg/s, {V_SLOW} deg/s at {travel:.0%} of the travel, one ADC count {step:.6f} deg/s")
    print(f"a healthy stick reads {MARGIN:.1%} to {1 - MARGIN:.1%} of the supply")
    assert MARGIN >= 0.05, "no room to tell a broken wire from a full stick (CBX-25)"
    assert speed(DEAD, 1) == 0 and math.isclose(speed(1, 1), V_FAST)
    assert travel >= DEAD + 0.10, "the slowest speed is too close to the dead zone (CBX-21)"
    assert step <= V_SLOW / 20, "the slowest speed has fewer than 20 steps (CBX-20)"


# --- Link timing (LNK-10, LNK-11, LNK-21, CBX-13) ---------------------------------------------------------------
MOVE_MS, TTL_MS = 40, 250          # repeat of a move command, and its lifetime
STATUS_REST_MS, LOST_MS, UI_MS = 500, 1500, 100


def check_timing():
    print(f"move every {MOVE_MS} ms, lifetime {TTL_MS} ms: {TTL_MS // MOVE_MS - 1} lost in a row do no harm; "
          f"at {V_FAST:.0f} deg/s the head runs on at most {V_FAST * TTL_MS / 1000:.0f} deg before it starts to brake")
    assert TTL_MS // MOVE_MS - 1 >= 4
    print(f"lost head: shown within {LOST_MS + UI_MS} ms, after {LOST_MS // STATUS_REST_MS} missed messages")
    assert LOST_MS + UI_MS <= 2000 and LOST_MS // STATUS_REST_MS >= 3


# --- Pins (CBX-40) ----------------------------------------------------------------------------------------------
# 30-pin ESP32-WROOM-32 devkit, DOIT order. On its header and free: not flash, serial or its own light; no strap but 5 (datasheet v5.3, 3-1)
FREE = {4, 5, 13, 14, 16, 17, 18, 19, 21, 22, 23, 25, 26, 27, 32, 33, 34, 35, 36, 39}
INPUT_ONLY = {34, 35, 36, 39}      # and without a pull-up of their own
PINS = {"SPEED_ADC": 35, "STOP_N": 32, "KEY_INT_N": 25, "SDA_IO": 21, "SCL_IO": 22, "ENC_A": 27, "ENC_B": 26,
        "ENC_SW_N": 39, "SDA_OLED": 16, "SCL_OLED": 17, "LED_DATA": 13, "STICK_SW_N": 14, "PERIPH_RST_N": 33,
        "ETH_SCK": 18, "ETH_MISO": 19, "ETH_MOSI": 23, "ETH_CS_N": 5, "ETH_INT_N": 34, "ETH_RST_N": 4}
PULLED_UP = {"ENC_SW_N", "ETH_INT_N"}      # inputs with a pull-up outside the ESP32: R405, and 4.7k on the network module
# PINS is the one place that assigns them: hardware/controller/circuit.py and check_controller.py read it.


def check_pins():
    used = set(PINS.values())
    print(f"pins: {len(used)} used of {len(FREE)} clean ones, spare {sorted(FREE - used)}")
    assert used <= FREE and len(used) == len(PINS)
    assert PINS["SPEED_ADC"] in range(32, 40), "ADC2 stops when WiFi runs"
    assert {n for n, g in PINS.items() if g in INPUT_ONLY} <= PULLED_UP | {"SPEED_ADC"}
    assert PINS["ETH_CS_N"] == 5, "GPIO5 must be high at the start: the network module pulls its chip select up"


# --- Power (CBX-43) ---------------------------------------------------------------------------------------------
# mA at 3.3 V. Every rail comes from a linear regulator, so this is the current from the 5 V as well.
LOAD_ESP = {"ESP32, WiFi sending [page] datasheet v5.3, 802.11b 1 Mbps": 240}                  # its own regulator, over its own USB socket
LOAD_3V3 = {"OLED, all pixels on [schatting]": 300, "15 key lights, capped in firmware": 130, "stick, ADC, expander [schatting]": 20}   # U101
LOAD_ETH = {"W5500 [page]": 132}                                                             # U102
VDROP, T_ROOM, T_MAX = 1.1, 40, 125        # V at 800 mA and deg C [page] AMS1117-3.3, JLC's listing C6186; inside of the panel [schatting]
THETA = 90                                 # K/W, SOT-223 with little copper [schatting]


def check_power():
    amps = {n: sum(x.values()) / 1000 for n, x in (("ESP32", LOAD_ESP), ("U101", LOAD_3V3), ("U102", LOAD_ETH))}
    print(f"power: {sum(amps.values()) * 1000:.0f} mA at 5 V, all linear: " + ", ".join(f"{n} {a * 1000:.0f}" for n, a in amps.items()))
    assert sum(amps.values()) <= 0.9, "over CBX-43"
    for n in ("U101", "U102"):
        hot = T_ROOM + (USB_HIGH - 3.3) * amps[n] * THETA
        print(f"{n}: {(USB_HIGH - 3.3) * amps[n]:.2f} W at most, {hot:.0f} deg C inside")
        assert hot <= T_MAX, "CBB-02"


# --- Circuit of the board (CBB-02, CBB-03, CBB-09) ---------------------------------------------------------------
USB_LOW, USB_HIGH, CABLE = 4.75, 5.25, 0.25     # V, the ends of a 5 V supply; ohm there and back [schatting]
LEAD = 0.0282 * 0.2 / 0.128 * 2    # ohm there and back of the lead between the boards: 20 cm of 0.128 mm2, aluminium [page] TinyTronics 004257
R_WIPER, C_WIPER = 1e6, 10e-9      # from each wiper to ground
R_SPEED, POT_TOL, ADC_TOP = 4.7e3, 0.20, 2.45   # ohm above the speed knob; V, top of the ESP32's range [page] ESP-IDF v4.4, ADC_ATTEN_DB_11


def check_circuit():
    board = (sum(LOAD_3V3.values()) + sum(LOAD_ETH.values())) / 1000
    left = USB_LOW - (board + sum(LOAD_ESP.values()) / 1000) * CABLE - board * LEAD
    print(f"supply: at {USB_LOW} V the two regulators get {left:.2f} V; they need {3.3 + VDROP:.2f}")
    assert left >= 3.3 + VDROP, "CBB-02"
    ms = R_WIPER * C_WIPER * math.log((1 - MARGIN) / 0.03) * 1000
    print(f"stick: an open wiper falls from full to under 3 % in {ms:.0f} ms")
    assert ms <= MOVE_MS, "CBB-03"
    top = 3.3 * R_POT * (1 + POT_TOL) / (R_POT * (1 + POT_TOL) + R_SPEED)
    print(f"speed knob: at most {top:.2f} V")
    assert top <= ADC_TOP, "CBB-09"


# --- Screen (CBX-41) --------------------------------------------------------------------------------------------
def check_screen():
    ms = 256 * 64 / 2 * 9 / 400e3 * 1000        # 4 bits a pixel, 9 clocks a byte
    print(f"screen: a full picture takes {ms:.0f} ms at 400 kHz, so it has a bus of its own")
    assert ms > MOVE_MS


# --- Cost (CBX-44, CBX-45) --------------------------------------------------------------------------------------
PARTS = [  # what, number, euro each including VAT, tag
    ("ESP32-WROOM-32 devkit, 30 pins", 1, 9.00, "[page]"), ("W5500 module, WIZ850io kind", 1, 9.00, "[page]"),
    ("USB-C breakout Pololu 3411", 1, 3.27, "[schatting]"), ("Micro-USB lead, angled, to cut", 1, 1.60, "[page]"), ("OLED 3.12 inch 256 x 64", 1, 16.50, "[page]"),
    ("Joystick JH-D400X-R4", 1, 29.30, "[page]"), ("NeoKey socket breakout", 15, 2.30, "[page]"),
    ("Silent switch", 15, 0.69, "[page]"), ("ADS1115 module", 1, 5.60, "[page]"),
    ("Rotary encoder", 1, 0.75, "[page]"),
    ("Potentiometer 10 k", 1, 0.80, "[page]"), ("Knob", 2, 0.75, "[page]"),
    ("USB-C supply 5 V 2 A", 1, 5.90, "[page]"), ("Female header 1 x 5, for the keys", 28, 0.16, "[page]"),
    ("Header 1 x 40, 2 female", 2, 0.46, "[page]"), ("Header 1 x 40, male", 5, 0.40, "[page]"),
    ("JST-XH sets with cable", 1, 5 * 0.60 + 0.80 + 0.90 + 0.40 + 1.00 + 1.20, "[page]"),
    ("JST-PH 2-pin with cable", 1, 0.60, "[schatting]"),
    ("Filament, inserts, screws, feet", 1, 9.00, "[schatting]")]
POSTAGE = (20.0, 35.0)             # [schatting] four shops
PCB_SIZE = (128, 94)               # mm, the outline of the trial layout (S5-09), rounded up; check_layout.py compares it with the board
PCB = (9.80, 11.20)                # [page] cart.jlcpcb.com/quote, 2026-12-29: five of PCB_SIZE, 2 layers, 1.6 mm, green; OSP and lead-free HASL
REAR_SIZE = (52, 34)               # mm, the rear board, rounded up; bare, in the same order. Its price is cost.PCB, [schatting] for up to 100 x 100 mm
BOARD = os.path.join(cost.HW, "controller")
cost.CACHE = os.path.join(BOARD, "jlc_parts.json")     # JLC's prices of 2026-12-29, apart from Rev B's


def order_eur(assembled, extra=()):
    """Low and high price of one JLC order of five boards, from the parts list the schematic wrote. extra: more rows of it."""
    rows = [(r["LCSC"], int(r["Qty"]), int(r["Pads"])) for r in csv.DictReader(open(os.path.join(BOARD, "bom.csv")))] + list(extra)
    info = cost.parts([c for c, _, _ in rows])
    extended = [c for c, _, _ in rows if info[c]["library"] == "Extended"]
    usd = (cost.SETUP + cost.STENCIL + len(extended) * cost.EXTENDED_FEE
           + assembled * sum(q * (info[c]["price"] + pads * cost.PER_JOINT) for c, q, pads in rows))
    return [(usd + PCB[i] + cost.PCB[i] + cost.SHIPPING[i]) * (1 + cost.VAT) * cost.USD_EUR + cost.IMPORT_EUR[i] for i in (0, 1)], extended


# Key sockets straight on our own board, the open point of S5-01: hot-swap socket, light and diode per key. Not chosen (DECISIONS.md).
OWN_SOCKETS = [("C49352235", 15, 2), ("C5149201", 15, 4), ("C81598", 15, 2)]


def check_cost():
    for what, n, price, tag in PARTS:
        print(f"  {n:2d} x {what:32s} {n * price:6.2f} {tag}")
    parts = sum(n * price for _, n, price, _ in PARTS)
    (two, extended), (five, _), (own_keys, _) = order_eur(2), order_eur(cost.BOARDS), order_eur(2, OWN_SOCKETS)
    print(f"board order, five boards of which two assembled as Rev B was: EUR {two[0]:.0f} to {two[1]:.0f}; "
          f"all five assembled: EUR {five[0]:.0f} to {five[1]:.0f}; limit {cost.LIMIT_EUR:.0f}")
    print(f"one controller: parts EUR {parts:.2f} and postage {POSTAGE[0]:.0f} to {POSTAGE[1]:.0f}: "
          f"EUR {parts + POSTAGE[0]:.0f} to {parts + POSTAGE[1]:.0f}; "
          f"with the whole board order EUR {parts + POSTAGE[0] + two[0]:.0f} to {parts + POSTAGE[1] + two[1]:.0f}")
    own = parts - sum(price for what, _, price, _ in PARTS if what.startswith(("Joystick", "ESP32")))
    print(f"the owner's, with the stick and the ESP32 board already in the house: parts EUR {own:.2f}: EUR {own + POSTAGE[0]:.0f} to {own + POSTAGE[1]:.0f}; "
          f"with the whole board order EUR {own + POSTAGE[0] + two[0]:.0f} to {own + POSTAGE[1] + two[1]:.0f}")
    modules = sum(n * price for what, n, price, _ in PARTS if what.startswith("NeoKey") or "1 x 5" in what)
    print(f"key sockets on our own board: the order EUR {own_keys[1] - two[1]:.0f} more, EUR {modules:.2f} less of modules and headers per panel")
    assert two[1] <= cost.LIMIT_EUR and len(extended) <= 1, "CBB-15"


if __name__ == "__main__":
    for check in (check_speed, check_timing, check_pins, check_power, check_circuit, check_screen, check_cost):
        check()
    print("controller calc ok")
