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
  With an end box at each side it is 1405 × 148 × 80 mm and 10.4 kg.
- **Carriage.** A printed saddle with a thin steel plate down each side, round the profile on twelve printer wheels, straight on the profile's flat faces: four on
  top, four under, two at each side. No linear rails. Under and side wheels are pressed on by an eccentric nut (the knob).
- **Head plate.** A round printed plate, as wide as the head, hides the carriage. It swings on a hinge at its uphill side.
- **Drive.** Motor with brake in one end box, two toothed belts in the room beside the profile, the board in the other box.
- **Family.** The head's Ø186 mm runs on down to the bar. The panel gives the bar its black band, white line, set-back foot
  with a 45° bevel and 9 mm corners.

| Part | Printed | Bought |
| --- | --- | --- |
| Bar | covers, both end boxes | profile, steel end plates |
| Carriage and head plate | saddle, plate | wheels, steel side plates, pin and axles, M8 screws |
| Drive | belt clamps, tensioners, idler wheel with 21 teeth | motor, brake, belts, STOP button, motor pulley, bearings |
| Cable | clips and guides | cable chain, lead, plugs |
| Supports | feet arms, tripod hinges | steel pins and bolts, foot pads, cords, straps, tripod inserts (in the house) |

The motor pulley stays metal, because its teeth set how evenly a slow move runs. The chain stays bought, because a printed one
rattles. Parts to buy: about € 488, without head, camera, tripods, sand and the Rev B board that is in the house. Profile, wheels,
brake and chain were priced in a shop (€ 143), the rest are estimates.

## How to read a criterion

**[W]** the owner's wish (chat, 2026-12-30). **[P]** physical, a standard or a catalogue. **[K]** chosen by Claude, a knob:
the price of moving it follows. Checks: **geometry** = `slider_geom.py`; `--red` proves that each check can fail. **host** =
host test on plain C++, later. **owner** = a run (gate 3), later.

## Criteria

### What it must do
- **SLD-01 Travel [W].** The head travels 1000 mm between its soft ends, with room for a rubber stop of 10 mm or more past
  them. *Geometry.*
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
  apart. The head on its hinge: SLD-18; on tripods: SLD-19.
  *Price:* narrower feet, less push. *Geometry, owner.*
- **SLD-15 Tipping on two tripods [K]:** at 30° with the head at the low end all weight falls at least 100 mm inside the
  low tripod. *Geometry.*
- **SLD-16 Tripods [K]:** one tripod carries at most 20 kg; the calculation gives 12 kg, so **each tripod must be rated for
  12 kg or more**, sand not counted. The owner's tripods are not known yet. *Geometry.*

### Drive
- **SLD-20 Motor [K]:** at 30° at least 1.5 times the load, as on the head (TLT-14), at the lowest supply of 11 V. A NEMA 23
  motor of 1.26 N·m straight on a 20-tooth pulley (60 mm a turn): no reduction, so it turns slowly and stays quiet. *Price:*
  a smaller motor needs a reduction with a second belt. *Geometry.*
- **SLD-21 Belts [K]:** two of HTD 3M, 6 mm wide; together they work at half their rated pull or less, with tensioners that move both ways
  and lock (PF-24). GT2 is too weak for a slope. One that breaks: SLD-17. *Geometry; the tensioner in S6-02.*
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
- **SLD-31 Slip [K]:** at most 25 mm while the brake closes, from full speed downhill. That allows 0.069 s from power gone to brake closed; 0.06 s is ASSUMED, so
  the bench measures it before the slider goes on a slope. *Geometry, owner.*
- **SLD-32 Position after a restart [K]:** known within 0.5 mm without moving, as the head knows its own (ENC-06). Two AS5600
  sensors on belt wheels of 20 and 21 teeth: together they tell the place over 1260 mm. *Price:* a homing run saves
  € 6, and moves the camera at every start. *Geometry; host for the arithmetic; owner.*
- **SLD-33 Ends [K]:** soft end, 3 mm on a switch on a home input, 8 mm on a rubber stop. A switch lets the motor
  go back only, away from that end. *Geometry, host.*
- **SLD-34 Lost control [K]:** slider and head stop when either loses the other or the panel; the motor holds, and the
  brake closes after a standstill of a set time (a knob, since it clicks). *Host, owner.*

### Hands and cables
- **SLD-40 Fingers [K]:** wheels, belts and stops sit under covers, and motor and weight together never pull more than 150 N. Slits and
  ends: SLD-43. *Geometry.*
- **SLD-41 Clear [K]:** moving parts pass at least 3 mm over the covers, at every slope, and over the floor inside. The axles under the profile pass the
  bolts in its slots by 1 mm: M6 there, not M8. *Geometry.*
- **SLD-50 Cable chain and belt [K]:** fit in the rooms beside the profile with 2 mm to spare. Bend radius 18 mm. *Geometry.*
- **SLD-51 The head's supply [W].** Its lead (2 × 1.5 mm²) runs from the board's box through the chain with 10 % to spare, rises
  in the middle of the carriage through the slit as two thin-wall wires behind each other, runs inside the carriage, crosses at the hinge so it does not stretch when the plate swings, and goes
  clipped round the plate to the socket at the back of the head (GX12-2, 35 mm above its underside). *Geometry, owner.*
- **SLD-52 Voltage at the head [K]:** at most 0.25 V lost over 3 m at 3 A. At the lowest supply that leaves the head
  10.8 V, so a battery is empty for the slider at 11.3 V (POW-06). *Geometry.*
- **SLD-53 End boxes [K]:** motor with brake in one, Rev B with its plugs in the other, 5 mm to spare beside the steel end plate and its bolts. *Geometry.*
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

