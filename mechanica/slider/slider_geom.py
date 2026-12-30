#!/usr/bin/env python3
"""CMGRIP Slider: sizes, loads and one check per numbered criterion of specs/modules/slider.md, for each form offered.

  python3 mechanica/slider/slider_geom.py          every check for the forms A, B and C; exits 1 on any red
  python3 mechanica/slider/slider_geom.py --red    proves that each check can fail (PF-45); exits 1 if one cannot

x runs along the travel with 0 in the middle, y across, z up from the plate the profile stands on. mm, N, kg, s, A, V.
Source of each input: [W] owner's wish, [M] measured or weighed in the head's 3D design, [C] catalogue or standard, read
2026-12-30, [K] chosen by Claude, a knob, [A] ASSUMED, to be replaced before S6-02 fixes a size on it.
"""
import math
import sys

G = 9.81
IN = dict(
    travel=1000.0, slope=30.0, camera=2.5,          # [W] and TGT-01
    head=3.74, head_cg=148.0, head_side=13.3,       # [M] kg without camera, height and offset of its centre of gravity
    axis=259.4, cam_side=79.3,                      # [M] tilt axis above the underside; example camera beside the pan axis
    head_r=93.0,                                    # [M]
    wires=0.15,                                     # [A]
    # rail and block: HIWIN MGN12H, the size every copy follows
    rail=1200.0, block_l=45.4, block_w=27.0, rail_h=13.0, block_c0=5880.0, block_m=36.0,   # [C]; block_m in N·m
    base=88.0,                                      # [K] between the middles of the two blocks on a rail
    over_soft=3.0, over_hard=8.0,                   # [K] switch and rubber stop past the last soft position
    # profile: item Profile 8 80x40 light; its two directions
    e=70e9, g=26e9, i_up=69.54e-8, i_flat=16.6e-8, it=9.94e-8, prof_kg=3.04,               # [C]
    rail_kg=0.65,                                   # [C] kg/m
    # drive: 23HS22-2804D with the SWB-03 brake, 20T HTD 3M-15
    torque=1.26, amp=2.8, ohm=0.9, henry=2.5e-3, amp_max=3.0,                              # [C] motor, TMC2240 sine peak
    pulley=20, pitch=3.0, idler=21,                 # [K] teeth, mm, teeth
    belt_w=15.0, belt_ea=78.8e3, belt_work=168.0,                # [C] N, Gates' table for HTD 3M at 15 mm
    brake=2.0, brake_t=0.05, brake_w=11.5, brake_share=0.25,   # [C] N·m; [A] s to close; [C] W at 24 V; [A] at half voltage
    volt=11.0, volt_lost=0.5,                       # [C] lowest supply of Rev B; [A]
    friction=5.0, chain_drag=2.0,                   # [A] N
    v_level=200.0, v_slope=120.0, v_slow=0.5, acc=400.0, acc_slope=200.0,                   # [K] mm/s, mm/s2
    micro=256, fullstep=200, encoder=4096, enc_err=1.5,        # [C]; enc_err [A] degrees per sensor
    # cables through the chain: igus E2.10.10.018.0
    chain_in=10.0, chain_r=18.0, chain_h=15.0, chain_w=17.0,   # [C] inside and radius; [A] outside height and width
    cable_net=3.6, cable_supply=5.4, supply_mm2=1.0, supply_a=3.0, supply_len=3.0,          # [A] slim patch lead; two wires
    finger=25.0,                                    # [C] ISO 13854, smallest gap that does not crush a finger
    motor_l=100.0, motor_w=57.0, board=(100.0, 80.0, 25.0),    # [A] with brake; [C]; [C] Rev B with its modules
    wall=3.0, tip=10.0,                             # [K] printed walls; [K] degrees of tipping it survives on the floor
    hot_h=10.0,                                     # [A] W/m2K, a closed box in still air
    price=1.0,                                      # factor on every price below
)
# Per form: n profiles, their direction, rails, length of the profiles, distance between the supports, end boxes, section
# (width, height), z of the block's top, head's underside above the plate, uphill offset, track of the feet, room beside a
# profile for belt or chain, end opening, moving plates, printed parts, radius of the sunk tray.
FORMS = {
    "A": dict(name="Balk", n=1, inertia="i_up", rails=1, prof=1200.0, span=1140.0, box=(75.0, 115.0), sec=(134.0, 80.0),
              top=93.0, under=111.0, shift=15.0, hinge=108.0, track=300.0, side=44.0, open_half=600.0, plate_kg=1.45, print_kg=0.9, tray_r=0.0),
    "B": dict(name="Spoor", n=2, inertia="i_up", rails=2, prof=1450.0, span=1350.0, box=(95.0, 95.0), sec=(350.0, 80.0),
              top=93.0, under=50.0, shift=0.0, hinge=0.0, track=320.0, side=26.0, open_half=630.0, plate_kg=2.1, print_kg=1.7, tray_r=96.0),
    "C": dict(name="Bar", n=1, inertia="i_flat", rails=2, prof=1200.0, span=1140.0, box=(75.0, 115.0), sec=(136.0, 70.0),
              top=74.0, under=92.0, shift=15.0, hinge=108.0, track=240.0, side=25.0, open_half=600.0, plate_kg=1.45, print_kg=2.6, tray_r=0.0),
}
TRUNNION = 110.0                                    # [K] form B: height of the axis the cradle turns on
# euro per form (A, B, C). read = seen in a shop on 2026-12-30, else an estimate
COST = [
    ("profile 80x40, at 32.63 per metre", True, (39, 95, 39)), ("rail MGN12 1200 with two blocks", False, (45, 90, 90)),
    ("motor NEMA 23, 1.26 N·m", False, (28, 28, 28)), ("brake 24 V, 2 N·m, at 32.67 dollar", True, (30, 30, 30)),
    ("belt HTD 3M-15, 3 m", False, (18, 20, 18)), ("pulley, idler bearings, tensioner", False, (15, 15, 15)),
    ("cable chain, 32 links at 0.70 dollar", True, (21, 21, 21)), ("aluminium plates and hinge", False, (30, 45, 30)),
    ("two AS5600, two switches", False, (12, 12, 12)), ("driver, 24 V booster, brake switch", False, (18, 18, 18)),
    ("network switch, cables, plugs", False, (30, 30, 30)), ("bolts, slot nuts, tripod plates, feet", False, (40, 50, 45)),
    ("filament at 20 per kg", False, (18, 34, 52)), ("postage", False, (30, 30, 30)),
]


