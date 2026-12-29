# Module spec: controller board (CBB)

Status: **circuit approved with PR #61 (S5-05, 2026-12-29). "The board" (CBB-17 to CBB-26) and STOP's own plug are new in S5-09;
gate 1 for them is the owner's approval of its PR. The layout is a trial and is never ordered.**
Grows out of CBX-24, 25, 34, 40, 42, 43, 44, 46 and 47 in `specs/modules/controller.md`. Nets and references here are the
contract that `hardware/controller/check_controller.py` checks; the board is checked by `board_geom.py` and `check_layout.py` beside it.
Nothing is built or measured.

## What it does

A carrier board that joins the panel's modules: the ESP32 board, an ADC module, fifteen key modules, the screen, the
stick and two knobs. The only chip on it is the key expander. STOP lies out of the board's plane and hangs on a cable.

## Criteria

| Id | From | What must hold | Check |
| --- | --- | --- | --- |
| CBB-01 | CBX-40 | Each of the 13 signals sits on the pad of its GPIO in A101; all other GPIO pads, `3V3_EN` and `RUN` are open; all eight ground pads are on `GND` | netlist, calc |
| CBB-02 | CBX-43 | D101 (SS34) from `VBUS` to `VSYS`; with the supply at 4.75 V and 0.25 Ω of cable the converter still gets its 4.0 V | netlist, calc |
| CBB-03 | CBX-25 | Pan, tilt and zoom each have 560 Ω at both ends, 1 MΩ from wiper to ground and their own plug; an open wiper falls below 3 % within one repeat of the move command (40 ms) | netlist, calc |
| CBB-04 | CBX-24 | The fourth ADC channel has the same circuit and its own plug, for a focus knob | netlist |
| CBB-05 | CBX-34 | STOP goes from its key over its own plug J301 to its own GPIO with its own pull-up, and touches nothing else but a test point | netlist |
| CBB-06 | CBX-46 | The 14 other keys sit on the expander's 14 inputs, cathode to ground, with no pull-up on the board; GPA7 and GPB7 stay open | netlist |
| CBB-07 | CBX-46 | The 15 lights form one chain with 330 Ω at its start, on 3.3 V as delivered; JP301 can move them to `VSYS` | netlist |
| CBB-08 | CBX-41 | The screen has its own bus and its own plug, in the order of its pins | netlist |
| CBB-09 | CBX-20 | The speed knob gives at most 3.05 V, which the ESP32 can still read; an open wiper reads as slowest | netlist, calc |
| CBB-10 | CBX-40 | The setup knob has a pull-up on each of its three signals | netlist |
| CBB-11 | CBX-34 | Expander and screen are held in reset until the firmware lets them go, and the firmware can reset them again | netlist |
| CBB-12 | CBX-43 | Test points on every supply, both buses, STOP, reset and the light data | netlist |
| CBB-13 | CBX-42 | Every module is on a socket or a plug; every other part is SMD, has an LCSC number and is fitted by JLC | netlist (footprint and LCSC fields) |
| CBB-14 | CBX-42 | ERC through `kicad-cli` gives no errors and no warnings | ERC |
| CBB-15 | CBX-44 | Five boards of which two assembled cost at most €100, from the schematic's own parts list; at most one Extended line | calc |
| CBB-16 | CBX-47 | Every part below is in stock at JLC or at an EU shop on the day the board is ordered | table below, read again at the order gate |

## The modules

**A101: Waveshare ESP32-S3-ETH** (drawing and pin chart on docs.waveshare.com/ESP32-S3-ETH, schematic of 2024-12-21; the three
agree pin by pin, read 2026-12-29). 72.80 × 21.00 mm; two rows of 20, 2.54 mm pitch, 17.78 mm apart; pads 1 and 40 lie
19.87 mm from the USB end. Pad numbers are Waveshare's. Seen from the face with the Ethernet jack, USB end up,
pad 1 is top left and pad 40 top right; seen from the face with USB-C, as it lies in the panel, the other way round.

