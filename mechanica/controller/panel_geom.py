#!/usr/bin/env python3
"""The controller's outer form as the owner picked it (S5-03, 2026-12-29): its sizes, where each control sits, and checks.

Run: python3 mechanica/controller/panel_geom.py
World axes in mm: X to the right from the middle, Y away from the user, Z up from the table. A control on the key
field or on the screen side is given by the point where its axis meets the deck. Housing (S5-06) and board (S5-09) read
their positions here. The 3D model with the same numbers: https://claude.ai/artifact/CqqEobKaxWPNZzfuh7VoRP
"""
import math

WIDTH = 218.0
FRONT_Y, FRONT_Z = -68.0, 31.5     # top of the front edge
FIELD_DEG, SCREEN_DEG = 6.0, 20.0  # slope of the key field and of the screen side
FOLD_Y, SCREEN_SIDE = 20.0, 43.0   # where the deck folds, and the length of the screen side along its slope
CORNER_R = 9.0
BAND, LINE = 11.0, 2.0             # visible black edge, and the white line under it
FOOT_IN = 8.0                      # the dark foot is set back this far at the front and the sides
FOOT_IN_REAR = 2.0
FOOT_BEVEL = 5.0                   # the foot's front stands straight; its lowest part leans in at 45 degrees, as large as fits (owner, 2026-12-29; CBX-78)

PITCH_X, PITCH_Y = 19.05, 21.6     # key module 19.05 x 21.59 (controller-board.md), so rows are 21.6 apart
CAP_X, CAP_Y, CAP_OUT = 17.0, 19.5, 3.5  # printed cap, and how far it stands out of the deck
GAP = 9.5                          # least gap between groups and round STOP, CBX-12
STOP_CAP = 22.0
KNOB_D = 15.0
STICK_D, STICK_UP = 35.0, 52.5     # ASSUMED from the JH-D400X-R4, until the owner's own is measured (S5-04)
STICK_DOWN, STICK_BODY = 33.5, 40.4
STICK_TILT = 25.0
STICK_ON = 2.0                     # its flange stands this far above the deck
FLOOR_MIN = 2.4                    # least floor under the stick
HAND = 20.0                        # least room between the tilted stick's knob and any other control
GLASS_X, GLASS_Y = 93.2, 27.0      # the glass, as wide as the row of five keys

KEY_X = [-86.5 + i * PITCH_X for i in range(5)]
ROW_5, ROW_1 = -48.0, -48.0 + PITCH_Y
ROW_A = ROW_1 + CAP_Y + GAP
MID = 19.0                         # screen, knobs and STOP: along the screen side from the fold

FIELD = {**{k: (KEY_X[i], ROW_A) for i, k in enumerate(["A", "B", "C", "D", "heads layer"])},
         **{k: (KEY_X[i], ROW_1) for i, k in enumerate(["1", "2", "3", "4", "presets layer"])},
         **{k: (KEY_X[i], ROW_5) for i, k in enumerate(["5", "6", "7", "8"])}, "stick": (58.0, -22.0)}
SCREEN = {"screen": (KEY_X[2], MID), "speed": (17.5, MID), "MENU": (36.0, MID), "focus place": (54.5, MID), "STOP": (84.0, MID)}

rad = math.radians
FOLD_Z = FRONT_Z + (FOLD_Y - FRONT_Y) * math.tan(rad(FIELD_DEG))
REAR_Y = FOLD_Y + SCREEN_SIDE * math.cos(rad(SCREEN_DEG))
REAR_Z = FOLD_Z + SCREEN_SIDE * math.sin(rad(SCREEN_DEG))


def point(name):
    """(x, y, z) on the deck and the slope there, in degrees."""
    if name in FIELD:
        x, y = FIELD[name]
        return (x, y, FRONT_Z + (y - FRONT_Y) * math.tan(rad(FIELD_DEG))), FIELD_DEG
    x, s = SCREEN[name]
    return (x, FOLD_Y + s * math.cos(rad(SCREEN_DEG)), FOLD_Z + s * math.sin(rad(SCREEN_DEG))), SCREEN_DEG


