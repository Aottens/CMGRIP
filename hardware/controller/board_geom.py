#!/usr/bin/env python3
"""Where the controller's two boards lie in the panel: plane, outline, the modules on them, and the room round them.

Run: python3 hardware/controller/board_geom.py        Exit 0 only when every minimum of CBB-17 to CBB-21 holds.
Places of the controls come from mechanica/controller/panel_geom.py, the minimums from specs/modules/controller-board.md.
check_layout.py reads this file for the boards themselves; the housing (S5-06) can read the height of the board here.

Board coordinates in mm: u to the right as the panel's X, v up the 6 degree slope away from the user, d the depth under the top
of the key field, square to it. u = v = d = 0 is the deck at X = Y = 0. On the KiCad sheet x = OX + u and y = OY - v.
The rear board lies level on the floor: its u and v are the panel's own X and Y.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mechanica", "controller"))
import panel_geom as panel  # noqa: E402

OX, OY = 150.0, 100.0
C, S = math.cos(math.radians(panel.FIELD_DEG)), math.sin(math.radians(panel.FIELD_DEG))
Z0 = panel.point("A")[0][2] - panel.FIELD["A"][1] * S / C      # height of the deck at Y = 0

# --- the stack under a key cap, top to bottom
STEM = 15.2         # Cherry MX1A drawing: 11.6 from the module's face to the top of the housing, and 3.6 of stem over it
CAP_ROOF = 1.5      # least roof of the printed cap over the stem; our choice, S5-06 may only make it thicker
MODULE_T = 1.6      # NeoKey, and the ESP32 board [ASSUMED, normal board]
SOCKET = 8.5 + 2.54  # female header and the plastic of the male one, ordinary 2.54 mm headers [ASSUMED until bought]
BOARD_T = 1.6
TAIL = 1.7          # leads of a 3.3 mm header under the board [ASSUMED]
MODULE_TOP = STEM + CAP_ROOF - panel.CAP_OUT
BOARD_TOP = MODULE_TOP + MODULE_T + SOCKET

# --- the board
U0, U1, V0, V1 = -96.5, 31.5, -58.6, 35.3
CORNER = 3.0
HOLES = [(-92.5, 31.3), (27.5, 31.3), (27.5, -55.4), (-77.0, -11.97), (-19.8, -11.97)]     # 3.2 mm, a 7 mm circle round each
KEY_HALF = (19.05 / 2, 21.59 / 2)

# --- the ESP32 board: a 30-pin WROOM devkit on sockets, its micro-USB towards the rear with an angled plug in it
ESP_U, ESP_USB_V = 13.66, 20.0      # its middle, and its USB end
ESP_W, ESP_L = 28.33, 51.45         # drawings of the DOIT board [ASSUMED for the owner's own, S5-04]
ESP_TALL = 4.0                      # the WROOM's shield, the highest part on it [ASSUMED]
PLUG_W, PLUG_L, PLUG_H = 12.0, 12.0, 8.0      # angled micro-USB plug behind the board, centred on the socket [ASSUMED]
USB_MID = 1.35                      # middle of a micro-USB socket over its board

# --- the housing, from the form; wall and floor are the least S5-06 may use
WALL, FLOOR = 2.4, panel.FLOOR_MIN
DECK_T = 2.5                        # [ASSUMED]
IN_X = panel.WIDTH / 2 - panel.FOOT_IN - WALL
IN_FRONT = panel.FRONT_Y + panel.FOOT_IN + WALL
OUT_REAR = panel.REAR_Y - panel.FOOT_IN_REAR
IN_REAR = OUT_REAR - WALL
STICK = (panel.FIELD["stick"][0], panel.FIELD["stick"][1] / C)      # middle of the stick's body on the board
# body under the deck: half its width, half its length along the slope, and its depth from the deck's top with solder lugs or
# wires; the largest candidate of each [ASSUMED]
BODIES = {"speed": (8.5, 8.5, DECK_T + 9.5), "MENU": (7.0, 7.0, DECK_T + 10.5), "screen": (50.0, 15.0, DECK_T + 8.0)}
BODIES["focus place"] = BODIES["speed"]
BODIES["STOP"] = (*KEY_HALF, MODULE_TOP + MODULE_T + SOCKET)      # its key module with a plug under it, the worst way to fit its cable
PLUG_UP = 15.0                      # JST-XH: 9.8 mm with its plug on (JST's sheet), and 5 mm to bend the wires

# --- the rear board: bare, soldered by hand, level on the floor behind the stick
R_U0, R_U1, R_V0, R_V1 = 33.0, 84.4, 21.0, 55.0
R_HOLES = [(36.2, 24.1), (81.2, 24.1), (81.2, 51.8)]              # 3.2 mm; the fourth corner lies under the Ethernet module and rests on a post
POST = 6.0                          # of the housing, under it: a finger fits under the network jack (CBX-72)
FACE_V = 58.3                       # both connectors end here, 0.1 mm behind the outside of the rear wall (CBX-70)
ETH_U, ETH_W, ETH_L, ETH_OVER = 45.2, 23.0, 25.0, 2.7             # WIZ850io, WIZnet's datasheet p10: the jack sticks out over its board
ETH_JACK, ETH_JACK_W = 13.5, 16.1    # height of the jack [ASSUMED], and its width, same page
HEADER = 2.54                       # plastic of the header the Ethernet module is soldered on
USBC_U, USBC_W, USBC_L, USBC_OVER = 67.4, 20.32, 12.7, 0.99       # Pololu 3411 (usb07b), its drawing: the socket sticks out over its board
USBC_T, USBC_H, USBC_WIDE = 1.02, 3.25, 8.94                      # its board, and height and width of its socket
USBC_HOLE = (7.62, 2.54)            # its two M2 holes: from the middle, and from its front edge
SADDLE_V = 50.48                    # two M2 screws from below through the rear board into the printed saddle that carries it
SCREW = 1.6                         # head of an M2 pan head screw, ISO 7045
USBC_POST = HEADER + MODULE_T + (ETH_JACK - USBC_H) / 2 - USBC_T    # height of that saddle: brings both middles level

MIN = dict(stick=5.0, edge=1.5, module=0.2, floor=1.0, body=1.0, boards=1.0, wires=15.0)     # CBB-18 to CBB-21
LEVEL = 0.3                         # CBB-20: most difference in height between the middles of the two connectors


def world(v, d):
    """(Y, Z) in the panel of a point on the board's v at depth d."""
    return v * C + d * S, Z0 + v * S - d * C