| Pad | Name | Net | Pad | Name | Net |
| --- | --- | --- | --- | --- | --- |
| 1 | GPIO20 | open | 40 | VBUS | `VBUS` |
| 2 | GPIO19 | open | 39 | VSYS | `VSYS` |
| 3 | GND | `GND` | 38 | GND | `GND` |
| 4 | GPIO48 | `STICK_SW_N` | 37 | 3V3_EN | open |
| 5 | GPIO47 | `LED_DATA` | 36 | 3V3 | `+3V3` |
| 6 | GPIO46 | open | 35 | GPIO21 | open |
| 7 | GPIO45 | open | 34 | GPIO17 | `SDA_IO` |
| 8 | GND | `GND` | 33 | GND | `GND` |
| 9 | GPIO42 | `SCL_OLED` | 32 | GPIO16 | `KEY_INT_N` |
| 10 | GPIO41 | `SDA_OLED` | 31 | GPIO18 | `SCL_IO` |
| 11 | GPIO40 | `ENC_SW_N` | 30 | RUN | open |
| 12 | GPIO39 | `ENC_B` | 29 | GPIO15 | `STOP_N` |
| 13 | GND | `GND` | 28 | GND | `GND` |
| 14 | GPIO38 | `ENC_A` | 27 | GPIO3 | open |
| 15 | GPIO37 | open | 26 | GPIO2 | `PERIPH_RST_N` |
| 16 | GPIO36 | open | 25 | GPIO1 | `SPEED_ADC` |
| 17 | GPIO35 | open | 24 | GPIO0 | open |
| 18 | GND | `GND` | 23 | GND | `GND` |
| 19 | GPIO34 | open | 22 | GPIO44 | open |
| 20 | GPIO33 | open | 21 | GPIO43 | open |

The GPIO of each net has one source, `PINS` in `hardware/calc/controller.py`; schematic and check both read it.
- **USB-C faces up, the jack hangs down** behind the carrier's rear edge (S5-09). The other way round, as S5-05 had it, does not fit: on
  ordinary sockets the jack would reach the top of the deck, and the bodies of both knobs hang 8 to 9 mm deep there. So the board is seen
  from its USB-C face, pad 40 at the top left, and its male headers are soldered on the side of the jack.
- The module pulls GPIO47 and GPIO48 up with 10 kΩ and has 15 pF on GPIO39, all for its camera plug (schematic: R54, R55,
  C52). Harmless here: the light data idles high until the firmware starts, and the stick's button needs no pull-up.
- Its supply: USB, a diode drawn as 1N4148, `VSYS`, a JW5060 converter (4 V minimum input and 3 A, listing of LCSC C371420), 3.29 V
  by its divider of 56 kΩ and 18 kΩ. D101 lies beside that diode. An SS34 (0.55 V at most, at 3 A) instead of the B5819W (0.6 V
  at 1 A): with a low supply and a long cable the B5819W leaves 3.98 V, the SS34 4.03 V.

**A201: ADS1115 module** (BerryBase ADS1115, product photo and page, 2026-12-29). One row of 10, 2.54 mm pitch, about 28.3 × 18 mm.
Adafruit's 1083 prints the same names; compare the row before plugging another make.

| Pad | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Name | VDD | GND | SCL | SDA | ADDR | ALRT | A0 | A1 | A2 | A3 |
| Net | `+3V3` | `GND` | `SCL_IO` | `SDA_IO` | `GND` | open | `PAN_W` | `TILT_W` | `ZOOM_W` | `FOCUS_W` |

ADDR to ground is address 0x48 (TI SBAS444E). The ADC measures against its own reference and not against the 3.3 V, so the
stick's centre moves with the supply: 1 % of supply is 1 % of the travel to one side. The dead zone of 5 % holds the
stick's own 1.5 % and that.

