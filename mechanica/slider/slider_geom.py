#!/usr/bin/env python3
"""CMGRIP Slider: sizes, loads and one check per numbered criterion of specs/modules/slider.md.

  python3 mechanica/slider/slider_geom.py          every check; exits 1 on any red
  python3 mechanica/slider/slider_geom.py --red    proves that each check can fail (PF-45); exits 1 if one cannot

The bar the owner picked (form C, 2026-12-30): one 40x80 profile lying flat inside printed covers, and a printed carriage
round it on twelve printer wheels: four on top, four under, two at each side. No linear rails.
x runs along the travel with 0 in the middle, y across, z up from the bar's underside. mm, N, kg, s, A, V.
Source of each input: [W] owner's wish, [M] measured or weighed in the head's 3D design, [C] catalogue or standard, read
2026-12-30, [K] chosen by Claude, a knob, [A] ASSUMED, to be replaced before S6-02 fixes a size on it.
"""
import math
import sys

G = 9.81
IN = dict(
    travel=1000.0, slope=30.0, camera=2.5,          # [W] and TGT-01
    head=3.74, head_cg=148.0, head_side=13.3,       # [M] kg without camera, height and offset of its centre of gravity
    axis=259.4, cam_side=79.3, head_r=93.0,         # [M] tilt axis above the underside; example camera beside the pan axis
    plug_z=35.4, plug_r=95.0, plug_out=45.0,        # [M] middle of the head's supply socket; [A] plug and bend beyond it
    wires=0.15,                                     # [A]
    # profile: aluxprofiel.nl 40x80 slot 8 black, lying flat
    prof=1200.0, prof_z=40.0, prof_h=40.0, prof_w=80.0, slot=8.0, prof_r=4.0,               # [K] length and height; [C]; [A] corner
    e=70e9, g=26e9, i_flat=14.83e-8, it=8.0e-8, prof_kg=2.342,                             # [C]; torsion [A]
    # wheels: solid V wheel, polycarbonate, two 625 bearings; they run on their flat tread
    wheel_d=24.4, wheel_w=10.2, tread=5.9, wheel_max=111.0,       # [C]; tread [A]; 25 lb, the lower of the two figures its maker is quoted with
    wheel_k=1200.0,                                 # [A] N/mm, wheel with its printed pocket
    preload=30.0, base=120.0, wheel_y=32.0, axle_nut=2.7, slot_bolt=6.0,         # [K] N per wheel; between the axles; off the middle; [C] thin M5 nut inside the wheel, M6 in the slots
    side_z=70.0,                                    # [K] height of the side wheels
    web=2.0, slit=4.0, web_half=67.0, pocket=79.5, deck=77.0,          # [K] steel web, the slit beside the profile it runs in; how far web, strike tabs and deck reach
    # section of the bar and its supports
    wide=148.0, high=80.0, wall=2.6, span=1140.0, box_motor=90.0, box_board=115.0, track=290.0,                       # [K]
    clear=3.0, under=115.0, hinge=98.0, hinge_z=89.0, stay=50.0,  # [K] over the covers; head's underside; hinge uphill; stay's top downhill
    over_soft=3.0, over_hard=8.0, stop_l=10.0,      # [K] switch and rubber stop past the last soft position; least room for the stop
    # printed parts, PETG
    petg=45.0, petg_e=1900.0,                       # [A] MPa, lying in the layers
    plate_t=9.0, arm_w=36.0, arm_t=20.0, joint_t=16.0, joint_l=60.0, push=50.0,                                       # [K]
    move_kg=1.55, fixed_kg=2.4,                     # [A] carriage with its wheels and bolts; covers, boxes and feet
    # drive: 23HS22-2804D with the SWB-03 brake, 20T HTD 3M-15
    torque=1.26, amp=2.8, ohm=0.9, henry=2.5e-3, amp_max=3.0,                              # [C] motor, TMC2240 sine peak
    pulley=20, pitch=3.0, idler=21, belt_z=33.5,    # [K] teeth, mm, teeth, height of the motor's shaft
    belts=2, belt_w=6.0, belt_gap=2.0, belt_ea=31.5e3, belt_work=60.0,   # [K] two belts on one pulley; [C] N each, from Gates' figure at 15 mm by width, less 10 %
    brake=2.0, brake_t=0.05, relay_t=0.01, brake_w=11.5, brake_share=0.25,   # [C] N·m; [A] s to close, and for the relay that cuts its wire; [C] W at 24 V; [A] at half voltage
    volt=11.0, volt_lost=0.9,                       # [C] lowest supply of Rev B; [A] driver, and the diode that keeps the board's capacitors off the relay
    friction=8.0, chain_drag=2.0,                   # [A] N, twelve wheels at their preload
    v_level=200.0, v_slope=120.0, v_slow=0.5, acc=400.0, acc_slope=200.0,                   # [K] mm/s, mm/s2
    micro=256, fullstep=200, encoder=4096, enc_err=1.5,        # [C]; enc_err [A] degrees per sensor
    # supply lead to the head, in an igus E2.10.10.018.0 chain
    chain_in=10.0, chain_r=18.0, chain_h=15.0, chain_w=17.0,   # [C] inside and radius; [A] outside height and width
    cable=7.4, wire=2.4, supply_mm2=1.5, supply_a=3.0, supply_len=3.0,   # [A] round lead; one of its two thin-wall wires; [K]; A of the head [A]; m
    head_w=33.0, board_w=5.0, supply_max=8.0,       # [A] W; [K] A, a 12 V supply of 10 A keeps 20 % spare
    motor_l=100.0, motor_w=57.0, board=(100.0, 80.0, 25.0),    # [A] with brake; [C]; [C] Rev B with its modules
    hot_h=10.0,                                     # [A] W/m2K, a closed box in still air
    # what holds when something fails
    bolt=15000.0,                                   # [A] N, one M8 of the steel end plate in the profile's core
    end_t=12.0, end_h=27.0, pad_y=50.0, bolt_y=20.0, crush=7.0,   # [K] end plate, its height less the hole, rubbers and bolts off the middle; [A] how far a rubber gives
    tab_t=6.0, tab_h=22.0, yields=355.0,            # [K] steel strike tab on each web; [C] MPa, S355
    prop_x=100.0, prop_z=8.0, tip_z=10.0, prop_l=89.0, hold=300.0,            # [K] the props' pivot on the deck and on the plate, from the hinge; their length; [A] N a latch or prop holds in PETG with an insert
    cord=7200.0, cord_give=0.10, cord_l=200.0, slack=110.0, loops=2,   # [C] N, 6 mm accessory cord, EN 564; [A] stretch at that load; [K] reach of a loop, its slack, loops on the head
    strap=11.0, strap_t=3.0, breaks=510.0,          # [K] steel beside the cord's hole; [C] MPa, S355
    pull_cap=40.0,                                  # [K] N, the motor's limit when level
    low=520.0, flat=1100.0, tripod_kg=3.0, ballast=15.0, leg=0.42, leg0=60.0, # [A] lower tripod's height on the slope, both when level; weight; [K] kg of sand; [A] foot radius per height
    price=1.0,                                      # factor on every price below
)
# euro. read = seen in a shop on 2026-12-30, else an estimate
COST = [
    ("profile 40x80 black, 1.2 m, taking 49.36 as the price of a metre", True, 59), ("twelve wheels at 2.71", True, 33),
    ("motor NEMA 23, 1.26 N·m", False, 28), ("brake 24 V, 2 N·m, at 32.67 dollar", True, 30), ("two belts HTD 3M-6, 3 m each", False, 18),
    ("motor pulley, idler bearings", False, 13), ("cable chain, 32 links at 0.70 dollar", True, 21),
    ("two AS5600, two switches", False, 12), ("driver, 24 V booster, brake switch", False, 18),
    ("supply 12 V 10 A, lead, plugs, fuse, antenna", False, 45), ("bolts, slot nuts, inserts, pins, foot pads", False, 40),
    ("steel webs, tabs, end plates, aluminium motor angle", False, 35), ("STOP and thermal switch, relay, diode, two slack switches", False, 20),
    ("6 mm cord, eye bolts", False, 14), ("filament, 3.6 kg at 20", False, 72), ("postage", False, 30),
]