def up(deg):
    return (0.0, -math.sin(rad(deg)), math.cos(rad(deg)))


def stick_room(name, radius, height):
    """Least distance from the stick's knob, tilted fully in any direction, to a control taken as a cylinder."""
    (sx, sy, sz), deg = point("stick")
    n = up(deg)
    base = (sx, sy + n[1] * STICK_ON, sz + n[2] * STICK_ON)
    c, cdeg = point(name)
    m = up(cdeg)
    best = 1e9
    for d in range(0, 360, 10):
        a, b = math.sin(rad(STICK_TILT)) * math.cos(rad(d)), math.sin(rad(STICK_TILT)) * math.sin(rad(d))
        axis = (a, b * n[2] + math.cos(rad(STICK_TILT)) * n[1], -b * n[1] + math.cos(rad(STICK_TILT)) * n[2])
        for t in range(0, 360, 10):
            for h in (0, height):
                p = (c[0] + radius * math.cos(rad(t)), c[1] + m[1] * h + radius * math.sin(rad(t)) * m[2],
                     c[2] + m[2] * h - radius * math.sin(rad(t)) * m[1])
                w = [p[i] - base[i] for i in range(3)]
                along = sum(w[i] * axis[i] for i in range(3))
                off = math.sqrt(max(0.0, sum(v * v for v in w) - along ** 2))
                best = min(best, math.hypot(max(0.0, off - STICK_D / 2), max(0.0, 23.0 - along, along - STICK_UP)))
    return best


def main():
    print(f"size {WIDTH:.0f} x {REAR_Y - FRONT_Y:.1f}, front {FRONT_Z:.1f} high, fold {FOLD_Z:.1f}, rear {REAR_Z:.1f}")
    for name in (*FIELD, *SCREEN):
        (x, y, z), deg = point(name)
        print(f"  {name:14s} x {x:7.2f}  y {y:7.2f}  z {z:6.2f}  slope {deg:.0f}")
    (_, _, sz), deg = point("stick")
    floor = sz + STICK_ON * math.cos(rad(deg)) - STICK_DOWN * math.cos(rad(deg)) - STICK_BODY / 2 * math.sin(rad(deg))
    room = {"speed": stick_room("speed", KNOB_D / 2, 14.6), "MENU": stick_room("MENU", KNOB_D / 2, 10.6),
            "focus knob, if fitted": stick_room("focus place", KNOB_D / 2, 14.6),
            "STOP": stick_room("STOP", STOP_CAP / math.sqrt(2), 5), "presets layer": stick_room("presets layer", 13, 5)}
    gaps = {"head keys to presets": ROW_A - ROW_1 - CAP_Y, "focus place to STOP": 84 - STOP_CAP / 2 - 54.5 - KNOB_D / 2,
            "glass to speed": 17.5 - KNOB_D / 2 - (KEY_X[2] + GLASS_X / 2)}
    print(f"floor under the stick {floor:.1f}; room round it {({k: round(v, 1) for k, v in room.items()})}")
    print(f"gaps {({k: round(v, 1) for k, v in gaps.items()})}")
    assert floor >= FLOOR_MIN, "the stick is too deep: raise the deck"
    assert min(room.values()) >= HAND, "no room for a hand round the stick"
    assert min(gaps.values()) >= GAP - 1e-9, "groups are too close to tell by touch (CBX-12)"
    assert PITCH_Y >= 21.59 and PITCH_X >= 19.05, "the key modules do not fit side by side"
    assert ROW_5 - CAP_Y / 2 > FRONT_Y + 5 and ROW_A + CAP_Y / 2 < FOLD_Y - 5, "keys too close to an edge or the fold"
    print("panel geometry ok")


if __name__ == "__main__":
    main()