**STOP and A302 to A315: Adafruit NeoKey socket breakout 4978** (Adafruit's board file in Adafruit-NeoKey-Breakout-PCB, read 2026-12-29).
19.05 × 21.59 mm, corners R2.5; two rows of 5, 2.54 mm pitch, 17.78 mm apart, the switch in the middle between them. Seen from the
key's side with the light below the switch, pads 1 to 5 are the lower row from right to left, 6 to 10 the upper row, also from right to left.

| Pad | Name | Net |
| --- | --- | --- |
| 1, 6 | VDD, only the light's | `LED_V` |
| 2, 7 | GND | `GND` |
| 3 | light data in | `LED_Dn` |
| 8 | light data out | `LED_Dn+1`; open on A315 |
| 4, 9 | switch | the key's net |
| 5, 10 | cathode of the diode behind the switch | `GND` |

| Ref | Key | Net | On |
| --- | --- | --- | --- |
| on J301 | STOP | `STOP_N` | GPIO15 |
| A302 to A305 | heads A to D | `KEY_A` to `KEY_D` | GPA4, 3, 2, 1 |
| A306 | head layer | `KEY_HEADS` | GPA0 |
| A307, A308 | presets 1, 2 | `KEY_1`, `KEY_2` | GPA6, GPA5 |
| A309 to A314 | presets 3 to 8 | `KEY_3` to `KEY_8` | GPB2, 5, 0, 1, 3, 4 |
| A315 | preset layer | `KEY_PRESETS` | GPB6 |

On the board the key modules stand turned half round, so the light lies at the far side of the cap, where `form.png` has the bar.

**STOP's own module hangs on J301,** six wires: 1 to 5 to pads 1 to 5 of the module (`LED_V`, `GND`, `LED_D1`, `STOP_N`, `GND`), 6 to its pad 8
(`LED_D2`). STOP is first in the chain of lights, so no other light can take its light away. A loose J301 darkens every key, so it is
noticed; STOP does not work then. A layout may change the order of the
others and which expander input they use; this table changes with it.

**The screen, on J401** (TinyTronics 005279, ZJY312I0500WG11, product photos and page, 2026-12-29): five pins, GND VCC SCL SDA RES;
3.0 to 3.5 V; 10 kΩ pull-ups on board; address 0x3C. `RES` was not in the pin budget of S5-01.

## The chip

**U301: MCP23017-E/SO** (Microchip DS20001952D, table 2-1), SOIC-28 wide, address 0x20.

| Pin | Name | Net | Pin | Name | Net |
| --- | --- | --- | --- | --- | --- |
| 1 to 6 | GPB0 to GPB5 | `KEY_5`, `KEY_6`, `KEY_3`, `KEY_7`, `KEY_8`, `KEY_4` | 21 | GPA0 | `KEY_HEADS` |
| 7 | GPB6 | `KEY_PRESETS` | 22 to 25 | GPA1 to GPA4 | `KEY_D`, `KEY_C`, `KEY_B`, `KEY_A` |
| 8 | GPB7, output only | open | 26, 27 | GPA5, GPA6 | `KEY_2`, `KEY_1` |
| 9, 10 | VDD, VSS | `+3V3`, `GND` | 28 | GPA7, output only | open |
| 11, 14 | NC | open | 15, 16, 17 | A0, A1, A2 | `GND` |
| 12, 13 | SCL, SDA | `SCL_IO`, `SDA_IO` | 18 | RESET | `PERIPH_RST_N` |
| 19 | INTB | open | 20 | INTA | `KEY_INT_N` |

The order follows the layout (S5-09): each input lies on the side of its key.

For the firmware: join both interrupts on INTA (`IOCON.MIRROR`), switch the inputs' own pull-ups on, make GPA7 and GPB7 outputs.

## Nets by circuit

- **Supply:** `VBUS` → D101 (cathode on `VSYS`) → `VSYS`. `+3V3` comes from A101 pad 36. C101, C102 on `+3V3`.
- **Reset:** R101 pulls `PERIPH_RST_N` down, so expander and screen wait for the firmware.
- **Bus of ADC and expander:** R102 `SDA_IO`, R103 `SCL_IO` to `+3V3`; with the module's own 10 kΩ together 3.2 kΩ.
- **Stick channel** `<AXIS>` = `PAN`, `TILT`, `ZOOM`, `FOCUS` for n = 1 to 4: R2n1 `+3V3`–`<AXIS>_H`; R2n2 `<AXIS>_L`–`GND`;
  R2n3 `<AXIS>_W`–`GND`; C2n1 `<AXIS>_W`–`GND`; J20n pin 1 `<AXIS>_H`, 2 `<AXIS>_W`, 3 `<AXIS>_L`. A stick whose pots share
  one supply and one ground wire works too: those two wires then go to one of the plugs, and the ends stay between 5 and 95 %.
- **Stick's button:** J205 pin 1 `STICK_SW_N`, 2 `GND`.
- **STOP:** R301 `STOP_N`–`+3V3`. Low is about 0.6 V over the diode at 0.3 mA; the ESP32 asks for less than 0.82 V (0.25 × VDD).
- **Lights:** R302 `LED_DATA`–`LED_D1`, which goes to J301; JP301 pad 1 `+3V3`, 2 `LED_V`, 3 `VSYS`, pads 1 and 2 closed as delivered; C302 on `LED_V`.
- **Screen:** J401 1 `GND`, 2 `+3V3`, 3 `SCL_OLED`, 4 `SDA_OLED`, 5 `PERIPH_RST_N`; R401 `SDA_OLED`, R402 `SCL_OLED` to `+3V3`; C401, C402 on `+3V3`.
- **Setup knob:** J402 1 `ENC_A`, 2 `GND`, 3 `ENC_B`, 4 `ENC_SW_N`; R403, R404, R405 to `+3V3` in that order. The second pin of its switch
  goes to its middle pin, at the knob.
- **Speed knob:** R406 `+3V3`–`SPEED_H`; J403 1 `SPEED_H`, 2 `SPEED_ADC`, 3 `GND`; R407 and C403 `SPEED_ADC`–`GND`.
- **Test points** TP101 to TP112: `VBUS`, `VSYS`, `+3V3`, `GND`, `GND`, `SDA_IO`, `SCL_IO`, `SDA_OLED`, `SCL_OLED`, `STOP_N`, `LED_DATA`,
  `PERIPH_RST_N`.

No two plugs on the board that could harm each other have the same number of pins: 6 is STOP, 5 is the screen, 4 the setup knob, 2
the button, 3 a pot. A pot on the wrong plug only moves the wrong thing; its name is on the silkscreen (CBB-24).

## Parts

JLC fits every SMD part, all on the top side; library type and stock from JLC's parts API on 2026-12-29.

| Ref | Part | LCSC | Library | Fitted by |
| --- | --- | --- | --- | --- |
| U301 | MCP23017-E/SO, SOIC-28 wide | C47023 | Extended, 4031 | JLC |
| D101 | SS34, SMA | C8678 | Basic | JLC |
| R211, R212, R221, R222, R231, R232, R241, R242 | 560 Ω 0603 | C23204 | Basic | JLC |
| R213, R223, R233, R243, R407 | 1 MΩ 0603 | C22935 | Basic | JLC |
| R101, R301, R403, R404, R405 | 10 kΩ 0603 | C25804 | Basic | JLC |
| R102, R103, R401, R402 | 4.7 kΩ 0603 | C23162 | Basic | JLC |
| R302 | 330 Ω 0603 | C23138 | Basic | JLC |
| R406 | 1 kΩ 0603 | C21190 | Basic | JLC |
| C211, C221, C231, C241 | 10 nF 0603 | C57112 | Basic | JLC |
| C102, C301, C402, C403 | 100 nF 50 V 0603 | C14663 | Basic | JLC |
| C101, C302 | 22 µF 25 V 0805 | C45783 | Basic | JLC |
| C401 | 10 µF 25 V 0805 | C15850 | Basic | JLC |
| JP301, TP101 to TP112 | solder jumper, test points | none | copper | nobody |

C301 sits at U301. The owner fits the rest; TinyTronics, read on its own pages on 2026-12-29, prices with VAT:

| Ref | Part | Number | Each | Stock |
| --- | --- | --- | --- | --- |
| A101 | female header 1×20, cut from 1×40, 000159 | 2 | €0.46 | 500+ |
| A201 | female header 1×10, cut from the rest of those | 1 | | |
| A302 to A315 | female header 1×5, 000501 | 28 | €0.16 | 1000+ |
| all modules | male header 1×40, to cut and solder to the modules | 5 | €0.40 | read without number |
| J201 to J204, J403 | JST-XH 3-pin, board part with its plug and cable, 002018 | 5 | €0.60 | 500+ |
| J402 | the same, 4-pin, 002019 | 1 | €0.80 | 500+ |
| J401 | the same, 5-pin, 002020 | 1 | €0.90 | 200+ |
| J205 | the same, 2-pin, 000561 | 1 | €0.40 | 100+ |
| J301 | the same, 6-pin, 004255 | 1 | €1.00 | 50+ |

JST-XH and not the PH of Rev B: this set comes with its wires already crimped, and loose PH headers were hard to get for Rev B.

## The board

One board of 128 × 93.9 mm, parallel to the key field and 25.84 mm under its top. `hardware/controller/board_geom.py` holds outline, holes,
heights and the ESP32 board's place, takes the controls from `mechanica/controller/panel_geom.py`, and checks CBB-18 to CBB-21.
`hardware/controller/check_layout.py` checks the board file against both. Board coordinates: u as the panel's X, v up the slope.

| Id | From | What must hold | Check |
| --- | --- | --- | --- |
| CBB-17 | CBX-42 | The 14 keys of the field within 0.05 mm of their place, seen square to the 6° slope; outline, holes and the ESP32 board as in `board_geom.py` | layout |
| CBB-18 | CBX-42 | Board, parts, modules and plugs at least 5.0 mm from the body of the stick, which is ASSUMED 40.4 mm wide | geometry, layout |
| CBB-19 | CBX-42 | To the inside of a 2.4 mm wall: the board at least 1.5 mm, the front key modules 0.2 mm; every lead under the board at least 1.0 mm above a 2.4 mm floor | geometry, layout |
| CBB-20 | CBX-05 | The Ethernet jack hangs at least 1.0 mm behind the board's edge and does not reach into the rear wall | geometry |
| CBB-21 | CBX-42 | At least 1.0 mm between the bodies of knobs, screen and deck above, and the ESP32 board and plugs with their wires below; parts under a module at most 3.0 mm high | geometry, layout |
| CBB-22 | CBX-53 | Under the ESP32 board's antenna, and 5 mm beyond its end, no copper on either side, no part and no hole | layout |
| CBB-23 | CBX-42 | All SMD on the top side; test points and JP301 not under a module; no pad, track or via within 3.5 mm of the middle of a mounting hole | layout |
| CBB-24 | CBX-42 | On the silkscreen: board name, revision, date and "TRIAL"; each plug's name with every pin's name; each key's name; supply voltages at their test points and at JP301; text at least 0.8 mm high with a 0.15 mm stroke | layout |
| CBB-25 | CBX-43 | `VBUS`, `VSYS`, `+3V3` and `LED_V` in tracks of at least 0.5 mm, except 5 mm in all at small pads; ground on both sides; C301 within 5 mm of U301's supply pin, C101 and C102 within 10 mm of A101's 3V3 pad | layout |
| CBB-26 | CBX-42 | DRC through `kicad-cli` with schematic parity: nothing found, nothing unconnected | DRC |

**Heights,** from the deck down: the cap stands 3.5 mm out; its roof (at least 1.5) and the switch (15.2, Cherry MX1A drawing) put the key
module's face 13.2 mm deep; module 1.6, sockets 11.04 (8.5 and 2.54), board 1.6, leads 1.7. The front leads end 1.3 mm above the floor, so a
taller socket does not fit.

**Assumed until the parts are in the house** (S5-04): height of the sockets, thickness of module boards, the jack's 15.7 mm of length
(scaled from Waveshare's photo) and 13.5 mm of height, and how deep pot, encoder and screen hang. Each is a named number in `board_geom.py`.

**The stick is ASSUMED.** The board keeps 6.3 mm from it, so a body up to 53 mm wide in the same place still clears the board.

**For the housing (S5-06):** five 3.2 mm holes; the bosses come from above, between the modules, and are at most 7 mm thick. The front key rows stand
up to 36 mm from the nearest hole, so the floor needs ribs under them. The front key modules leave 0.24 mm to the foot's wall: make that wall thinner there.

## Open, and where it goes

- The lights on 3.3 V and the key levels, on the bench → S5-04. JP301 is the way out for the lights.
- The owner's joystick: separate or shared supply wires, and its resistance → S5-04
- Sizes marked ASSUMED in `board_geom.py`, on the parts themselves → S5-04
- Room at the rear for both plugs, with the jack's clip now at the underside (CBX-05) → S5-06