def work(c):
    """Every figure the checks use, from the inputs c."""
    a = math.radians(c["slope"])
    s, co, t = math.sin(a), math.cos(a), math.tan(a)
    w = {}
    load = c["head"] + c["camera"]
    move = load + c["wires"] + c["move_kg"]
    bar = c["prof_kg"] * c["prof"] / 1000 + c["fixed_kg"] + 0.12 + 1.1 + 2.4     # + board, motor with brake, bolts and steel
    w["moving kg"], w["bare kg"] = move, bar + c["move_kg"]
    p = move * G
    cg = (c["head"] * c["head_cg"] + c["camera"] * c["axis"]) / load                  # above the head's underside
    side = (c["camera"] * c["cam_side"] - c["head"] * c["head_side"]) / load          # off the pan axis, any direction
    # elastic: a beam on two supports, the head rolling over it
    ei, span = c["e"] * c["i_flat"], c["span"] / 1000
    q = (bar - 1.1) * G / (c["prof"] / 1000)
    xs = [(0.5 + i / 200 * c["travel"] / 1000 / span) for i in range(-100, 101)]
    rolling = [p * span ** 2 * x * (1 - x) * (1 - 2 * x) / 3 / ei for x in xs]
    both = [r + q * span ** 3 / 24 / ei * (1 - 6 * x * x + 4 * x ** 3) for r, x in zip(rolling, xs)]
    w["lean by load"] = math.degrees(max(rolling) - min(rolling))
    w["lean total"] = math.degrees(max(both) - min(both))
    w["sag"] = p * span ** 3 / 48 / ei * 1000
    w["sway Hz"] = math.sqrt(48 * ei / span ** 3 / move) / 2 / math.pi
    arm = (cg + c["under"] - c["prof_z"] - c["prof_h"] / 2) / 1000
    k_bar, k_wheels = 4 * c["g"] * c["it"] / span, 8 * c["wheel_k"] * c["wheel_y"] ** 2 / 1000        # N·m per radian
    w["roll Hz"] = math.sqrt(1 / (1 / k_bar + 1 / k_wheels) / (load * arm ** 2)) / 2 / math.pi
    # wheels: top and under pressed against the profile, so weight presses one side and frees the other alike
    belt_top = c["belt_z"] + c["pulley"] * c["pitch"] / 2 / math.pi
    fall = c["hinge"] * (1 / co - 1) + (c["hinge_z"] - belt_top) * t    # weight falls so far downhill, where the belt pulls
    extra = max(p / 8 + load * G * side / 8 / c["wheel_y"], p * co / 8 + p * co * (fall + side) / 8 / (c["base"] / 2),
                p * co / 8 + p * co * fall / 8 / (c["base"] / 2) + load * G * co * side / 8 / c["wheel_y"])
    w["wheel N"] = c["preload"] + extra
    w["wheel factor"], w["wheel left"] = c["wheel_max"] / w["wheel N"], c["preload"] - extra
    edge = c["prof_w"] / 2 - c["prof_r"]
    w["track"] = min(edge - c["wheel_y"], c["wheel_y"] - 20 - c["slot"] / 2, c["prof_z"] + c["prof_h"] - c["prof_r"] - c["side_z"],
                     c["side_z"] - c["prof_z"] - c["prof_h"] / 2 - c["slot"] / 2) - c["tread"] / 2
    # drive
    r = c["pulley"] * c["pitch"] / 2 / math.pi / 1000
    kt = c["torque"] / math.sqrt(2) / c["amp"]
    hold = p * s
    up = hold + c["friction"] + c["chain_drag"] + move * c["acc_slope"] / 1000
    level = c["friction"] + c["chain_drag"] + move * c["acc"] / 1000
    peak = min(c["amp"], c["amp_max"])
    w["pull slope"], w["pull level"], w["most pull"] = up, level, kt * peak / r
    w["drive factor"], w["belt factor"] = kt * peak / r / up, c["belts"] * c["belt_work"] / up
    w["one belt"] = (c["belts"] - 1) * c["belt_work"] / hold
    w["pull down"], w["cap factor"] = kt * peak / r + hold, c["pull_cap"] / level

    def volts(v, force):                            # sine drive: back-EMF and resistance in line, inductance across
        om, i = v / 1000 / r, 1.5 * force * r / kt
        return math.hypot(om * kt + i * c["ohm"], c["fullstep"] / 4 * om * c["henry"] * i)
    w["volts"] = max(volts(c["v_level"], level), volts(c["v_slope"], up))
    ihold = 1.5 * hold * r / kt                     # peak of the sine that holds the slope 1.5 times
    heat = ihold ** 2 * c["ohm"] + c["brake_w"] * c["brake_share"]
    w["hold A"], w["heat W"] = ihold, heat
    w["box K"] = heat / c["hot_h"] / (2 * (c["box_motor"] * c["wide"] + (c["wide"] + c["box_motor"]) * c["high"]) / 1e6)
    w["supply A"] = (c["head_w"] + c["board_w"] + (1.5 * up * c["v_slope"] / 1000 + peak ** 2 * c["ohm"] + c["brake_w"]) / 0.85) / c["volt"]
    w["worst K"] = (peak ** 2 * c["ohm"] + c["brake_w"]) / c["hot_h"] / (2 * (c["box_motor"] * c["wide"] + (c["wide"] + c["box_motor"]) * c["high"]) / 1e6)
    w["stop A"] = (c["board_w"] + (1.5 * up * c["v_slope"] / 1000 + peak ** 2 * c["ohm"] + c["brake_w"]) / 0.85) / c["volt"]
    # brake: free fall while it closes, then it stops
    w["brake factor"] = c["brake"] / r / hold
    shut = c["brake_t"] + c["relay_t"]
    v1 = c["v_slope"] / 1000 + G * s * shut
    w["brake slip"] = 1e9 if w["brake factor"] <= 1 else 1000 * (
        c["v_slope"] / 1000 * shut + G * s * shut ** 2 / 2 + v1 ** 2 / 2 / ((c["brake"] / r - hold) / move))
    # belt as a spring, both ways round, carriage at the far end; the motor's own spring in line
    way = c["prof"] / 1000 + 0.07
    near = way / 2 + c["travel"] / 2000
    kb = c["belts"] * c["belt_ea"] * (1 / near + 1 / (2 * way - near))
    k = 1 / (1 / kb + 1 / (c["fullstep"] / 4 * kt * peak / r ** 2))
    turn = c["pulley"] * c["pitch"]
    w["belt Hz"] = math.sqrt(k / move) / 2 / math.pi
    w["landing"] = c["friction"] / k * 1000 + turn / c["fullstep"] / c["micro"] + turn / c["encoder"]
    w["slow rate"] = c["v_slow"] / turn * c["fullstep"] * c["micro"]
    # two magnets, 20 and 21 teeth: their phase tells the turn
    w["unique"] = turn * c["idler"]
    w["phase room"] = 360 / c["idler"] / 2 - 2 * c["enc_err"] - hold / k * 1000 / turn * 360
    # along the bar: the wheel pockets run into the stop, out of reach; the web is what a finger can meet
    last = c["travel"] / 2 + c["over_hard"]
    w["end left"], w["web gap"] = c["prof"] / 2 - last - c["pocket"], c["prof"] / 2 - last - c["web_half"]
    # both belts gone at the top of the slope: steel tabs on the webs run into rubbers on the end plate; washers keep the plate off the profile, so it does not pry
    joule = max(0.1, hold - c["friction"] - c["chain_drag"]) * c["travel"] / 1000
    w["runaway"], w["runaway J"] = math.sqrt(2 * joule / move), joule
    blow = joule / c["crush"] * 1000                # N on each side: twice the energy over the give, by two rubbers
    w["blow"], w["stop factor"] = 2 * blow, c["bolt"] / blow
    w["stop steel"] = c["yields"] / max(blow * (c["pad_y"] - c["bolt_y"]) * 6 / c["end_h"] / c["end_t"] ** 2,
                                        blow * (c["pad_y"] - c["prof_w"] / 2 - 1 - c["web"]) * 6 / c["tab_h"] / c["tab_t"] ** 2)
    # on two tripods: how far inside the low support all weight stays, and what one tripod carries at most
    far = c["travel"] / 2 + c["over_hard"]
    out = far + c["hinge"] * (1 / co - 1) + c["hinge_z"] * t + side
    w["inside"] = c["span"] / 2 - (move * out + bar * c["high"] / 2 * t) / (bar + move)
    w["one tripod kg"] = bar / 2 + move * (c["span"] / 2 + far) / c["span"]
    # on the floor: height and offset of the whole machine's weight, feet 30 high
    allkg = bar + move
    high = (bar * c["high"] / 2 + (move - load) * c["high"] + load * (c["under"] + cg)) / allkg + 30
    w["tip"] = math.degrees(math.atan((c["track"] / 2 - load * side / allkg) / high))
    w["push"] = (allkg * G * c["track"] / 2 - load * G * side) / (c["under"] + c["axis"] + 30)
    # the head on its hinge: pushed at the lens towards the hinge, held by the latch (level) or both props (slope)
    lens_up, back = c["under"] + c["axis"] - c["hinge_z"], load * G * (c["hinge"] - side)
    d, z = c["hinge"] + c["stay"], c["tip_z"]
    tx, tz = d * co - z * s, d * s + z * co         # upper pivot at the slope: downhill of and above the hinge
    lx, lz = tx - c["prop_x"], tz - c["prop_z"]
    lever = abs(tx * lz - tz * lx) / math.hypot(lx, lz)
    w["latch push"] = (c["hold"] * (c["hinge"] + c["deck"]) + back) / lens_up
    w["prop push"] = (2 * c["hold"] * lever + back) / lens_up
    # sideways on two tripods, head high: the line through the feet on one side, half a foot radius from the middle
    low, up_ = c["low"], c["low"] + c["span"] * s
    near_, far_ = (0.5 * (c["leg"] * h + c["leg0"]) for h in (low, up_))
    at = 0.5 + c["travel"] / 2 / c["span"]
    keeps = (c["tripod_kg"] + c["ballast"]) * far_ + c["tripod_kg"] * near_ + bar * (near_ + far_) / 2 + move * (near_ + at * (far_ - near_)) - load * side
    w["lens high"] = up_ - (c["span"] - c["travel"]) / 2 * s + c["hinge"] * s + 32 + (26 + c["hinge_z"]) * co + c["under"] - c["hinge_z"] + c["axis"]
    w["tripod push"] = keeps * G / w["lens high"]
    w["flat push"] = ((2 * c["tripod_kg"] + c["ballast"] + allkg) * 0.5 * (c["leg"] * c["flat"] + c["leg0"]) - load * side) * G / (c["flat"] + 58 + c["under"] + c["axis"])
    # cords: a loop is two strands, knots halve their strength; the head's catches it when the end plate has stopped the carriage
    w["cord factor"] = c["cord"] / (allkg * G)
    caught = load * w["runaway"] ** 2 / 2 + load * G * c["slack"] / 1000
    w["cord catch"] = c["loops"] * c["cord"] * c["cord_give"] * c["cord_l"] / 4000 / caught
    pulls = math.sqrt(2 * caught * 2 * c["loops"] * c["cord"] / (c["cord_give"] * c["cord_l"] / 1000))
    w["cord steel"] = c["strap"] * c["strap_t"] * c["breaks"] / pulls
    # printed parts with a push at the lens on top of the weight: head plate, foot arm, tripod joint
    lens = c["push"] * (c["axis"] + c["plate_t"])
    plate = (load * G * c["hinge"] * c["stay"] / (c["hinge"] + c["stay"]) + lens) / (120 * c["plate_t"] ** 2 / 6)
    foot = allkg * G / 2 * (c["track"] / 2 - 30) / (c["arm_w"] * c["arm_t"] ** 2 / 6)
    joint = c["push"] * (c["axis"] + c["under"] + 40) / (c["joint_l"] * c["joint_t"] ** 2 / 6)
    w["print factor"] = c["petg"] / max(plate, foot, joint)
    # fits
    room = c["wide"] / 2 - 2.5 - c["wall"] - c["prof_w"] / 2 - c["slit"] - 1          # beside the web, inside the lower wall
    w["beside"] = room - max(c["chain_w"], c["belts"] * c["belt_w"] + c["belt_gap"] + 2)
    w["chain loop"] = c["side_z"] - c["wheel_w"] / 2 - 6 - c["wall"] - 1 - (2 * c["chain_r"] + c["chain_h"])     # 6: the pocket's floor
    w["wheel floor"] = c["prof_z"] - c["wheel_d"] - c["wall"] - 5                                               # 5: the web's lower edge
    w["bolt gap"] = c["wheel_y"] - c["wheel_w"] / 2 - c["axle_nut"] - 20 - c["slot_bolt"] / 2                  # slots lie 20 off the middle
    w["chain fill"] = c["chain_in"] - 1.1 * c["cable"]
    w["wires in slit"] = c["slit"] - c["wire"]
    w["plug above"] = c["under"] + c["plug_z"] - 10 - c["high"]
    steel = 1 + c["end_t"] + 8                       # washer, end plate and bolt heads stand in both boxes
    w["motor box"] = min(c["high"] - 2 * c["wall"] - c["motor_w"], c["box_motor"] - 2 * c["wall"] - c["motor_w"] - steel,
                         c["wide"] - 5 - 2 * c["wall"] - c["motor_l"] - 13)
    ends = c["box_board"] - 2 * c["wall"], c["wide"] - 5 - 2 * c["wall"]
    w["board box"] = min(max(ends) - c["board"][0], min(ends) - c["board"][1] - steel, c["high"] - 2 * c["wall"] - c["board"][2] - 20)
    w["deck"] = c["under"] - c["plate_t"] - c["high"] - c["wheel_d"]        # wheel tops under the head's plate
    w["gap"], w["slit"] = c["clear"], c["slit"]
    w["volt drop"] = 2 * c["supply_len"] * 0.0175 * c["supply_a"] / c["supply_mm2"]
    w["long"] = c["prof"] + c["box_motor"] + c["box_board"]
    w["euro"] = c["price"] * sum(row[2] for row in COST)
    w["camera"] = c["under"] + c["axis"]
    return w


