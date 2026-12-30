# Module spec: slider (SLD)

Status: **proposed, waits for the owner (gate 1).** Approving PR 67 approves this spec. The owner picked form C and set its
direction on 2026-12-30 (`DECISIONS.md`). Brief: `docs/briefs/S6-01.md`. Nothing is built, measured or ordered, and nothing
will be before the head is finished (owner, 2026-12-30). Every figure below is a calculation from
`mechanica/slider/slider_geom.py`, never a measurement.

## What it does

CMGRIP Slider carries the finished CMGRIP Head, unchanged, over 1000 mm in a straight line, level or up a slope of up to
30°. It stands on two tripods or on its own feet. CMGRIP Panel drives it without a wire, together with the head's own axes.

## The design

![Block model: level on its feet, at 30 degrees on two tripods, and the carriage on its wheels](../../docs/images/slider.png)

*A block model, not a photo and not a finished design: https://claude.ai/artifact/89HRSHX4kGiH639pE3MuVU (private to the
owner). `mechanica/slider/design_3d.py` writes it and reads every size from `slider_geom.py`.*

- **Bar.** One black aluminium 40 × 80 mm profile of 1200 mm, lying flat, inside printed covers of at most 200 mm each.
  With an end box at each side it is 1390 × 148 × 80 mm and 9.3 kg.
- **Carriage.** A printed saddle round the profile on twelve printer wheels, straight on the profile's flat faces: four on
  top, four under, two at each side. No linear rails. Under and side wheels are pressed on by an eccentric nut (the knob).
- **Head plate.** A round printed plate, as wide as the head, hides the carriage. It swings on a hinge at its uphill side.
- **Drive.** Motor with brake in one end box, a toothed belt in the room beside the profile, the board in the other box.
- **Family.** The head's Ø186 mm runs on down to the bar. The panel gives the bar its black band, white line, set-back foot
  with a 45° bevel and 9 mm corners.

| Part | Printed | Bought |
| --- | --- | --- |
| Bar | covers, both end boxes | profile |
| Carriage and head plate | saddle, plate, two props | wheels, steel pin and axles |
| Drive | belt clamp, tensioner, idler wheel with 21 teeth | motor, brake, belt, motor pulley, bearings |
| Cable | clips and guides | cable chain, lead, plugs |
| Supports | feet arms, tripod hinges | steel pins and bolts, foot pads, tripod inserts (in the house) |

The motor pulley stays metal, because its teeth set how evenly a slow move runs. The chain stays bought, because a printed one
rattles. Parts to buy: about € 419, without head, camera, tripods and the Rev B board that is in the house. Profile, wheels,
brake and chain were priced in a shop (€ 143), the rest are estimates.

## How to read a criterion

**[W]** the owner's wish (chat, 2026-12-30). **[P]** physical, a standard or a catalogue. **[K]** chosen by Claude, a knob:
the price of moving it follows. Checks: **geometry** = `slider_geom.py`; `--red` proves that each check can fail. **host** =
host test on plain C++, later. **owner** = a run (gate 3), later.

## Criteria

### What it must do
- **SLD-01 Travel [W].** The head travels 1000 mm between its soft ends, and at least 2 mm of profile is left past the
  rubber stop. *Geometry.*
- **SLD-02 Stands [W]** on two tripods, one under each end by 3/8"-16 (1/4"-20 beside it), or on four adjustable feet.
  Never on one tripod. *Owner.*
- **SLD-03 Slope [W].** Works from level to 30° lengthwise, not vertical. The hinge on each tripod clamps at any angle. On
  its feet it is for level use. *Geometry for the loads, owner.*
- **SLD-04 The head stays as it is [W].** It bolts on by its own 3/8" insert, and a pin in its 1/4" insert stops it from
  turning. No hole or change in the head. *Owner.*
- **SLD-05 Upright head [K].** The head stands level at every slope: its plate swings on a hinge, set by hand with a bubble
  level and held by two props. It slopes one way; for the other way the slider is turned round. *Price:* without it every
  pan on a slope tilts the picture.
- **SLD-06 One family [W].** Band, white line, bevel and corners as on the panel, the head's diameter for the head plate, all
  black. No visible screw on the front or top. *Owner, by eye.*

