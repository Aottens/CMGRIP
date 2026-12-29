#!/usr/bin/env python3
"""The controller's housing round its two boards: openings at the back, plugs, walls, posts and key supports, and checks.

Run: python3 mechanica/controller/housing_geom.py        Exit 0 only when every minimum of CBX-05 and CBX-70 to CBX-78 holds (CBX-77 is the 3D design's own).
Outer form and controls come from panel_geom.py, boards and modules from hardware/controller/board_geom.py; the minimums
stand in specs/modules/controller.md. World axes as in panel_geom.py. design_3d.py writes the 3D design from these numbers.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "hardware", "controller")]
import board_geom as b  # noqa: E402
import panel_geom as p  # noqa: E402

OUT_FRONT, OUT_REAR = p.FRONT_Y + p.FOOT_IN, p.REAR_Y - p.FOOT_IN_REAR     # outer faces of the foot
OUT_X = p.WIDTH / 2 - p.FOOT_IN

# --- the back: each connector in an opening of its own (owner, 2026-12-29: no shared recess)
GAP = 0.3                           # between a connector's face and the edge of its opening
SKIN = 0.8                          # two printed lines: the wall round the USB-C socket, whose board lies 1 mm behind its face
SKIN_U = b.USBC_W / 2 + 0.4         # the thin place, half its width
SKIN_LOW = 11.0                     # and where it starts above the table; it ends under a 45 degree roof
USB_PLUG = (12.35, 6.5)             # largest plug body of USB Type-C, width and height
ETH_PLUG = 16.0                     # width of a network plug's boot [ASSUMED]
DECK_EDGE = p.REAR_Z - (p.BAND + p.LINE) / math.cos(p.rad(p.SCREEN_DEG)) - p.FOOT_IN_REAR * math.tan(p.rad(p.SCREEN_DEG))   # top of the foot at the back

# --- the front: the wall is thinner beside the front key modules, from the inside
FRONT_WALL = 2.1
FRONT_THIN = (-97.0, -19.0)         # from and to, along X


def bevel_room(y, z):
    """Distance from a point inside to the outside of the bevel at the foot's front, square to it."""
    return (y - OUT_FRONT + z - p.FOOT_BEVEL) / math.sqrt(2)


# --- what carries the boards; everything screws in from below
POST_D, BORE, HEAD_D = 7.0, 2.8, 5.0        # M2.5 screws
POST_HOLES = b.HOLES                # main board: a post from the floor, a boss from the deck above it with an insert
REST = [(u, -48.0 / b.C) for u in p.KEY_X[:4]] + [(p.KEY_X[2], b.HOLES[3][1])]     # Ø6 supports 0.2 mm under the main board
REST_D, REST_GAP = 6.0, 0.2
REAR_REST = (39.5, 52.0)            # the rear board's fourth corner, clear of the network module's pins

MIN = dict(plugs=5.0, under=3.0, finger=14.0, beside=3.0, skin=0.8, between=3.0, wall=2.0, keys=0.5, front=5.0, key=20.0, bevel=1.0, lead=0.5, land=0.8)
MOST = dict(deep=0.3, gap=0.4, level=0.3)


def rest_room(name):
    """Distance from a key's middle to the middle of the nearest support or screw post under the main board."""
    u, v = b.key(name)
    return min(math.hypot(u - x, v - y) for x, y in REST + POST_HOLES)