# id, what, figure, least, most, and an input that must turn it red
CHECKS = [
    ("SLD-01", "room for the end stop past the last position, mm", "end left", IN["stop_l"], None, {"travel": 1020.0}),
    ("SLD-10", "camera leans over the travel by the load, degrees", "lean by load", None, 0.04, {"i_flat": 5e-8}),
    ("SLD-11", "rocking of the head on wheels and bar, Hz", "roll Hz", 8, None, {"wheel_k": 100.0}),
    ("SLD-11", "bouncing on the bar, Hz", "sway Hz", 8, None, {"i_flat": 0.5e-8}),
    ("SLD-12", "wheel, times its heaviest load", "wheel factor", 2, None, {"wheel_max": 50.0}),
    ("SLD-13", "every wheel stays pressed on, N left", "wheel left", 3, None, {"preload": 15.0}),
    ("SLD-13", "wheel tread on the flat of the profile, mm to spare", "track", 0, None, {"wheel_y": 38.0}),
    ("SLD-14", "tips over on its feet at, degrees", "tip", 10, None, {"head_cg": 6000.0}),
    ("SLD-14", "sideways push at the lens that tips it, N", "push", 50, None, {"track": 100.0}),
    ("SLD-15", "weight stays inside the low tripod on the slope, mm", "inside", 100, None, {"span": 640.0}),
    ("SLD-16", "one tripod carries at most, kg", "one tripod kg", None, 20, {"head": 15.0}),
    ("SLD-17", "one belt alone holds the slope, times", "one belt", 1.5, None, {"belts": 1}),
    ("SLD-17", "end plate's bolts, times a carriage that lost both belts", "stop factor", 2, None, {"bolt": 3000.0}),
    ("SLD-17", "steel of end plate and strike tabs, times that blow", "stop steel", 1.5, None, {"end_t": 4.0}),
    ("SLD-18", "push at the lens that the latch holds, level, N", "latch push", 150, None, {"hold": 100.0}),
    ("SLD-18", "push at the lens that the props hold on the slope, N", "prop push", 150, None, {"prop_x": 20.0, "hold": 100.0}),
    ("SLD-19", "sideways push at the lens on two tripods with sand, 30 degrees, N", "tripod push", 50, None, {"ballast": 0.0}),
    ("SLD-19", "the same, level, both tripods high, N", "flat push", 50, None, {"ballast": 0.0}),
    ("SLD-20", "motor pull on the slope, times the load", "drive factor", 1.5, None, {"torque": 0.45}),
    ("SLD-20", "volts the motor needs at 1.5 times the load", "volts", None, IN["volt"] - IN["volt_lost"], {"v_level": 600.0}),
    ("SLD-21", "both belts' working pull, times the load", "belt factor", 2, None, {"belt_work": 26.0}),
    ("SLD-22", "carriage on the belt, Hz", "belt Hz", 8, None, {"belt_ea": 5e3}),
    ("SLD-23", "lands on a preset within, mm", "landing", None, 0.25, {"friction": 40.0}),
    ("SLD-24", "microsteps a second at the slowest speed", "slow rate", 200, None, {"micro": 16}),
    ("SLD-26", "end box above the room, K", "box K", None, 30, {"hot_h": 2.0}),
    ("SLD-30", "brake holds the slope without power, times", "brake factor", 1.5, None, {"brake": 0.4}),
    ("SLD-31", "slips while the brake closes, mm", "brake slip", None, 25, {"brake_t": 0.15}),
    ("SLD-32", "position known over, mm", "unique", IN["travel"] + 2 * IN["over_hard"], None, {"idler": 16}),
    ("SLD-32", "phase to spare between two turns, degrees", "phase room", 2, None, {"enc_err": 4.0}),
    ("SLD-35", "end box above the room at full current and full brake voltage, K", "worst K", None, 40, {"hot_h": 5.0}),
    ("SLD-35", "current through the STOP switch, A", "stop A", None, 5, {"ohm": 4.0}),
    ("SLD-40", "motor and weight together downhill, N", "pull down", None, 150, {"torque": 3.0}),
    ("SLD-43", "widest slit beside a moving part, mm", "slit", None, 4, {"slit": 7.5}),
    ("SLD-43", "web to end box at the rubber stop, mm", "web gap", 25, None, {"web_half": 74.0}),
    ("SLD-43", "motor's limit when level, times what the move needs", "cap factor", 2, None, {"pull_cap": 20.0}),
    ("SLD-44", "safety cord, times the whole weight", "cord factor", 12, None, {"cord": 1500.0}),
    ("SLD-44", "head's cord, times the energy of a head that broke loose in the runaway", "cord catch", 2, None, {"cord": 3000.0}),
    ("SLD-44", "steel that holds the head's cord, times its pull then", "cord steel", 1.5, None, {"strap_t": 1.0}),
    ("SLD-41", "moving parts above the covers, mm", "gap", 3, None, {"clear": 1.0}),
    ("SLD-41", "under wheels and web above the floor, mm", "wheel floor", 3, None, {"prof_z": 30.0}),
    ("SLD-41", "wheel tops under the head's plate, mm", "deck", 1, None, {"wheel_d": 27.0}),
    ("SLD-41", "axles under the profile past the bolts in its slots, mm", "bolt gap", 1, None, {"slot_bolt": 8.0}),
    ("SLD-50", "chain loop under the side wheels, mm to spare", "chain loop", 1, None, {"chain_r": 24.0}),
    ("SLD-50", "belt and chain in the rooms beside the profile, mm to spare", "beside", 2, None, {"wide": 138.0}),
    ("SLD-51", "supply lead in the chain, mm to spare", "chain fill", 0, None, {"cable": 9.5}),
    ("SLD-51", "its two wires one behind the other through the slit, mm to spare", "wires in slit", 1, None, {"wire": 7.4}),
    ("SLD-52", "volts lost to the head", "volt drop", None, 0.25, {"supply_mm2": 1.0}),
    ("SLD-53", "motor with brake in its end box, mm to spare", "motor box", 5, None, {"motor_w": 70.0}),
    ("SLD-53", "Rev B with its plugs in its end box, mm to spare", "board box", 5, None, {"board": (100.0, 120.0, 45.0)}),
    ("SLD-54", "one supply for slider and head at 11 V, A", "supply A", None, IN["supply_max"], {"head_w": 60.0}),
    ("SLD-55", "the head's supply plug passes above the covers by, mm", "plug above", 20, None, {"plug_z": -10.0}),
    ("SLD-60", "longest piece, mm", "long", None, 1500, {"prof": 1600.0}),
    ("SLD-61", "weight without the head, kg", "bare kg", None, 15, {"prof_kg": 12.0}),
    ("SLD-62", "parts to buy, euro", "euro", None, 550, {"price": 1.6}),
    ("SLD-65", "printed parts, times their load", "print factor", 3, None, {"plate_t": 5.0}),
]