### Stiffness and strength
- **SLD-10 Lean of the camera [K]: at most 0.04° over the whole travel, by the load that rolls.** That is 1 % of the
  picture's height at 140 mm on Micro Four Thirds. The calculation gives 0.035° with the profile lying flat. *Price:* a
  heavier 40 × 80 or the profile on edge gives less lean, for weight or 40 mm of height. Not in this number: the profile's own
  weight and bow, up to about 0.2°. That error is the same on every pass, so firmware corrects tilt and pan from a table over
  the travel (the knob). *Geometry; owner measures the bow.*
- **SLD-11 Shaking [K]:** rocking and bouncing at 8 Hz or more, the head's own gate (`head-v2.md`). The wheels' stiffness is
  ASSUMED; tripods are not in the calculation. *Geometry, owner.*
- **SLD-12 Wheels [K]:** each wheel holds at least twice its heaviest load. Polycarbonate, 24.4 mm, two 625 bearings; sellers
  quote the maker with 25 lb or 25 kg a wheel, and the check takes the lower. Not black POM: a forum's rule of thumb gives
  it a quarter of that, and it gets flat spots where it stands. Same size, so it can be swapped. *Geometry.*
- **SLD-13 No play [K]:** every wheel stays pressed on by at least 3 N, level and at 30°, with the camera swung out any way,
  and its tread stays on the flat of the profile. *Price:* more pressure rolls heavier. *Geometry.*
- **SLD-14 Tipping on its feet [K]:** the slider as a whole stands to 10° sideways, and takes a push of 50 N at the lens, on feet 290 mm
  apart. The head on its hinge does not yet (SLD-18).
  *Price:* narrower feet, less push. *Geometry, owner.*
- **SLD-15 Tipping on two tripods [K]:** at 30° with the head at the low end all weight falls at least 100 mm inside the
  low tripod. *Geometry.*
- **SLD-16 Tripods [K]:** one tripod carries at most 20 kg; the calculation gives 11 kg, so **each tripod must be rated for
  12 kg or more**. The owner's tripods are not known yet. *Geometry.*

### Drive
- **SLD-20 Motor [K]:** at 30° at least 1.5 times the load, as on the head (TLT-14), at the lowest supply of 11 V. A NEMA 23
  motor of 1.26 N·m straight on a 20-tooth pulley (60 mm a turn): no reduction, so it turns slowly and stays quiet. *Price:*
  a smaller motor needs a reduction with a second belt. *Geometry.*
- **SLD-21 Belt [K]:** HTD 3M, 15 mm wide, works at half its rated pull or less, with a tensioner that moves both ways
  and locks (PF-24). GT2 of 6 mm is too weak for a slope. A belt that breaks on a slope lets the carriage run to
  the low stop: the brake on the motor does not cover that (SLD-17). *Geometry; the tensioner in S6-02.*
- **SLD-22 Belt as a spring [K]:** carriage on its belt at 8 Hz or more. *Geometry.*
- **SLD-23 Landing [K]:** within 0.25 mm, always from the same side. Seen from 3 m that is TGT-05's 0.005°. *Price:*
  a tighter landing needs a scale along the bar. *Geometry, owner.*
- **SLD-24 Slowest clean speed [K]:** 0.5 mm/s, the full travel in 33 minutes, at 200 microsteps a second or more.
  *Geometry for the steps, owner for the picture.*
- **SLD-25 Fastest speed and noise [K]:** 200 mm/s level (the travel in 5 s) and 120 mm/s on a slope, no louder than NC35, and
  slow moves inaudible at 2 m, as TGT-04. No source gives the noise of these wheels on this profile, so S6-04 tries it on a
  short piece first. *Owner.*
- **SLD-26 Heat [K]:** the closed end box stays within 30 K of the room while it holds a slope. The brake is released at
  24 V and then held open at half that; at full voltage it would add 11.5 W. *Geometry, owner.*

### Holding, position and faults
- **SLD-30 Power loss on a slope [P]:** a brake that closes by spring holds at least 1.5 times the load without any power. It
  sits on the motor, runs on 24 V from a small booster and is switched by Rev B's fan output, which is off at reset: no
  firmware means brake on. *Geometry, owner.*
- **SLD-31 Slip [K]:** at most 25 mm while the brake closes, from full speed downhill. *Geometry, owner.*
- **SLD-32 Position after a restart [K]:** known within 0.5 mm without moving, as the head knows its own (ENC-06). Two AS5600
  sensors on belt wheels of 20 and 21 teeth: together they tell the place over 1260 mm. *Price:* a homing run saves
  € 6, and moves the camera at every start. *Geometry; host for the arithmetic; owner.*
