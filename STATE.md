# CMGRIP — State

_Last updated: 2026-12-30 (S6-01)_

This file is the handoff: where we are, what is next, what waits. It is not a log.

## Current focus
**The head is being printed.** The whole is CMGRIP, the camera motion system of the Colourmotion brand; the devices are
CMGRIP Head, CMGRIP Panel (`controller` in folders and specs) and CMGRIP Slider. Names: `PROJECT.md`.

**Head v2** went straight from its fixed inputs to **a whole head in 3D Builds**, instead of the bare drive per axis
that `specs/modules/head-v2.md` planned. The 3D design lives there, not in this repository.
- Printed, 14 of 25 (the owner's print list, 2026-12-30): housing, cover, deck, turntable, large pulley, lower pulley,
  motor plate, tilt disc, tensioner, tension cam, stop block, cable clamp, sensor carriage, tilt pulley.
- Still to print: hollow shaft, tilt shaft, sole, tilt arm, back cover, thrust ring, sensor pulley, sensor bridge, shim,
  magnet cap. The cable guide needs a new design first.
- Measured by the owner: the network port and plug fit the housing; the 6807 seat at 47.4 mm fits by hand; the 280 mm
  belt fits the large pulley; the camera clamp fits its recess.
- The second base gets the 30 mm fan the first one lacks.

**The first design** of base, pan, tilt and rig is out of `main`, under the git tag `head-v1`. Its ratios and
calculations are kept (`specs/modules/head-v2.md`), its review findings are rules (`specs/modules/pitfalls.md`).

**Board Rev B is in** (ordered 2026-11-30, RB-03); no bring-up result is recorded. Step 0.2 of
`tests/hardware/bringup-rev-b.md` checks the real boards before any power. Rev A is under the git tag `rev-a`.
There is no firmware yet.

**The panel waits for the head.** Specs `specs/modules/controller.md` and `head-link.md` (PR #60); outer form
218 × 128 mm (`mechanica/controller/panel_geom.py`); schematics and a trial layout in `hardware/controller/`, never to
be ordered; the 3D design holds both boards (S5-11). The final layout (S5-10) waits for the bench test (S5-04).

**The slider has a spec and three forms** (S6-01): `specs/modules/slider.md`, checked by `mechanica/slider/slider_geom.py`;
block models in 3D Builds, link in the spec. Claude advises form C. It waits for the owner's pick, then for the head.

The research phase goes on beside it (`docs/research/README.md`): R-T1 and R-T2 can still overturn part choices
(the sensor, the belt ratio).

**How work is handed out** (S0-03): ask the director "waar zijn we?" and it proposes the next task as a brief with a
model; on a yes that task runs in its own session (`CLAUDE.md`, "The director and its briefs").

## Next
1. Finish printing, assemble pan and tilt (S1-42, S1-43).
2. Board bring-up (RB-04), section by section; hand parts in `hardware/sourcing/owner_bom.md`.
3. The first firmware: its spec (FW-01), four axes of step pulses on the ESP32-S3, `firmware/include/pins.h` as given.
4. The drive test (R-T1, R-T2) on the assembled head.
5. The zoom motor.
6. The panel, then the slider (S6-02).

## Waiting for a run on hardware (gate 3, owner)
- Rev B bring-up: `tests/hardware/bringup-rev-b.md`.
- `tests/hardware/measure-sheet.md`: the sizes no catalogue fixes, still empty in `mechanica/standard_parts.py`.

## Blocked
- none

## Owner decisions open
- The slider's outer form: A, B or C (`specs/modules/slider.md`); its budget; whether Motedis is an accepted shop; what the
  owner's tripods carry (12 to 15 kg each is needed).
- Tilt: what carries the camera in position L, if head v2 keeps it; proposed, not designed: an Arca rail of 118 mm or IDEA-06's cradle.
- Confirm the phase of IDEA-06 (a machined cradle): after a loaded print.
- The remaining **[OPEN]** lines in `specs/PRD.md`.
- Which W5500 module to buy: two are named, with what differs.
- Confirm owned: lab supply to 17 V with a current limit, 1/4" camera bolt, ball-end hex key. Which 14-140 mm: 265 g or 460 g.
- The repository is public without a licence, so all rights stay reserved until one is added.
- Belts: only TinyTronics and 123-3D could be read on their own pages (2026-12-10). Reichelt and Amazon did not load, Kiwi sells none, 3DJake was unclear, AliExpress only in search listings. A length from those joins `standard_parts.GT2_6` when its product page is read (the owner can send the link).