def rooms():
    """{what: (value, least, most)}, None where there is no such side"""
    eth, usb = b.connector("ETH"), b.connector("USBC")      # (u, half width, lowest, highest) of each face
    out = {}
    for name, c in (("Ethernet", eth), ("USB-C", usb)):
        out[f"CBX-70 {name}: its face behind the wall's outside"] = (OUT_REAR - b.FACE_V, 0.0, MOST["deep"])
    out["CBX-70 gap round each connector"] = (GAP, 0.2, MOST["gap"])
    out["CBX-70 middles of the two connectors in height"] = (abs(sum(eth[2:]) - sum(usb[2:])) / 2, None, MOST["level"])
    out["CBX-70 the USB-C board behind the thin wall"] = (OUT_REAR - SKIN - (b.FACE_V - b.USBC_OVER), 0.2, None)
    out["CBX-70 the network module's board behind the wall's outside"] = (OUT_REAR - (b.FACE_V - b.ETH_OVER), 2.0, None)
    out["CBX-71 between the two plugs"] = (usb[0] - eth[0] - USB_PLUG[0] / 2 - ETH_PLUG / 2, MIN["plugs"], None)
    mid = sum(usb[2:]) / 2
    out["CBX-71 the table under the USB-C plug"] = (mid - USB_PLUG[1] / 2, MIN["under"], None)
    out["CBX-71 the deck's edge over the plugs"] = (DECK_EDGE - max(eth[3], mid + USB_PLUG[1] / 2), MIN["under"], None)
    out["CBX-72 a finger under the network plug's clip"] = (eth[2], MIN["finger"], None)
    out["CBX-73 the wall round USB-C, in thickness"] = (SKIN, MIN["skin"], None)
    out["CBX-73 the full wall between both openings"] = (usb[0] - SKIN_U - eth[0] - eth[1] - GAP, MIN["between"], None)
    front = min(b.key(n)[1] for n in b.KEYS.values()) - b.KEY_HALF[1]
    lowest = min(b.world(front, b.MODULE_TOP + t)[0] for t in (0, b.MODULE_T))
    out["CBX-74 front key modules to the wall"] = (lowest - OUT_FRONT - FRONT_WALL, MIN["keys"], None)
    out["CBX-74 the wall there"] = (FRONT_WALL, MIN["wall"], None)
    for row, least in (("5678", MIN["front"]), (b.KEYS.values(), MIN["key"])):
        out[f"CBX-75 {'front keys' if row == '5678' else 'every key'} to the nearest support"] = (max(rest_room(n) for n in row), None, least)
    leads = min(b.key(n)[1] for n in b.KEYS.values()) - 8.89
    out["CBX-78 the main board's lower edge to the inside of the bevel"] = (bevel_room(*b.world(b.V0, b.BOARD_TOP + b.BOARD_T)) - b.WALL, MIN["bevel"], None)
    out["CBX-78 the front keys' leads to the inside of the bevel"] = (bevel_room(*b.world(leads - 0.32, b.BOARD_TOP + b.BOARD_T + b.TAIL)) - b.WALL, MIN["lead"], None)
    v = min(v for _, v in b.HOLES)
    deep = (b.Z0 + v * b.S) / b.C                   # where that screw's axis reaches the table
    out["CBX-78 land between the bevel and the front screw's hole, underneath"] = (b.world(v, deep)[0] - HEAD_D / 2 / b.C - OUT_FRONT - p.FOOT_BEVEL, MIN["land"], None)
    pins = [(b.ETH_U - 10.16, b.FACE_V - b.ETH_OVER - 6.4 - i * 2.54) for i in range(6)]
    out["CBX-76 the rear board's fourth post to the nearest pin"] = (min(math.hypot(REAR_REST[0] - u, REAR_REST[1] - v) for u, v in pins) - REST_D / 2 - 0.9, 0.5, None)
    out["CBX-76 the saddle under USB-C to the third screw"] = (b.R_HOLES[2][0] - 2.9 - b.USBC_U - b.USBC_W / 2, 0.5, None)
    return out


def main():
    bad = 0
    print(f"foot outside {2 * OUT_X:.0f} x {OUT_REAR - OUT_FRONT:.1f}, its back at Y {OUT_REAR:.2f}")
    for name in ("ETH", "USBC"):
        u, w, z0, z1 = b.connector(name)
        print(f"opening {name}: X {u - w - GAP:.2f} to {u + w + GAP:.2f}, Z {z0 - GAP:.2f} to {z1 + GAP:.2f}")
    for what, (value, least, most) in rooms().items():
        ok = (least is None or value >= least - 1e-9) and (most is None or value <= most + 1e-9)
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {what}: {value:.2f} mm" + (f", at least {least:.1f}" if least is not None else "") + (f", at most {most:.1f}" if most is not None else ""))
    print("housing geometry", "RED" if bad else "ok")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