def work(c, f):
    """Every figure the checks use, from the inputs c and the form f."""
    s, t = math.sin(math.radians(c["slope"])), math.tan(math.radians(c["slope"]))
    w = {}
    # masses
    load = c["head"] + c["camera"]
    move = load + c["wires"] + f["plate_kg"] + 0.05 * 2 * f["rails"]
    bar = (f["n"] * c["prof_kg"] * f["prof"] + f["rails"] * c["rail_kg"] * c["rail"]) / 1000 + f["print_kg"] + 0.12 + 1.1 + 2.2
    w["moving kg"], w["bare kg"] = move, bar + move - load - c["wires"]    # bar: + board, motor and brake, plates and bolts
    # elastic: a beam on two supports, the head rolling over it
    ei, span, p = c["e"] * c[f["inertia"]] * f["n"], f["span"] / 1000, move * G
    q = (bar - 1.1) * G / (f["prof"] / 1000)
    xs = [(0.5 + i / 200 * c["travel"] / 1000 / span) for i in range(-100, 101)]
    rolling = [p * span ** 2 * x * (1 - x) * (1 - 2 * x) / 3 / ei for x in xs]
    own = [q * span ** 3 / 24 / ei * (1 - 6 * x * x + 4 * x ** 3) for x in xs]
    w["lean by load"] = math.degrees(max(rolling) - min(rolling))
    both = [a + b for a, b in zip(rolling, own)]
    w["lean total"] = math.degrees(max(both) - min(both))
    w["sag"] = p * span ** 3 / 48 / ei * 1000
    w["sway Hz"] = math.sqrt(48 * ei / span ** 3 / move) / 2 / math.pi
    cg = (c["head"] * c["head_cg"] + c["camera"] * c["axis"]) / load                  # above the head's underside
    side = (c["camera"] * c["cam_side"] - c["head"] * c["head_side"]) / load          # off the pan axis, any direction
    if f["n"] == 1:
        w["roll Hz"] = math.sqrt(4 * c["g"] * c["it"] / span / (load * ((cg + f["under"] - f["sec"][1] / 2) / 1000) ** 2)) / 2 / math.pi
    else:                                           # two profiles bend one up, one down, 310 apart
        w["roll Hz"] = math.sqrt(2 * 48 * ei / 2 / span ** 3 * 0.155 ** 2 / (load * ((cg + f["under"] - 40) / 1000) ** 2)) / 2 / math.pi
    # drive
    r = c["pulley"] * c["pitch"] / 2 / math.pi / 1000
    kt = c["torque"] / math.sqrt(2) / c["amp"]
    hold = move * G * s
    up = hold + c["friction"] + c["chain_drag"] + move * c["acc_slope"] / 1000
    level = c["friction"] + c["chain_drag"] + move * c["acc"] / 1000
    peak = min(c["amp"], c["amp_max"])
    w["pull slope"], w["pull level"], w["drive factor"] = up, level, kt * peak / r / up
    w["belt factor"] = c["belt_work"] / up

    def volts(v, force):                            # sine drive: back-EMF and resistance in line, inductance across
        om, i = v / 1000 / r, 1.5 * force * r / kt
        return math.hypot(om * kt + i * c["ohm"], c["fullstep"] / 4 * om * c["henry"] * i)
    w["volts"] = max(volts(c["v_level"], level), volts(c["v_slope"], up))
    ihold = 1.5 * hold * r / kt                     # peak of the sine that holds the slope 1.5 times
    w["hold A"], heat = ihold, ihold ** 2 * c["ohm"] + c["brake_w"] * c["brake_share"]
    area = 2 * (f["box"][0] * 200 + (200 + f["box"][0]) * f["sec"][1]) / 1e6 if f["n"] == 2 else 2 * (f["box"][0] * f["sec"][0] + (f["sec"][0] + f["box"][0]) * f["sec"][1]) / 1e6
    w["heat W"], w["box K"] = heat, heat / c["hot_h"] / area
    # brake: free fall while it closes, then it stops
    w["brake factor"] = c["brake"] / r / hold
    v1 = c["v_slope"] / 1000 + G * s * c["brake_t"]
    slip = (c["v_slope"] / 1000 * c["brake_t"] + G * s * c["brake_t"] ** 2 / 2 + v1 ** 2 / 2 / ((c["brake"] / r - hold) / move)) * 1000
    w["brake slip"] = slip if w["brake factor"] > 1 else 1e9
    # belt as a spring, both ways round, carriage at the far end; the motor's own spring in line
    way = f["open_half"] * 2 / 1000 + 0.07
    near = way / 2 + c["travel"] / 2000
    kb = c["belt_ea"] * (1 / near + 1 / (2 * way - near))
    km = c["fullstep"] / 4 * kt * peak / r ** 2
    k = 1 / (1 / kb + 1 / km)
    w["belt Hz"] = math.sqrt(k / move) / 2 / math.pi
    w["landing"] = c["friction"] / k * 1000 + 2 * math.pi * r * 1000 / c["fullstep"] / c["micro"] + 2 * math.pi * r * 1000 / c["encoder"]
    w["slow rate"] = c["v_slow"] / (2 * math.pi * r * 1000) * c["fullstep"] * c["micro"]
    # two magnets, 20 and 21 teeth: their phase tells the turn
    w["unique"] = c["pulley"] * c["idler"] * c["pitch"]
    w["phase room"] = 360 / c["idler"] / 2 - 2 * c["enc_err"] - hold / k * 1000 / (c["pulley"] * c["pitch"]) * 360
    # along the rail
    half = c["base"] / 2 + c["block_l"] / 2
    far = c["travel"] / 2 + c["over_hard"]
    w["rail left"] = c["rail"] / 2 - far - half
    w["end gap"] = f["open_half"] - far - max(half, f["tray_r"])
    # where the weight falls between the two blocks, level and on the slope, with the camera swung out along the rail
    zc = f["top"] - c["rail_h"] / 2
    if f["tray_r"]:
        falls = [0.0, -(TRUNNION - zc) * t]
    else:
        lift = f["under"] - 8 - zc                  # hinge line above the middle of the blocks
        falls = [f["shift"], f["shift"] + f["hinge"] * (1 - 1 / math.cos(math.radians(c["slope"]))) - lift * t]
    w["weight in blocks"] = c["base"] / 2 - max(abs(x) for x in falls) - side
    w["block factor"] = min(c["block_c0"] / (p / 2 + load * G * side / c["base"]), 2 * c["block_m"] / (load * G * side / 1000)) if f["rails"] == 1 else c["block_c0"] / p
    # on two tripods: how far inside the low support all weight stays, and what one tripod carries at most
    down = zc * t                                   # the same plumb line, carried on from the blocks to the underside
    mid = (move * (-far - max(-min(falls), 0) - down - side) + bar * (-f["sec"][1] / 2 * t)) / (bar + move)
    w["inside"] = f["span"] / 2 + mid
    w["one tripod kg"] = bar / 2 + move * (f["span"] / 2 + far) / f["span"]
    # on the floor: height and offset of the whole machine's weight, feet 30 high
    allkg = bar + move
    high = (bar * f["sec"][1] / 2 + (move - load) * f["top"] + load * (f["under"] + cg)) / allkg + 30
    w["tip"] = math.degrees(math.atan((f["track"] / 2 - load * side / allkg) / high))
    w["push"] = (allkg * G * f["track"] / 2 - load * G * side) / (f["under"] + c["axis"] + 30)
    # fits
    w["chain loop"] = f["sec"][1] - 2 * c["wall"] - (2 * c["chain_r"] + c["chain_h"])
    w["beside"] = f["side"] - max(c["chain_w"], c["belt_w"] + 2)
    w["chain fill"] = c["chain_in"] - 1.1 * (c["cable_net"] + c["cable_supply"])
    w["motor box"] = min(f["sec"][1] - 2 * c["wall"] - c["motor_w"], f["box"][0] - 2 * c["wall"] - c["motor_w"],
                         f["sec"][0] - 2 * c["wall"] - c["motor_l"] - 13)
    ends = f["box"][1] - 2 * c["wall"], f["sec"][0] - 2 * c["wall"]
    w["board box"] = min(max(ends) - c["board"][0], min(ends) - c["board"][1], f["sec"][1] - 2 * c["wall"] - c["board"][2] - 20)
    w["under head"] = f["top"] - f["sec"][1] if not f["tray_r"] else \
        TRUNNION - (TRUNNION - f["under"] + 8) * math.cos(math.radians(c["slope"])) - f["tray_r"] * s
    w["volt drop"] = 2 * c["supply_len"] * 0.0175 * c["supply_a"] / c["supply_mm2"]
    w["long"] = max(f["prof"], f["prof"] if f["n"] == 2 else f["prof"] + sum(f["box"]))
    w["euro"] = c["price"] * sum(row[2]["ABC".index(next(k for k, v in FORMS.items() if v["name"] == f["name"]))] for row in COST)
    w["camera"] = f["under"] + c["axis"]
    return w


