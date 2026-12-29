# Module spec: controller (CBX)

Status: **approved by the owner on 2026-12-29 (PR #60).** The board: `specs/modules/controller-board.md`.
Grows out of the owner's requirements of 2026-12-29 (`docs/briefs/S5-01.md`). It talks to the heads over
`specs/modules/head-link.md` (LNK) and nothing else. Numbers marked *calc* come from `hardware/calc/controller.py`.
Nothing is built, measured or ordered. `[schatting]` marks an estimate.

## What it does

A desk panel with a joystick that drives one head at a time and knows up to eight. It runs on USB-C power and talks to
the heads over Ethernet or WiFi. The presets live in the heads, so two panels and Companion see the same ones.

## What is on the panel

| Control | Number | Function, always the same |
| --- | --- | --- |
| Joystick, 3 axes | 1 | left/right = pan, up/down = tilt, twist = zoom |
| Speed knob | 1 | how fast the head goes with the stick fully over |
| Head keys A to D | 4 | press = this head |
| Head layer key | 1 | swaps A–D for E–H |
| Preset keys 1 to 8 | 8 | short press = go there, hold 2 s = store |
| Preset layer key | 1 | swaps 1–8 for 9–16 |
| STOP | 1 | stops all heads |
| Screen, 77 × 19 mm of picture | 1 | the four head names above their keys; the selected head large; speed; messages |
| Setup knob, turn and press | 1 | the menu, for setup only |
| Place for a focus knob | 1 | a closed place in the top and a free ADC channel; not fitted |

Heads have letters and presets have numbers, so "B, 3" cannot be misread.

## Requirements to criteria

| Owner's requirement (2026-12-29) | Ids |
| --- | --- |
| **Use:** desk panel; USB-C power; wired Ethernet and WiFi | CBX-01, CBX-43; CBX-53 |
| **Form:** family of the head; owner picks from block models first | CBX-01, CBX-02 |
| no visible screws; parts up to 220 × 220 mm; any common printer | CBX-03; CBX-04 |
| **Intuitive:** no manual; one fixed function; menu for setup only | CBX-10, CBX-14 |
| selected head always visible; keys found by touch in the dark | CBX-11; CBX-12 |
| newcomer selects a head and recalls a preset within a minute | CBX-14 |
| **Heads:** found by themselves, by name; IP address by hand | CBX-15, LNK-04, LNK-05; CBX-17, LNK-06 |
| 4 keys, second layer for 8; key belongs to the head's id | CBX-16; CBX-15, LNK-03 |
| lost head shows on its key within 2 s | CBX-13, LNK-21 |
| **Joystick:** 3 axes, twist is zoom; speed knob | CBX-23; CBX-20, CBX-21 |
| sensitivity, dead zone, direction per head; room for focus | CBX-22; CBX-24 |
| **Presets:** 8 lit keys, second layer for 16 | CBX-31, CBX-32 |
| short press recalls, 2 s stores, confirmed on the screen; in the head | CBX-30, CBX-33; LNK-30, LNK-32 |
| key blinks while moving, stays lit on arrival | CBX-31, LNK-31 |
| **Safety:** one key stops all heads | CBX-34, LNK-12 |
| commands repeat, head stops when they cease | CBX-35, LNK-10, LNK-11 |
| centre first after a change of head | CBX-36, LNK-13 |
| **Other:** small screen; dimmable; quiet keys; updates over the network | CBX-41; CBX-50; CBX-51; CBX-52 |
| **Electronics:** custom PCB with as many plug-in modules as possible | CBX-42 |
| an ESP32 board that is easy to buy | CBX-40, CBX-47 |
| **Not in v1:** battery, ESP-NOW, video, tally, other makers' cameras | CBX-60 |

## Acceptance criteria

**host** = host test on plain C++, **netlist** = check on the schematic, **board** = check on the board file or DRC,
**geometry** = the housing's geometry script, **calc** = `hardware/calc/controller.py`, **owner** = a run (gate 3).

### Form

- **CBX-01 Family.** A desk panel that looks like it belongs to the head: a black folded deck in the head's matt PETG,
  a thin white line under its edge, a dark foot set back below it, and only the four head keys in warm white. Sizes:
  "The form" below. *Owner, on the models: picked 2026-12-29.*
- **CBX-02 Form first.** The owner picks the outer form from at least three block models, with joystick, keys and
  screen at true size, before a board or housing is laid out. *Owner.*
- **CBX-03 No screws in sight.** From above and from the front no screw, insert or hole is visible. The joystick and
  modules are fixed from below; screws go in from the underside into heat-set inserts. *Geometry, owner.*
- **CBX-04 Printable.** No part is over 220 × 220 mm on the bed. A shell may be split and joined where that prints
  or builds better (owner, 2026-12-29); a seam in sight follows an edge or the fold. Roofs lean at 45° instead of bridging, and no visible
  face rests on supports. *Geometry; owner's print.*
- **CBX-05 At the back.** USB-C and the Ethernet jack come out at the rear, level and side by side, each in a close opening of
  its own in the flat rear wall, with its face flush with that wall: no shared recess (owner, 2026-12-29). They sit on a small
  board of their own. Numbers: CBX-70 to CBX-73. *Geometry; owner's print.*
- **CBX-06 It stays put.** Full force on the stick (260 gf, joystick's sheet) neither tips nor slides the panel on a
  smooth table. The housing's spec sets weight, feet and stance by calculation. *Calculation in the housing task;
  owner.*

### The form

Picked by the owner on 2026-12-29 (S5-03). `mechanica/controller/panel_geom.py` holds every number and checks them; housing
(S5-06) and board (S5-09) read their positions there. Picture: `mechanica/controller/form.png`. X runs right from the
middle, Y away from the user, Z up from the table; positions are where a control's axis meets the deck, in mm.

- Outside 218 × 128.4 mm; 31.5 mm high in front, 40.7 at the fold, 55.5 at the rear; about 92 with the stick `[schatting]`.
- The key field slopes 6°, the screen side behind the fold 20°. Corners R9, edge 11 mm high, white line 2 mm.
- The foot is set back 8 mm in front and at the sides, 2 mm at the rear. Its front stands straight, with a bevel of 5.0 mm at 45° along
  the bottom, so the panel still seems to float: the largest that fits (owner, 2026-12-29; CBX-78).

| Control | X | Y | On |
| --- | --- | --- | --- |
| Head keys A to D, layer key | −86.5 to −10.3, every 19.05 | 2.6 | field |
| Presets 1 to 4, layer key | the same | −26.4 | field |
| Presets 5 to 8 | −86.5 to −29.35 | −48.0 | field |
| Joystick | 58.0 | −22.0 | field |
| Screen, glass 93.2 × 27 | −48.4 | 37.9 | screen side |
| Speed knob, setup knob, place for focus | 17.5, 36.0, 54.5 | 37.9 | screen side |
| STOP, cap 22 × 22 | 84.0 | 37.9 | screen side |

Preset rows are 21.6 mm apart, because the key module is 21.59 mm deep. The stick is ASSUMED to be a JH-D400X-R4 until
the owner's own is measured (S5-04): a deeper one raises the deck, since 2.9 mm is left for the floor under it.

### Housing

`mechanica/controller/housing_geom.py` checks these; it takes its numbers from `panel_geom.py` and `hardware/controller/board_geom.py`.
The 3D design is written from the same numbers by `mechanica/controller/design_3d.py`.

- **CBX-70 Flush and even.** Each connector's face lies 0 to 0.3 mm behind the outside of the rear wall, with an even gap of 0.2 to
  0.4 mm round it, and both middles are at one height within 0.3 mm. From behind no screw or module shows; a connector's own
  board stays behind the wall, the USB-C one at least 0.2 mm behind the thin part of it. *Geometry; owner's print.*
- **CBX-71 Room for both plugs.** The largest USB-C plug (12.35 × 6.5 mm) and a network plug with its boot (16 mm wide, ASSUMED) go
  in fully side by side: at least 5.0 mm between them, 3.0 mm to the table and 3.0 mm to the deck's edge. *Geometry; owner.*
- **CBX-72 A finger at the clip.** At least 14.0 mm free under the network jack, down to the table, for the finger that presses the plug's clip.
  *Geometry; owner's print.*
- **CBX-73 Walls round the openings.** At least 0.8 mm (two printed lines) round the USB-C socket, thinned from the inside only and under a 45°
  roof; the full 2.4 mm elsewhere, at least 3.0 mm wide between both openings. *Geometry.*
- **CBX-74 Front keys clear of the wall.** At least 0.5 mm, as printed, between the front key modules and the foot's wall. The wall is thinner there from
  the inside, never under 2.0 mm. *Geometry; owner's print.*
- **CBX-75 Keys do not sag.** The middle of each front key is at most 5.0 mm, of any key at most 20.0 mm, from a support or screw post under the board.
  Supports end 0.2 mm under the board and touch no solder joint. *Geometry, layout.*
- **CBX-76 Fastened from below.** A post under each of the eight board holes and under the rear board's fourth corner, clear of every pin by 0.5 mm. Every screw
  goes in from the underside; the leads to the main board are clamped on the rear board, so a pull does not reach the solder.
  *Geometry; the 3D design.*
- **CBX-77 Nothing overlaps.** The 3D design holds both boards with every module, plug and lead at its place in `board_geom.py`, and its
  overlap check between all parts finds nothing. *The 3D design's own check.*
- **CBX-78 The bevel at the foot's front.** As large as fits: between the inside of its 2.4 mm wall and the main board's lower edge at least 1.0 mm, and
  the front keys' leads at least 0.5 mm; at least 0.8 mm of flat underside left between the bevel and the front screw's hole. *Geometry.*

### Use and heads

- **CBX-10 One function per control.** The table above is complete: no key does something else in another mode, and no
  daily action needs the menu. Holding the setup knob for 1 s opens the menu; a short press or a turn does nothing
  before that. Stick, keys and STOP keep working while it is open. *Host.*
- **CBX-11 Which head.** The selected head's key is bright, all others are dim or off, and its full name stands large
  on the screen, always, also over a message. *Host for the state; owner for how it looks.*
- **CBX-12 By touch.** Key A and key 1 carry a raised dot, both layer keys a raised bar. The two groups and STOP are
  apart by at least half a key pitch (9.5 mm), and STOP has its own, larger cap. The owner names five keys in the dark
  without an error. *Geometry; owner.*
- **CBX-13 Lost head.** A head without status for 1.5 s is shown as lost on its key (slow red blink) and by a cross at
  its name on the screen, within 2 s after its last message. When it returns, the key returns by itself; the stick
  must pass its centre first (CBX-36). *Host, calc (1.6 s).*
- **CBX-14 Newcomer.** Somebody who never saw the panel, told only "select camera B and go to position 3", does it
  within one minute without help. *Owner, with two people.*
- **CBX-15 Found by themselves.** The panel looks for heads all the time (LNK-04). A new one takes the first free key
  and keeps it, because the key holds the head's id: a new IP address changes nothing. A head that is off keeps its
  key. In the menu the owner moves, removes and renames heads. *Host.*
- **CBX-16 Eight heads.** The layer key swaps A–D for E–H; it lights up on the second layer and the names above the
  keys change with it. Swapping the layer does not change the selected head. *Host.*
- **CBX-17 By hand.** In the menu the owner sets an IP address; the panel asks that address for its id and treats it
  as any other head. *Host.*

### Joystick

- **CBX-20 Speed knob.** The knob sets the speed at full stick, on a logarithmic scale from 1/120 of the head's top
  speed to all of it: 0.5 to 60°/s for a head as in TGT-03. The screen shows it in °/s. At the lowest setting one step
  of the stick's reading is at most 1/20 of 0.08°/s. *Host, calc.*
- **CBX-21 Slow stays usable.** At the lowest setting 0.08°/s (TGT-02) lies at least 10 % of the travel past the dead
  zone; by calculation at 20 % of the travel. Speed rises from zero at the edge of the dead zone, without a jump.
  *Host, calc.*
- **CBX-22 Per head.** Sensitivity (a factor on the speed and the shape of the curve), dead zone and direction per
  axis are kept in the panel per head id, over a power loss. Dead zone: 5 % at first, set between 2 and 20 %; the
  stick returns to within 1.5 % (joystick's sheet). *Host.*
- **CBX-23 Zoom.** Twisting right zooms in; the same knob scales it. An axis the head reports as not fitted (LNK-23)
  is not sent and is not shown. *Host.*
- **CBX-24 Room for focus.** The top has a closed place for a second knob and the fourth ADC channel goes to a
  connector. Firmware sends zero for focus in version 1. *Netlist, geometry.*
- **CBX-25 A broken stick is a stick at rest.** A resistor at both ends of each axis (560 Ω for 10 kΩ) keeps a healthy
  reading between 5 and 95 % of the supply, and 1 MΩ pulls an open wiper to ground. A reading under 3 % or over 97 %,
  or an ADC that does not answer, makes the panel send zero once and then nothing, and say so on the screen. The head
  stops by itself (LNK-11). *Host, netlist, calc.*
- **CBX-26 Calibration.** The menu learns centre and end of each axis. At switch-on a stick that is out of its centre
  is treated by CBX-36, never taken as the new centre. *Host.*

### Presets

- **CBX-30 Short and long.** Letting go within 1 s recalls. Between 1 and 2 s nothing happens, so a store that is
  broken off never moves the head. At 2 s it stores, without waiting for the release; the screen counts down from 0.5
  s. *Host.*
- **CBX-31 Lights.** Off = empty, dim = filled, blinking = the head is on its way there, bright = the head stands
  there. All of it follows the head's status, never the key press, so a second panel shows the same. *Host.*
- **CBX-32 Sixteen.** The layer key swaps 1–8 for 9–16, lights up on the second layer, and the screen shows the
  numbers. Selecting a head returns to 1–8. *Host.*
- **CBX-33 Confirmed.** "Stored" with the number appears only after the head's answer (LNK-32). Without an answer in 1
  s, or with a refusal, the screen says it was not stored and why. *Host.*

### Safety

- **CBX-34 STOP.** On the press, not the release, the panel sends stop to every head it knows, on both layers, and as
  a broadcast, the first within 50 ms. It repeats every 40 ms per head until that head reports `stopped`, for 2 s at
  most, and then names each head that did not answer. STOP works in the menu, and with a dead key expander or screen:
  it has its own pin and nothing in its path waits for a bus. *Host, netlist; owner with two heads.* It is a
  convenience, not a certified emergency stop: a head without network does not hear it, but its joystick movement ends
  by LNK-11.
- **CBX-35 Repeats.** While the stick is out of its centre the move goes out every 40 ms with a lifetime of 250 ms, to
  the selected head only. In the centre three zeros, then silence. *Host.*
- **CBX-36 Centre first.** After a change of head, STOP, a recall, a refusal, a lost head that returns and at
  switch-on, the panel sends no movement until all three axes were in their dead zone together for 100 ms. On a change
  of head the old head gets zeros first. The screen says "let go of the stick" when that is what it waits for. *Host.*
- **CBX-37 A panel that hangs.** A watchdog restarts the panel within 2 s. It never sends from a separate task that
  could go on repeating an old stick position: reading and sending are one step. *Host for the step; owner for the
  restart.*
- **CBX-38 Somebody else drives.** The screen shows who drives the selected head (LNK-40). The panel does not fight
  for it: refused is refused until the stick passed its centre. *Host.*

### Electronics

- **CBX-40 Pins.** Every signal is on a GPIO that is on the board's header, is no strapping pin (but GPIO5, held at its safe level) and is not used on the
  board itself, as in the pin budget below. *Netlist, calc.*
- **CBX-41 Screen.** The picture is as wide as four keys (77 mm against 4 × 19.05), so each name stands above its key:
  the first 8 characters, at least 3 mm high. The screen has its own I2C bus, because a full picture takes 184 ms at
  400 kHz. Drawing never delays a move command. *Calc; host for the layout; owner for reading it at 60 cm.*
- **CBX-42 Plug-in modules.** The ESP32 board, ADC, screen, joystick and each key socket are modules on headers or
  plugs, replaceable without desoldering a small part. The board carries only what joins them. All SMD on the top
  side; pin 1, polarity and voltage on the silkscreen. *Netlist, board.*
- **CBX-43 Power.** One USB-C plug feeds everything, at most 900 mA at 5 V; by calculation 822 mA with the key lights
  capped at 130 mA. The ESP32 board has its own regulator; the board has one for screen, lights and stick, and one for
  the network. The first power-up is current-limited. *Calc; owner measures.*
- **CBX-44 Cost of the board.** One JLC order of five boards costs at most **€100**, shipping and tax included, as
  COST-01 (owner, 2026-12-29). *Calc.*
- **CBX-45 Cost of one controller.** The estimate below is updated with the real prices before anything is bought.
  *Calc.*
- **CBX-46 Levels.** Everything runs at 3.3 V, the key lights too, so no level shifter. A key's diode is in series
  with its switch: the low level (about 0.5 V through the expander's own 100 kΩ pull-up `[schatting]`) stays under the
  0.66 V the expander asks (0.2 × VDD). No stronger pull-up is added. *Netlist; owner measures on the bench.*
- **CBX-47 Easy to buy.** Every part a maker needs is in stock at an EU shop on the day the board is ordered, and
  joystick, keys, screen, knobs and ESP32 board each have an alternative. *The table below, read again at the order
  gate.*

### Other

- **CBX-50 Dimmable.** One setting in the menu dims keys and screen together, from full to a level that does not light
  the desk in a dark hall. A lost head and a fault stay visible at the lowest level. *Host; owner in the dark.*
- **CBX-51 Quiet.** Silent linear switches; the setup knob clicks, the speed knob does not. In a quiet room nobody at
  2 m hears a key (as TGT-04). *Owner.*
- **CBX-52 Updates.** New firmware goes in over the network, through a page of the panel itself. An update that does
  not start properly falls back to the version before it. USB always works as the way back. *Owner.*
- **CBX-53 Network.** With an Ethernet link the panel uses Ethernet, otherwise WiFi. It changes over within 5 s
  without a restart, and heads keep their keys. *Host for the choice; owner for the 5 s.*
- **CBX-54 Setup is behind the menu.** The page for WiFi, names and updates is only served while "Setup" is open on
  the panel. Without a network the panel opens its own access point then, with a password that it shows on the screen.
  The WiFi password is never shown or sent back. *Host; owner.*
- **CBX-60 Not in version 1:** battery, ESP-NOW, video, tally, and cameras of other makers. Nothing is reserved for
  them. *Review.*

## Pin budget

**ESP32-WROOM-32 devkit with 30 pins** (4 MB flash; "DOIT" layout), an ordinary board that many shops sell and of which the owner has about
three (chat, 2026-12-29). It has no Ethernet, so the W5500 is a module of its own, as on Rev B.

| Signal | GPIO | Why there |
| --- | --- | --- |
| `SPEED_ADC` speed knob | 35 | ADC1, which works beside WiFi |
| `STOP_N` STOP key | 32 | own pin (CBX-34) |
| `KEY_INT_N` from the expander | 25 | |
| `SDA_IO`, `SCL_IO` ADC 0x48 and expander 0x20–0x27 | 21, 22 | |
| `ENC_A`, `ENC_B`, `ENC_SW_N` setup knob | 27, 26, 39 | 39 is an input only; the board has a pull-up |
| `SDA_OLED`, `SCL_OLED` screen 0x3C | 16, 17 | second I2C controller |
| `LED_DATA` 15 key lights in one chain | 13 | |
| `STICK_SW_N` button in the stick | 14 | connected, no function in version 1 |
| `PERIPH_RST_N` reset of screen and expander | 33 | the screen's fifth pin, found in S5-05 |
| `ETH_SCK`, `ETH_MISO`, `ETH_MOSI`, `ETH_CS_N` network | 18, 19, 23, 5 | the ESP32's own SPI pins |
| `ETH_INT_N`, `ETH_RST_N` network | 34, 4 | 34 is an input only; the module pulls it up |

19 of the 20 clean pins are used, 36 is free; pads and nets are in `specs/modules/controller-board.md`. Not used: 0, 2, 12, 15 (strapping, and 2
is the board's own light), 1 and 3 (USB serial), 6 to 11 (flash). GPIO5 is a strapping pin that must be high at the start, and the
network module holds it high. The 14 other keys sit on the expander, which has exactly 14 inputs: Microchip's
datasheet makes GPA7 and GPB7 outputs only. Stick X, Y, twist and the focus place are the four channels of the
ADS1115. As for Rev B: a first layout may swap pins.

The flash holds two versions of the firmware of at most about 1.9 MB each (CBX-52) `[schatting]`; the firmware's size is watched in S5-07.

**Fallback:** the same board under another name, for example BerryBase NMCU-ESP32 (€6.80); first check that it has 30 pins in
this order. Overturned: the Waveshare ESP32-S3-ETH of S5-05 and the ESP32-S3-DevKitC-1U, both hard to get.

## Parts for one controller

Prices include VAT unless noted; read on the shop's own page on 2026-12-29.

| Part | Number | Shop | Each | Stock | Alternative, same day |
| --- | --- | --- | --- | --- | --- |
| ESP32-WROOM-32 devkit, 30 pins | 1 | TinyTronics 001443 | €9.00 | 1000+ | the fallback above; the owner has three |
| W5500 network module, WIZ850io kind | 1 | TinyTronics 001759 | €9.00 | 50+ | WIZnet's own WIZ850io, as on Rev B |
| USB-C breakout with 5.1 kΩ on both CC pins, Pololu 3411 | 1 | exp-tech.de | €3.27 `[search listing]` | 6 `[search listing]` | none found whose socket also sticks out 1 mm; Adafruit 4090 (0.2 mm) was at 0 |
| USB-A to angled micro-USB lead, to cut | 1 | BerryBase MicoUSB90blk | €1.60 | 98 | any angled micro-USB lead with data wires |
| Joystick JH-D400X-R4, 3 × 10 kΩ and button | 1 | plexishop.it | €29.30 | 2, more in 4 to 7 days | APEM HF-33S10, Hall sensor, Mouser, €211.09 without VAT, 6 |
| OLED 3.12", 256 × 64, white, SSD1362, I2C, 100 × 30 mm | 1 | TinyTronics 005279 | €16.50 | 50+ | OLED 2.08", 256 × 64, SH1122, 004964, €12.50, 50+ (narrower than four keys) |
| Adafruit NeoKey socket breakout 4978, light and hot-swap socket | 15 | BerryBase ADA4978 | €2.30 | 100+ | NeoTrellis 4 × 4 with silicone keys, ADA3954 €12.50 (40) and ADA1611 €5.45 (29) |
| Switch Gateron Oil King Pink Silent, linear, 45 gf | 15 | inputgear.nl | €0.69 | in stock | Outemu Honey Peach V3 Silent, €0.38, in stock |
| Keycaps, printed, white and black | 15 | own print | in the filament | | none needed |
| ADS1115 module, 16 bit, 4 channels | 1 | BerryBase | €5.60 | 86 | Adafruit ADS1015, ADA1083, €10.90, 52 (12 bit) |
| Key expander, a chip on our board | 1 | JLC C47023, MCP23017-E/SO | in the board order | 4031 | Waveshare module, BerryBase BO-MCP23017, €7.90, 44; its pads are not known |
| Rotary encoder EC11, 20 mm | 1 | TinyTronics 000469 | €0.75 | 500+ | DFRobot Fermion EC11, 006241, €3.50, 20+ |
| Potentiometer 10 kΩ linear, RK097N | 1 | TinyTronics 002370 | €0.80 | 200+ | BerryBase R9011-1-10K, €0.80, 100+ |
| Knob 15 × 17 mm, black, 6 mm knurled | 2 | TinyTronics 000124 | €0.75 | 200+ | own print |
| USB-C supply 5 V 2 A | 1 | BerryBase 8012843 | €5.90 | 61 | 5 V 3 A, 45040, €11.90, 42 |
| Headers and plugs with cable, listed in `controller-board.md` | | TinyTronics | €15.30 together | in stock | JST-PH |
| Filament, inserts, screws, feet | | | €9 `[schatting]` | | |

**The owner already has a joystick** with three axes, bought on AliExpress for about €10 (chat, 2026-12-29). That one goes
in his panel. Its type is not known, so until he measures it (panel hole, screw holes, depth, resistance, how far it
returns to its centre) the sizes and the 1.5 % here are ASSUMED from the JH-D400X-R4, the one to buy for anybody else.
Of that one a single shop had two pieces. Its sheet (2020-06-15): panel hole Ø41, four holes at 32.5 × 32.5 mm, 33.5 mm
deep below the panel, 300 000 movements. Adafruit's strip of four such sockets (NeoKey 1x4) was sold out at both
shops read, hence single sockets.

## Cost

`python3 hardware/calc/controller.py` prints the sums; order fees and rates come from `hardware/calc/cost.py`.

| What | Low | High |
| --- | --- | --- |
| JLC order, five main boards of which two assembled, and five bare rear boards | €55 | €78 |
| the same with all five assembled | €67 | €89 |
| One controller: parts €152.37 and postage from four shops | €172 | €187 |
| The first controller with the whole board order | €228 | €265 |
| The owner's own, with the joystick and an ESP32 board from the house: parts €114.07 and postage | €134 | €149 |
| the same with the whole board order | €189 | €227 |

The order is counted from the schematic's own parts list (`hardware/controller/bom.csv`, S5-05): 12 lines, one of them Extended.
The bare board is 128 × 94 mm (trial layout, S5-09); JLC's quote page gave €9.80 to €11.20 for five on 2026-12-29. Five bare rear boards of
52 × 34 mm are $2 to $7 `[schatting]`, as for Rev B in `hardware/calc/cost.py`. All postage is `[schatting]`. The most expensive parts are the 15 key
sockets (€34.50) and the joystick (€29.30). Sockets, lights and diodes straight on our own board would
save €39 of modules and headers per panel and add €12 to the order, by calculation. They would sit on the underside and be
no modules, so the board keeps the modules (`DECISIONS.md`, 2026-12-29).

## Open, and where it goes

- The owner's joystick measured: sizes, resistance, sweep and return to centre (CBX-06, CBX-22, CBX-25) → S5-04
- The row of pads of the ADS1115 module against its photo, on the bench → S5-04
- Whether link-local addressing works in the chosen firmware stack beside DHCP (LNK-05) → S5-04
- The low level of a key through its diode at 3.3 V (CBX-46), and whether the lights run cleanly at 3.3 V → S5-04
- The supply the OLED really takes with all pixels on → S5-04