def verdict(value, least, most):
    return (least is None or value >= least - 1e-9) and (most is None or value <= most + 1e-9)


def main(red):
    bad = 0
    w = work(IN)
    print(f"moves {w['moving kg']:.1f} kg, weighs {w['bare kg']:.1f} kg without the head, {w['long']:.0f} x {IN['wide']:.0f} x {IN['high']:.0f}, "
          f"lens {w['camera']:.0f} above the underside, {w['euro']:.0f} euro;\npull {w['pull level']:.0f} N level and {w['pull slope']:.0f} N at the slope, "
          f"one that lost both belts arrives at {w['runaway']:.1f} m/s, {w['runaway J']:.0f} J; lens {w['lens high']:.0f} above the floor on tripods\nsag {w['sag']:.2f} mm, lean with the bar's own weight {w['lean total']:.3f} degrees, heaviest wheel {w['wheel N']:.0f} N, holds at {w['hold A']:.1f} A, {w['heat W']:.1f} W")
    for cid, what, figure, least, most, wrong in CHECKS:
        value = work({**IN, **wrong})[figure] if red else w[figure]
        ok = verdict(value, least, most) != red
        bad += not ok
        limit = f"at least {least:g}" if most is None else f"at most {most:g}"
        print(f"{('ok  ' if ok else 'FAIL') if not red else ('red ' if ok else 'BLIND')} {cid} {what}: {value:.3g}, {limit}")
    print("\nslider geometry", ("each check can fail" if not bad else "a check cannot fail") if red else ("RED" if bad else "ok"))
    return bad


if __name__ == "__main__":
    sys.exit(1 if main("--red" in sys.argv) else 0)