# id, what, figure, least, most, and an input that must turn it red
CHECKS = [
    ("SLD-01", "travel left on the rail past the rubber stop, mm", "rail left", 5, None, {"travel": 1060.0}),
    ("SLD-10", "camera leans over the travel by the load, degrees", "lean by load", None, 0.04, {"i_up": 5e-8, "i_flat": 5e-8}),
    ("SLD-11", "rocking of the head on the bar, Hz", "roll Hz", 8, None, {"it": 0.5e-8, "i_up": 0.7e-8}),
    ("SLD-11", "bouncing on the bar, Hz", "sway Hz", 8, None, {"i_up": 0.5e-8, "i_flat": 0.5e-8}),
    ("SLD-12", "block, times its load", "block factor", 3, None, {"block_c0": 150.0}),
    ("SLD-13", "weight falls between the blocks, mm to spare", "weight in blocks", 3, None, {"base": 60.0}),
    ("SLD-14", "tips over on its feet at, degrees", "tip", 10, None, {"head_cg": 6000.0}),
    ("SLD-14", "sideways push at the lens that tips it, N", "push", 50, None, {"track": 100.0}),
    ("SLD-15", "weight stays inside the low tripod on the slope, mm", "inside", 100, None, {"span": 640.0, "shift": -60.0}),
    ("SLD-16", "one tripod carries at most, kg", "one tripod kg", None, 20, {"head": 15.0}),
    ("SLD-20", "motor pull on the slope, times the load", "drive factor", 1.5, None, {"torque": 0.45}),
    ("SLD-20", "volts the motor needs at 1.5 times the load", "volts", None, IN["volt"] - IN["volt_lost"], {"v_level": 600.0}),
    ("SLD-21", "belt working pull, times the load", "belt factor", 2, None, {"belt_work": 26.0}),
    ("SLD-22", "carriage on the belt, Hz", "belt Hz", 8, None, {"belt_ea": 5e3}),
    ("SLD-23", "lands on a preset within, mm", "landing", None, 0.25, {"friction": 40.0}),
    ("SLD-24", "microsteps a second at the slowest speed", "slow rate", 200, None, {"micro": 16}),
    ("SLD-26", "end box above the room, K", "box K", None, 30, {"hot_h": 2.0}),
    ("SLD-30", "brake holds the slope without power, times", "brake factor", 1.5, None, {"brake": 0.4}),
    ("SLD-31", "slips while the brake closes, mm", "brake slip", None, 25, {"brake_t": 0.15}),
    ("SLD-32", "position known over, mm", "unique", IN["travel"] + 2 * IN["over_hard"], None, {"idler": 16}),
    ("SLD-32", "phase to spare between two turns, degrees", "phase room", 2, None, {"enc_err": 4.0}),
    ("SLD-40", "gap to the end box at the rubber stop, mm", "end gap", IN["finger"], None, {"over_hard": 12.0}),
    ("SLD-41", "moving parts stay above what lies under them, mm", "under head", 3, None, {"top": 60.0, "slope": 48.0}),
    ("SLD-50", "cable chain in its room, mm to spare", "chain loop", 5, None, {"chain_r": 32.0}),
    ("SLD-50", "belt and chain beside the profile, mm to spare", "beside", 3, None, {"side": 18.0}),
    ("SLD-51", "cables in the chain, mm to spare", "chain fill", 0, None, {"cable_net": 5.5}),
    ("SLD-52", "volts lost to the head", "volt drop", None, 0.5, {"supply_mm2": 0.5}),
    ("SLD-53", "motor with brake in its end box, mm to spare", "motor box", 5, None, {"motor_w": 70.0}),
    ("SLD-53", "Rev B with its plugs in its end box, mm to spare", "board box", 5, None, {"board": (100.0, 120.0, 45.0)}),
    ("SLD-60", "longest piece, mm", "long", None, 1500, {"prof": 1600.0}),
    ("SLD-61", "weight without the head, kg", "bare kg", None, 20, {"prof_kg": 12.0}),
    ("SLD-62", "parts to buy, euro", "euro", None, 550, {"price": 1.6}),
]


