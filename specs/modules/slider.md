# Module spec: slider (SLD)

Status: **proposed, waits for the owner (gate 1).** Approving the PR approves this spec; the pick of form A, B or C comes
with it. Brief: `docs/briefs/S6-01.md`. Nothing is built, measured or ordered, and nothing will be before the head is
finished (owner, 2026-12-30). Every figure below is a calculation from `mechanica/slider/slider_geom.py`, never a measurement.

## What it does

CMGRIP Slider carries the finished CMGRIP Head, unchanged, over 1000 mm in a straight line, level or up a slope of up to
30°. It stands on two tripods or on its own feet. CMGRIP Panel drives it together with the head's own axes.

## The three forms

![Block models of the three forms, level and at 30 degrees](../../docs/images/slider-forms.png)

*Block models, not a photo and not a finished design: https://claude.ai/artifact/89HRSHX4kGiH639pE3MuVU (private to the
owner). They come from `mechanica/slider/forms_3d.py`, which reads every size from `slider_geom.py`.*

| | A "Balk" (beam) | B "Spoor" (track) | C "Bar" |
| --- | --- | --- | --- |
| Carries | one 80 × 40 profile on edge | two 80 × 40 profiles on edge | one 80 × 40 profile lying flat |
| Guide | one MGN12 rail, two blocks | two rails 310 apart, four blocks | two rails 40 apart, four blocks |
| Head | on a hinged table above the beam | sunk between the tracks, in a cradle on two pivots | on a hinged table above the bar |
| Belt and cable chain | open beside the beam | in a strip inside each track | hidden inside printed covers |
| Outside, length × width × height | 1390 × 134 × 80 | 1450 × 350 × 80 | 1390 × 136 × 70 |
| Lens above the underside, level | 370 mm | 309 mm | 351 mm |
| Weight without head and camera | 10.3 kg | 17.8 kg | 12.9 kg |
| Parts to buy, estimate | € 374 | € 518 | € 458 |
| Camera lean by the load, over the travel | 0.008° | 0.006° | 0.032° |
| Good at | lightest and cheapest, few printed parts, everything within reach | stiffest and hardest to tip over, lowest lens, slopes both ways without turning it round | one calm closed shape that matches the panel, nothing to catch a sleeve or finger, narrow |
| Weak at | looks like a machine; dust and fingers reach belt and chain | wide and heavy, needs a car and two hands | most printing (about 2.6 kg), least stiff of the three |

**Claude advises C.** It passes every check, is 5 kg lighter and 214 mm narrower than B, and is the only one whose moving
parts are covered. B is the better pick when most work is on a slope or on the floor among people.

The prices are for one slider without head, camera, tripods and Rev B board (the second assembled board is in the house).
Only the profile, the cable chain and the brake were priced in a shop, about € 90 to € 146 of the total; the rest are
estimates. S6-02 replaces them before anything is bought.

## How to read a criterion

**[W]** the owner's wish (chat, 2026-12-30). **[P]** physical, a standard or a catalogue. **[K]** chosen by Claude, a knob:
the price of moving it follows. Checks: **geometry** = `slider_geom.py`, for all three forms; `--red` proves that each
check can fail. **host** = host test on plain C++, later. **owner** = a run (gate 3), later.

## Criteria

### What it must do
- **SLD-01 Travel [W].** The head travels 1000 mm between its soft ends, and at least 5 mm of rail is left past the
  rubber stop. *Geometry.*
- **SLD-02 Stands [W]** on two tripods, one under each end by 3/8"-16 (1/4"-20 beside it), or on four adjustable feet.
  Never on one tripod. *Owner.*
- **SLD-03 Slope [W].** Works from level to 30° lengthwise, not vertical. The hinged plate on each tripod locks at any
  angle. On its feet it is for level use; a slope takes a tripod under the high end. *Geometry for the loads, owner.*