def under(y, z):
    """(v, d) of a point of the panel."""
    return y * C + (z - Z0) * S, y * S - (z - Z0) * C


def key(name):
    """(u, v) of a control of the key field, seen square to the slope."""
    x, y = panel.FIELD[name]
    return x, y / C


KEYS = {f"A{302 + i}": name for i, name in enumerate(["A", "B", "C", "D", "heads layer", "1", "2", "3", "4", "5", "6", "7", "8", "presets layer"])}


def body_low(name, u0, u1, v0, v1):
    """Depth of the lowest point of a knob's or the screen's body over a rectangle of the board, or None when it is not over it."""
    wide, half, deep = BODIES[name]
    (x, y, z), deg = panel.point(name)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    low = [under(y + t * c + deep * s, z + t * s - deep * c) for t in [half * (i / 20 - 1) for i in range(41)]]
    low = [d for v, d in low if v0 <= v <= v1]
    return max(low) if low and x - wide < u1 and x + wide > u0 else None


def rooms():
    """{what: (room, least room)}"""
    out = {"CBB-18 board to the stick's body": (STICK[0] - panel.STICK_BODY / 2 - U1, MIN["stick"])}
    out["CBB-19 board to the side wall"] = (IN_X + U0, MIN["edge"])
    out["CBB-19 board to the front wall"] = (world(V0, BOARD_TOP)[0] - IN_FRONT, MIN["edge"])
    front = min(key(n)[1] for n in KEYS.values()) - KEY_HALF[1]
    out["CBB-19 front key modules to the front wall"] = (world(front, MODULE_TOP)[0] - IN_FRONT, MIN["module"])
    pads = min(key(n)[1] for n in KEYS.values()) - 8.89
    out["CBB-19 leads of the front keys to the floor"] = (world(pads, BOARD_TOP + BOARD_T + TAIL)[1] - FLOOR, MIN["floor"])
    esp_top = BOARD_TOP - SOCKET - MODULE_T
    u0, u1 = ESP_U - ESP_W / 2, ESP_U + ESP_W / 2
    for name in BODIES:
        for what, tall, u0, u1, v0, v1 in (("ESP32 board", ESP_TALL, u0, u1, ESP_USB_V - ESP_L, ESP_USB_V),
                                           ("micro-USB plug", USB_MID + PLUG_H / 2, ESP_U - PLUG_W / 2, ESP_U + PLUG_W / 2, ESP_USB_V, ESP_USB_V + PLUG_L + MIN["body"])):
            low = body_low(name, u0, u1, v0, v1)
            if low is not None:
                out[f"CBB-21 {what} under {name}"] = (esp_top - tall - low, MIN["body"])
        low = body_low(name, U0, U1, V0, V1)
        if low is not None:
            out[f"CBB-21 plugs on the board under {name}"] = (BOARD_TOP - PLUG_UP - low, MIN["body"])
    out["CBB-21 plugs on the board under the deck"] = (BOARD_TOP - PLUG_UP - DECK_T, MIN["body"])
    out["CBB-21 ESP32 board and its plug under the deck"] = (esp_top - USB_MID - PLUG_H / 2 - DECK_T, MIN["body"])
    out.update(rear_rooms())
    return out