def verdict(value, least, most):
    return (least is None or value >= least - 1e-9) and (most is None or value <= most + 1e-9)


def main(red):
    bad = 0
    for key, f in FORMS.items():
        w = work(IN, f)
        print(f"\nForm {key}, {f['name']}: moves {w['moving kg']:.1f} kg, weighs {w['bare kg']:.1f} kg without the head, {w['long']:.0f} x {f['sec'][0]:.0f} x "
              f"{f['sec'][1]:.0f}, lens {w['camera']:.0f} above the plate, {w['euro']:.0f} euro;\n  pull {w['pull level']:.0f} N level and {w['pull slope']:.0f} N at the slope, "
              f"sag {w['sag']:.2f} mm, lean with the bar's own weight {w['lean total']:.3f} degrees, holds at {w['hold A']:.1f} A, {w['heat W']:.1f} W")
        for cid, what, figure, least, most, wrong in CHECKS:
            if red:
                value = work({**IN, **wrong}, {**f, **wrong})[figure]
                ok = not verdict(value, least, most)
            else:
                value = w[figure]
                ok = verdict(value, least, most)
            bad += not ok
            limit = f"at least {least:g}" if most is None else f"at most {most:g}"
            print(f"{('ok  ' if ok else 'FAIL') if not red else ('red ' if ok else 'BLIND')} {cid} {what}: {value:.3g}, {limit}")
    print("\nslider geometry", ("each check can fail" if not bad else "a check cannot fail") if red else ("RED" if bad else "ok"))
    return bad


if __name__ == "__main__":
    sys.exit(1 if main("--red" in sys.argv) else 0)