- **SLD-33 Ends [K]:** soft end, 3 mm on a switch on a home input, 8 mm on a rubber stop. A switch lets the motor
  go back only, away from that end. *Geometry, host.*
- **SLD-34 Lost control [K]:** slider and head stop when either loses the other or the panel; the motor holds, and the
  brake closes after a standstill of a set time (a knob, since it clicks). *Host, owner.*

### Hands and cables
- **SLD-40 Fingers [K]:** the slit beside the profile is at most 8 mm wide, the wheels and stops sit under covers, and the motor cannot
  pull more than 150 N. That is not enough yet (SLD-43). *Geometry.*
- **SLD-41 Clear [K]:** moving parts pass at least 3 mm over the covers, at every slope, and over the floor inside. *Geometry.*
- **SLD-50 Cable chain and belt [K]:** fit in the rooms beside the profile with 2 mm to spare. Bend radius 18 mm. *Geometry.*
- **SLD-51 The head's supply [W].** Its lead (2 × 1.5 mm²) runs from the board's box through the chain with 10 % to spare, rises
  through the slit as two single wires behind each other, crosses at the hinge so it does not stretch when the plate swings, and goes
  clipped round the plate to the socket at the back of the head (GX12-2, 35 mm above its underside). *Geometry, owner.*
- **SLD-52 Voltage at the head [K]:** at most 0.25 V lost over 3 m at 3 A. At the lowest supply that leaves the head
  10.8 V, so a battery is empty for the slider at 11.3 V (POW-06). *Geometry.*
- **SLD-53 End boxes [K]:** motor with brake in one, Rev B with its plugs in the other, 5 mm to spare. *Geometry.*
- **SLD-54 One cable to the outside [K]:** a 12 V supply of 10 A feeds slider and head; the calculation gives 6.4 A at 11 V. The head's
  branch has its own 5 A fuse before the slider's board. A locking input plug for 10 A or more. *Geometry, owner.*
- **SLD-55 The head's plug passes over everything [K]:** at least 20 mm above the covers over the whole travel. *Geometry.*
- **SLD-56 No network cable [W].** Head and slider both work over WiFi. The slider's antenna sits inside the printed box, away from the
  profile; the head's sits on its own socket. *Owner.*

### Making and carrying
- **SLD-60 One piece, at most 1500 mm [K].** A joint in the middle would put a step under the wheels. *Price:* a bag of
  1.5 m. *Geometry.*
- **SLD-61 Weight [K]:** at most 15 kg without head and camera. *Geometry.*
- **SLD-62 Cost [K]:** at most € 550 in parts. The owner has named no limit. *Geometry, on estimates.*
- **SLD-63 Print as much as possible [W],** on any common printer: no part over 200 mm, no supports, roofs at 45°. Bought is only
  what must be metal, elastic or exact (table above). *Geometry in S6-02.*
- **SLD-64 Shops [K]:** sizes a normal shop sells: a slot 8 profile cut to length, printer wheels, open belt. The profile's price is
  from aluxprofiel.nl, which is not on the owner's list of shops yet. *Owner.*
- **SLD-65 Printed parts that carry [K]:** head plate, feet arms and tripod hinges hold at least 3 times their load, with a push
  of 50 N at the lens on top of the weight. Each hinge turns on a steel pin, and bolts go right through. *Geometry.*

### Not met yet
A fresh reviewer looked at the block model for ways it could hurt someone (2026-12-30). S6-02 designs these out and gives each its
check. **Until then the slider is not to be built for use on a slope or among people.**
- **SLD-17 A broken belt on a slope [K].** The brake sits on the motor, so a broken belt, slipped pulley or failed belt clamp lets the
  carriage go. By calculation it reaches 2.7 m/s at the low end, 28 J. Meant to prevent it: a spring catch on the carriage that a slack belt lets
  grip the profile, and a steel end stop bolted in the profile's slot.
- **SLD-18 The head on its hinge [K].** Level, the head plate is held at its hinge only: a push of about 17 to 28 N at the lens towards the
  hinge lifts it, and SLD-14 asks 50 N. Meant to prevent it: a positive latch at the plate's other end, and props that cannot
  let go of the plate on a hand.