- **SLD-04 The head stays as it is [W].** It bolts on by its own 3/8" insert, and a pin in its 1/4" insert stops it from
  turning. No hole or change in the head. *Owner.*
- **SLD-05 Upright head [K].** The head stands level at every slope: by a table hinged at the high end (A, C) or by a
  cradle on two pivots (B), set by hand with a bubble level and locked. Without it, a pan on a slope would roll the horizon.
  A and C slope one way; for the other way the slider is turned round. *Price:* leaving it out saves about € 20 and
  22 mm of height, and every pan on a slope then tilts the picture.

### Stiffness and strength
- **SLD-10 Lean of the camera [K]: at most 0.04° over the whole travel, by the load that rolls.** That is 1 % of the
  picture's height at 140 mm on Micro Four Thirds. *Price:* 0.02° rules out C. Not in this number: the profile's own
  weight and its bow. The standard for extrusions allows about 1.3 mm over this length, up to 0.2° at the ends. That error is
  the same on every pass, so firmware corrects tilt and pan from a table over the travel (the knob). *Geometry; owner
  measures the bow.*
- **SLD-11 Shaking [K]:** rocking and bouncing of the head on the bar at 8 Hz or more, the head's own gate
  (`head-v2.md`). Tripods and the play in the blocks are not in the calculation. *Price:* lower means a longer wait
  after a move. *Geometry, owner.*
- **SLD-12 Blocks [K]:** each block holds at least 3 times its load. *Geometry.*
- **SLD-13 Weight between the blocks [K]:** level and at 30°, with the camera swung out along the rail, the weight falls
  at least 3 mm inside the two blocks, so none is pulled up. *Price:* a longer carriage needs a longer rail than the
  stocked 1200 mm. *Geometry.*
- **SLD-14 Tipping on its feet [K]:** stands to 10° sideways, and takes a push of 50 N at the lens. A and C fold out
  arms to 300 and 240 mm for it. *Price:* narrower feet, less push. *Geometry, owner.*
- **SLD-15 Tipping on two tripods [K]:** at 30° with the head at the low end all weight falls at least 100 mm inside the
  low tripod. *Geometry.*
- **SLD-16 Tripods [K]:** one tripod carries at most 20 kg. The figures are 12 (A), 15 (B) and 13 kg (C), so **each
  tripod must be rated for that**. The owner's tripods are not known yet. *Geometry.*

### Drive
- **SLD-20 Motor [K]:** at 30° at least 1.5 times the load, as on the head (TLT-14), at the lowest supply of 11 V. A NEMA 23
  motor of 1.26 N·m straight on a 20-tooth pulley (60 mm a turn): no reduction, so it turns slowly and stays quiet. *Price:*
  a smaller motor needs a reduction with a second belt. *Geometry.*
- **SLD-21 Belt [K]:** HTD 3M, 15 mm wide, works at half its rated pull or less, with a tensioner that moves both ways
  and locks (PF-24). GT2 of 6 mm is too weak for a slope. A belt that breaks on a slope lets the carriage run to
  the low stop: the one single fault the brake does not cover. *Geometry; the tensioner in S6-02.*
- **SLD-22 Belt as a spring [K]:** carriage on its belt at 8 Hz or more. *Geometry.*
- **SLD-23 Landing [K]:** within 0.25 mm, always from the same side. Seen from 3 m that is TGT-05's 0.005°. *Price:*
  a tighter landing needs a scale along the bar. *Geometry, owner.*
- **SLD-24 Slowest clean speed [K]:** 0.5 mm/s, the full travel in 33 minutes, at 200 microsteps a second or more.
  *Geometry for the steps, owner for the picture.*
- **SLD-25 Fastest speed and noise [K]:** 200 mm/s level (the travel in 5 s) and 120 mm/s on a slope, no louder than NC35, and
  slow moves inaudible at 2 m, as TGT-04. No source gives the noise of these rails, so **this is a bench test before
  the rails are bought for good**. *Price:* quieter guides (polymer sliders) cost play. *Owner.*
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
- **SLD-40 Fingers [P]:** a gap that closes stays at least 25 mm (ISO 13854), also at the rubber stop. The stop itself sits
  where no finger reaches. *Geometry.*