def body_z(name, u0, u1, v0, v1):
    """Height above the table of the lowest point of a body over a rectangle of the rear board, or None when it is not over it."""
    wide, half, deep = BODIES[name]
    (x, y, z), deg = panel.point(name)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    pts = [(y + t * c + d * s, z + t * s - d * c) for t in [half * (i / 20 - 1) for i in range(41)] for d in [deep * j / 20 for j in range(21)]]
    pts = [z for y, z in pts if v0 <= y <= v1]
    return min(pts) if pts and x - wide < u1 and x + wide > u0 else None


def connector(name):
    """(u, half its width, lowest, highest point above the table) of a connector's face at the back."""
    top = FLOOR + POST + BOARD_T
    if name == "ETH":
        return ETH_U, ETH_JACK_W / 2, top + HEADER + MODULE_T, top + HEADER + MODULE_T + ETH_JACK
    return USBC_U, USBC_WIDE / 2, top + USBC_POST + USBC_T, top + USBC_POST + USBC_T + USBC_H


def rear_rooms():
    eth, usb = connector("ETH")[2], connector("USBC")[2]                    # upper face of each module's board
    out = {"CBB-20 both faces inside the rear wall's outside": (OUT_REAR - FACE_V, 0.0),
           "CBB-20 rear board to the rear wall": (IN_REAR - R_V1, MIN["boards"]),
           "CBB-20 rear board to the main board": (R_U0 - U1, MIN["boards"]),
           "CBB-20 rear board to the stick's body, for the wires": (R_V0 - panel.FIELD["stick"][1] - panel.STICK_BODY / 2, MIN["wires"]),
           "CBB-20 leads of the rear board to the floor": (POST - TAIL, MIN["floor"]),
           f"CBB-20 left of the {LEVEL} mm between the two middles in height": (LEVEL - abs(eth + ETH_JACK / 2 - usb - USBC_H / 2), 0.0)}
    boxes = {"Ethernet jack": (ETH_U - ETH_W / 2, ETH_U + ETH_W / 2, FACE_V - ETH_L - ETH_OVER, FACE_V, eth + ETH_JACK),
             "USB-C socket": (USBC_U - 4.5, USBC_U + 4.5, FACE_V - 7.3, FACE_V, usb + USBC_H),
             "USB-C board": (USBC_U - USBC_W / 2, USBC_U + USBC_W / 2, FACE_V - USBC_OVER - USBC_L, FACE_V - USBC_OVER, usb + SCREW)}
    for what, (u0, u1, v0, v1, z) in boxes.items():
        for name in BODIES:
            low = body_z(name, u0, u1, v0, v1)
            if low is not None:
                out[f"CBB-20 {what} under {name}"] = (low - z, MIN["body"])
    return out


def main():
    print(f"board {U1 - U0:.1f} x {V1 - V0:.1f} mm, its top {BOARD_TOP:.2f} under the key field; key modules {MODULE_TOP:.2f} under it")
    print(f"rear board {R_U1 - R_U0:.1f} x {R_V1 - R_V0:.1f} mm, level, its top {FLOOR + POST + BOARD_T:.1f} above the table")
    bad = 0
    for what, (room, least) in rooms().items():
        ok = room >= least - 1e-9
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {what}: {room:.2f} mm, at least {least:.1f}")
    print("board geometry", "RED" if bad else "ok")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