- **SLD-19 Sideways on tripods [K].** At 30°, with the head high, about 35 N at the lens tips it on the tripods as drawn, which are
  placeholders. Meant to prevent it: ballast on the high tripod, and this case in the checks with the owner's real tripods.
- **SLD-43 The slit [K].** The carriage's web runs right at the mouth of a 7.5 mm slit and stops 18 mm from the end box, where ISO 13854 asks 25 mm for
  a finger. Meant to prevent it: thin steel webs in slits of 4 mm at most, 25 mm at the ends, and a motor that is limited to what the move needs and lets
  go when the carriage lags.
- **SLD-35 Other faults [K].** The brake closes on a driver fault and on a stall. A thermal cut-out sits on the motor, on a metal plate. STOP
  also sits on the slider itself. The supply stays outside the printed boxes.
- **SLD-44 Safety cords [K].** Steel cords hold head and camera to the profile and the profile to both tripods, as theatres ask for anything
  that can fall on people.

## Head or slider: one board, one firmware

The slider takes the second assembled Rev B: one driver socket, two home inputs, two sensor ports, the fan output for the
brake and the network. It needs no new board, only two bought modules (24 V booster and brake switch). The motor's 2.8 A is within
the TMC2240's 3 A peak.
- **SLD-75 It knows what it is [W].** The same firmware runs in head and slider. The role is chosen once on the setup page and
  kept over a power loss. *Host.*
- **SLD-76 The wiring confirms it [K].** In the slider a small plug ties home input 3 to ground. When plug and stored role
  disagree, or no role is stored, the board moves nothing, keeps the brake output low and says so. This matters because the same output runs
  the fan in a head: a slider that thinks it is a head would release its brake. *Host, owner.*
- **SLD-77 It says what it is [W].** The announcement on the network and the answer to `/ptz/info` carry the role, so the
  panel shows a slider as a slider. *Host.*

## Proposals for the link and the panel (S6-03 decides, with the owner)

Nothing here changes `head-link.md` or `controller.md` yet. The owner's wish for a wireless slider with an identity of its own replaces the earlier
proposal of a slider hidden behind the head on a wired network.
- **SLD-70 A pair.** The slider is a device of its own on the link. On the setup page it is told which head it carries; the panel
  then shows the two as one and sends its commands to both.
- **SLD-71 Arrive together.** Each keeps its own part of a preset. On a recall they tell each other their shortest time and both take
  the longer one, so all axes start and land together (LNK-31). No setpoints go through the air, so a late packet does not shake the picture.
- **SLD-72 Stop.** Both hear the stop message themselves (LNK-12). They also send each other a sign of life; without it for 250 ms
  both brake to a standstill.
- **SLD-73 Messages.** The slider's speed goes to the slider, so `/ptz/move` for a head stays as it is. Role, place and top speed
  come at the end of the existing answers (LNK-07).
- **SLD-74 A control of its own [W].** All five move at the same time and none gives up its place. Stick x, y, twist and focus fill
  the panel's four analog inputs, so the slider's needs a fifth: free GPIO36, or a second ADC at another address. Claude
  proposes a sprung thumb lever for the left hand, so that letting go means standing still. The panel's form is the owner's.
- **Without a router.** LNK-05 covers a cable, not WiFi. Someone must make the network: a small travel router, or the slider itself.

## Assumed, to settle in S6-02

Stiffness and rolling resistance of the wheels, outside size of the cable chain, brake length and closing time, power at half voltage,
the profile's torsion and corner radius, the leads, weight of the printed parts, the head's 3 A, and every price not read in a shop. They are marked `[A]` in
`slider_geom.py`. The head weighs 3.74 kg without camera by its 3D design, not by a scale.

Sources, read 2026-12-30: [aluxprofiel.nl](https://www.aluxprofiel.nl/aluminium-constructieprofiel-4080-zwart/a3831?m=4259) (profile: 2.342 kg/m, 14.83 cm⁴ flat, € 49.36 with VAT, the page
does not say for which length), [V-Slot Poland](https://vslot-poland.com/en_US/p/Xtreme-Solid-V-Wheel-Kit/7222) (wheel, € 2.71), [OpenBuilds forum](https://openbuilds.com/threads/what-are-the-weight-limits-for-the-dual-v-wheels.481/) (POM wheels, from a search result),
Gates (HTD 3M working pull), StepperOnline (motor and brake), Analog Devices (TMC2240), [igus](https://www.igus.ca/product/series-E2-10) (E2.10).