- **SLD-41 Clear above [K]:** moving parts pass at least 3 mm over what lies under them, at every slope. *Geometry.*
- **SLD-50 Cable chain [K]:** room for the chain and its bend, and at least 3 mm beside belt and chain. Bend radius 18 mm.
  *Geometry.*
- **SLD-51 Cables [K]:** the head's network lead (3.6 mm, slim) and supply lead fit in the chain with 10 % to spare.
  An ordinary 5.5 mm network cable does not. *Geometry.*
- **SLD-52 Supply to the head [K]:** at most 0.5 V lost over 3 m at 3 A. *Geometry.*
- **SLD-53 End boxes [K]:** motor with brake in one, Rev B with its plugs in the other, 5 mm to spare. A small network
  switch in the board's box leaves two cables to the outside: one supply, one network. *Geometry; the rest in S6-02.*

### Making and carrying
- **SLD-60 One piece, at most 1500 mm [K].** A joint in the middle would put a step in the rails. *Price:* a bag of
  1.5 m. *Geometry.*
- **SLD-61 Weight [K]:** at most 20 kg without head and camera. *Geometry.*
- **SLD-62 Cost [K]:** at most € 550 in parts. The owner has named no limit. *Geometry, on estimates.*
- **SLD-63 Printing [W]:** on any common printer: no part over 200 mm, no supports, roofs at 45°. What carries the load
  is aluminium and steel, never print. *Geometry in S6-02.*
- **SLD-64 Shops [K]:** sizes a normal shop sells: rail 1200 mm, profile cut to length, 3 m of open belt. The profile's
  price is from Motedis, which is not on the owner's list of shops yet. *Owner.*

## Its own Rev B board

The head's board has no axis free. The slider takes the second assembled Rev B: one driver socket, two home inputs, two
sensor ports, the fan output for the brake and the network. No new board is needed, only two bought modules (24 V booster
and brake switch). The motor's 2.8 A is within the TMC2240's 3 A peak.

## Proposals for the link and the panel (S6-03 decides, with the owner)

Nothing here changes `head-link.md` or `controller.md`.
- **SLD-70 One whole.** The panel sees one device: the head. The slider is the head's follower over the wired network, so
  presets, discovery and "who drives" stay as they are.
- **SLD-71 Arrive together.** The head stores the slider's place in the preset, works out one duration for all axes from the
  slowest, and all start and land together (LNK-31).
- **SLD-72 Stop.** The slider hears the stop message itself (LNK-12), and stops when the head's setpoints cease for
  100 ms. The head stops when the slider is lost while it moves.
- **SLD-73 Messages.** The slider's speed in `/ptz/move`, place at the end of `/ptz/status`, top speed at the end of
  `/ptz/info` (0 = not fitted). A longer move breaks LNK-07 for older heads, so it takes `proto` 2 or a message of its own.
- **SLD-74 A control of its own [W].** All five move at the same time and none gives up its place. Stick x, y, twist and focus fill
  the panel's four analog inputs, so the slider's needs a fifth: free GPIO36, or a second ADC at another address. Claude
  proposes a sprung thumb lever for the left hand, so that letting go means standing still. The panel's form is the owner's.

## Assumed, to settle in S6-02

Outside size of the cable chain, brake length and closing time, power at half voltage, friction, the slim cables, and every price not read
in a shop. They are marked `[A]` in `slider_geom.py`. The head weighs 3.74 kg without camera by its 3D design, not by a scale.

Sources, read 2026-12-30: item (profile 8 80×40), HIWIN (MGN12H), Gates (HTD 3M working pull), StepperOnline (motor and
brake), Analog Devices (TMC2240), igus (E2.10), Motedis (price), ISO 13854 (finger gap).