### When something fails
From two safety looks by a fresh reviewer (2026-12-30), worked in the same day; the changes after the second look have not been looked at again. Each is meant to prevent harm; nothing here has been built or
tried, and someone qualified must check the design before it is used on a slope or among people.
- **SLD-17 A broken belt on a slope [K].** Two belts of 6 mm lie side by side on the one pulley. Each has its own clamp on the carriage and its own
  tensioner, and each alone holds the slope at 1.5 times or more. A switch on each tensioner opens when its belt goes slack; then the
  slider stops, brakes and stays put until it is repaired. The pulley is pinned through the motor shaft. If both belts go, the carriage reaches 2.7 m/s
  (29 J). Steel tabs on the carriage's side plates then hit rubbers on a 12 mm steel plate (S355) at each end of the profile, 8 kN in all. Bolts hold 2 times
  that or more, steel stays 1.5 times under its yield. Washers keep the plate's middle off the profile, or it pries on its bolts. That blow is meant to keep the
  carriage on the bar; it will break the head's printed mount, and then the cord of SLD-44 catches the head. *Geometry, host, owner.*
- **SLD-18 The head on its hinge [K].** Level, a captive screw locks the plate to the carriage at the end away from the hinge. On a slope two
  M8 screws with a knurled nut on both sides of their pivot hold the plate against push and pull, at any angle. Both hold a push of 150 N at the
  lens, three times SLD-14. The nuts stop the plate from dropping on a hand. *Geometry, owner.*
- **SLD-19 Sideways on tripods [K].** At 30°, with the head high, a push of 50 N at the lens (1.52 m up) does not tip it, nor level on two tripods of 1.1 m. **On tripods always 15 kg of sand,**
  low between the legs of one, the high one on a slope. Without the sand it is 31 N, and 37 N when level. The tripods in the calculation are placeholders: put the real ones in before use. Among
  people it also takes a barrier. *Geometry, owner.*
- **SLD-35 One STOP loop [K].** A latching STOP button on the board's box and a thermal switch of 70 °C on the motor sit in series in the slider's own
  12 V. Straight behind them hangs a small relay whose contact breaks the brake coil's own wire; a diode keeps the capacitors of board and booster off the relay.
  So STOP, heat and a pulled plug all close the brake without any firmware and without waiting for capacitors; the head then stops by SLD-72.
  Releasing STOP, or power that comes back, moves nothing and leaves the brake closed until a new command. Firmware releases the brake
  only while driver, sensors and both belts are well, and drops it on a driver fault or when the carriage lags its motor. The motor sits on an aluminium
  angle against the profile, with 5 mm of air to every printed part, since PETG softens at about 70 °C. The 12 V supply itself stays outside the printed boxes. *Geometry for current and heat, host, owner.*
- **SLD-43 The slits [K].** The carriage reaches inside by 2 mm steel plates, through slits of at most 4 mm. At the rubber stop at least 25 mm is left between
  that plate and the end box (ISO 13854, finger). Level, the motor is limited to 40 N, three times what the move needs, and when the carriage
  lags it stops and backs off. *Geometry, host, owner.*
- **SLD-44 Safety cords [K].** Loops of 6 mm accessory cord (EN 564), not steel cord: it stretches, so it can take a blow. One at each tripod, at least 12 times the whole
  weight, from a steel strap under a bolt in the profile. Two at the head, from a steel strap on its own 3/8" bolt to the carriage's steel side plate; they take twice the
  energy of a head that breaks loose in the runaway of SLD-17, and the steel holds 1.5 times their pull then. The camera hangs on a cord of its own to the head's arm. Not covered: the
  head's own printed parts. *Geometry, owner.*

## Head or slider: one board, one firmware

The slider takes the second assembled Rev B: one driver socket, four home inputs (two ends, the role, and both belts in series), two sensor ports, the fan output for the
brake and the network. It needs no new board, only two bought modules (24 V booster and brake switch), a relay and a diode. The motor's 2.8 A is within
the TMC2240's 3 A peak.
- **SLD-75 It knows what it is [W].** The same firmware runs in head and slider. The role is chosen once on the setup page and
  kept over a power loss. *Host.*
- **SLD-76 The wiring confirms it [K].** In the slider a small plug ties home input 3 to ground; input 4 reads the belts, closed to ground while both are tight, so a broken wire counts as a broken belt. When plug and stored role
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

Stiffness and rolling resistance of the wheels, outside size of the cable chain, brake length and closing time, the tripods, strength of latch, props and end-plate bolts, give of rubbers and cords, power at half voltage,
the profile's torsion and corner radius, the leads, weight of the printed parts, the head's 3 A, and every price not read in a shop. They are marked `[A]` in
`slider_geom.py`. The head weighs 3.74 kg without camera by its 3D design, not by a scale.

Sources, read 2026-12-30: [aluxprofiel.nl](https://www.aluxprofiel.nl/aluminium-constructieprofiel-4080-zwart/a3831?m=4259) (profile: 2.342 kg/m, 14.83 cm⁴ flat, € 49.36 with VAT, the page
does not say for which length), [V-Slot Poland](https://vslot-poland.com/en_US/p/Xtreme-Solid-V-Wheel-Kit/7222) (wheel, € 2.71), [OpenBuilds forum](https://openbuilds.com/threads/what-are-the-weight-limits-for-the-dual-v-wheels.481/) (POM wheels, from a search result),
Gates (HTD 3M working pull at 15 mm, taken down to 6 mm), StepperOnline (motor and brake), Analog Devices (TMC2240), [igus](https://www.igus.ca/product/series-E2-10) (E2.10).
