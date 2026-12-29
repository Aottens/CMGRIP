# Module spec: controller board (CBB)

Status: **circuit approved with PR #61 (S5-05, 2026-12-29). New in S5-09: "The boards" (CBB-17 to CBB-28), STOP's own plug, and on the
owner's word of 2026-12-29 the ordinary ESP32-WROOM board and a level rear board with USB-C and Ethernet side by side. Gate 1 for
them is the owner's approval of its PR. The layouts are trials and are never ordered.**
Grows out of CBX-24, 25, 34, 40, 42, 43, 44, 46 and 47 in `specs/modules/controller.md`. Nets and references here are the
contract that `hardware/controller/check_controller.py` checks; the board is checked by `board_geom.py` and `check_layout.py` beside it.
Nothing is built or measured.

## What it does

A carrier board that joins the panel's modules: the ESP32 board, an ADC module, fifteen key modules, the screen, the
stick and two knobs. The only chips on it are the key expander and two 3.3 V regulators. STOP lies out of the board's plane and
hangs on a cable. A small bare **rear board**, level on the floor behind the stick, holds the USB-C and the Ethernet module side by
side; three leads join it to the main board and the ESP32 board.

## Criteria

| Id | From | What must hold | Check |
| --- | --- | --- | --- |
| CBB-01 | CBX-40 | Each of the 19 signals sits on the pad of its GPIO in A101; all other GPIO pads, `3V3`, `VIN` and `EN` are open; both ground pads are on `GND` | netlist, calc |
| CBB-02 | CBX-43 | U101 makes `+3V3` and U102 `+3V3_ETH` from `VBUS`; with the supply at 4.75 V and 0.25 Ω of cable each still gets its 4.4 V; at 5.25 V neither gets over 125 °C inside, by calculation | netlist, calc |
| CBB-03 | CBX-25 | Pan, tilt and zoom each have 560 Ω at both ends, 1 MΩ from wiper to ground and their own plug; an open wiper falls below 3 % within one repeat of the move command (40 ms) | netlist, calc |
| CBB-04 | CBX-24 | The fourth ADC channel has the same circuit and its own plug, for a focus knob | netlist |
| CBB-05 | CBX-34 | STOP goes from its key over its own plug J301 to its own GPIO with its own pull-up, and touches nothing else but a test point | netlist |
| CBB-06 | CBX-46 | The 14 other keys sit on the expander's 14 inputs, cathode to ground, with no pull-up on the board; GPA7 and GPB7 stay open | netlist |
| CBB-07 | CBX-46 | The 15 lights form one chain with 330 Ω at its start, on 3.3 V as delivered; JP301 can move them to 5 V, `VBUS` | netlist |
| CBB-08 | CBX-41 | The screen has its own bus and its own plug, in the order of its pins | netlist |
| CBB-09 | CBX-20 | The speed knob gives at most 2.45 V, the top of the ESP32's range; an open wiper reads as slowest | netlist, calc |
| CBB-10 | CBX-40 | The setup knob has a pull-up on each of its three signals | netlist |
| CBB-11 | CBX-34 | Expander and screen are held in reset until the firmware lets them go, and the firmware can reset them again | netlist |
| CBB-12 | CBX-43 | Test points on every supply, both buses, STOP, reset and the light data | netlist |
| CBB-13 | CBX-42 | On the main board every module is on a socket or a plug; every other part is SMD, has an LCSC number and is fitted by JLC | netlist (footprint and LCSC fields) |
| CBB-14 | CBX-42 | ERC through `kicad-cli` gives no errors and no warnings, on either board | ERC |
| CBB-15 | CBX-44 | Five main boards of which two assembled, and five bare rear boards, cost at most €100, from the schematic's own parts list; at most one Extended line | calc |
| CBB-16 | CBX-47 | Every part below is in stock at JLC or at an EU shop on the day the board is ordered | table below, read again at the order gate |

## The modules

**A101: ESP32-WROOM-32 devkit with 30 pins, "DOIT" layout** (owner, 2026-12-29: an ordinary board, about three in the house; new for example
TinyTronics 001443, €9.00, 1000+ on that day). 51.45 × 28.33 mm; two rows of 15, 2.54 mm pitch, 25.4 mm apart; the first pads lie
9.87 mm from the micro-USB end (espboards.dev and github.com/tyme2tb/doit-esp32-devkit-v1, the pin order agrees). Seen from above, USB end
up, pad 1 is top left and pad 30 top right. **There are also boards of 38 pins, and of 30 pins with another width: lay the board on the
paper print first (S5-04).**

| Pad | Name | Net | Pad | Name | Net |
| --- | --- | --- | --- | --- | --- |
| 1 | 3V3 | open | 30 | VIN | open |
| 2 | GND | `GND` | 29 | GND | `GND` |
| 3 | GPIO15 | open | 28 | GPIO13 | `LED_DATA` |
| 4 | GPIO2 | open | 27 | GPIO12 | open |
| 5 | GPIO4 | `ETH_RST_N` | 26 | GPIO14 | `STICK_SW_N` |
| 6 | GPIO16 | `SDA_OLED` | 25 | GPIO27 | `ENC_A` |
| 7 | GPIO17 | `SCL_OLED` | 24 | GPIO26 | `ENC_B` |
| 8 | GPIO5 | `ETH_CS_N` | 23 | GPIO25 | `KEY_INT_N` |
| 9 | GPIO18 | `ETH_SCK` | 22 | GPIO33 | `PERIPH_RST_N` |
| 10 | GPIO19 | `ETH_MISO` | 21 | GPIO32 | `STOP_N` |
| 11 | GPIO21 | `SDA_IO` | 20 | GPIO35 | `SPEED_ADC` |
| 12 | GPIO3 | open | 19 | GPIO34 | `ETH_INT_N` |
| 13 | GPIO1 | open | 18 | GPIO39 | `ENC_SW_N` |
| 14 | GPIO22 | `SCL_IO` | 17 | GPIO36 | open |
| 15 | GPIO23 | `ETH_MOSI` | 16 | EN | open |

The GPIO of each net has one source, `PINS` in `hardware/calc/controller.py`; schematic and check both read it.
- GPIO34 to 39 are inputs without a pull-up of their own: `ETH_INT_N` has the network module's, `ENC_SW_N` has R405. GPIO39 can give a pulse of
  about 80 ns when the ADC starts (Espressif's errata 3.11), so the firmware polls that switch and uses no interrupt on it.
- GPIO5 must be high when the ESP32 starts (datasheet v5.3, table 3-1); the network module pulls its chip select up, so it is.
- `ETH_RST_N` is apart from `PERIPH_RST_N`: the module pulls it up, and R101 pulls the other one down.
- Its supply: a regulator of its own, for the ESP32 only. It would be too small for the screen, the lights and the network with it.

**A201: ADS1115 module** (BerryBase ADS1115, product photo and page, 2026-12-29). One row of 10, 2.54 mm pitch, about 28.3 × 18 mm.
Adafruit's 1083 prints the same names; compare the row before plugging another make.

| Pad | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Name | VDD | GND | SCL | SDA | ADDR | ALRT | A0 | A1 | A2 | A3 |
| Net | `+3V3` | `GND` | `SCL_IO` | `SDA_IO` | `GND` | open | `PAN_W` | `TILT_W` | `ZOOM_W` | `FOCUS_W` |

ADDR to ground is address 0x48 (TI SBAS444E). The ADC measures against its own reference and not against the 3.3 V, so the
stick's centre moves with the supply: 1 % of supply is 1 % of the travel to one side. The dead zone of 5 % holds the
stick's own 1.5 % and that.

**A501, on the rear board: W5500 module of the WIZ850io kind** (TinyTronics 001759; WIZnet's datasheet V1.0 p5-6 and p10, as on Rev B in
`control.md`). 23 × 25 mm, two rows of 6, 20.32 mm apart; the jack sticks out 2.7 mm over its board. It has its own 4.7 kΩ pull-ups on
chip select, interrupt and reset. Soldered on its own pins, so that the jack stays low under the setup knob.

| Pad | 1, 2 | 3 | 4 | 5 | 6 | 7 | 8, 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Name | GND | MOSI | SCLK | SCNn | INTn | GND | 3.3V | NC | RSTn | MISO |
| Net | `GND` | `ETH_MOSI` | `ETH_SCK` | `ETH_CS_N` | `ETH_INT_N` | `GND` | `+3V3_ETH` | open | `ETH_RST_N` | `ETH_MISO` |

**A502, on the rear board: Pololu 3411, USB-C breakout usb07b** (Pololu's drawing of 30 July 2020 and its photo, read 2026-12-29). 20.3 × 12.7 mm,
board 1.02 mm; the socket sticks out 1.0 mm over the edge, so its face can lie flush with a printed wall (CBX-70). The Adafruit 4090 of the first
layout sticks out 0.2 mm and cannot. One row of 8, 1.27 mm from the rear edge; two 2.18 mm holes for M2. It has 5.1 kΩ on both CC
pins, without which a USB-C charger gives nothing over a C-to-C cable; the cheaper breakout at TinyTronics (004263) does not have them. Pads
seen from above with the socket up, from left to right:

| Pad | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Name | GND | SBU2 | SBU1 | CC2 | CC1 | D+ | D− | VBUS |
| Net | `GND` | open | open | open | open | `USB_DP` | `USB_DN` | `VBUS` |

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
| on J301 | STOP | `STOP_N` | GPIO32 |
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

- **Supply:** J101 1 `VBUS`, 2 `GND`, from the rear board. U101 and U102, AMS1117-3.3: 1 `GND`, 2 and tab out, 3 `VBUS`. U101 makes `+3V3`, with C101
  before it and C103, C104, C105 behind it; U102 makes `+3V3_ETH`, with C102 and C106, C107, C108. Three tantalums each, because the
  AMS1117's sheet asks for 22 µF of tantalum or more. At most 0.88 W in U101: its tab lies on a copper area (CBB-25).
- **The ESP32 board** is fed over its own micro-USB socket, by J503 on the rear board. The same lead carries the data, so the USB-C at
  the rear programs it. Its regulator feeds only itself; its 3V3 pin stays open.
- **Network,** J102 on the main board and J501 on the rear board, wire for wire: 1 `ETH_CS_N`, 2 `ETH_MOSI`, 3 `ETH_MISO`, 4 `GND`, 5 `ETH_SCK`,
  6 `+3V3_ETH`, 7 `ETH_RST_N`, 8 `ETH_INT_N`. The clock lies between ground and supply. Clock speed and drive strength are the
  firmware's knob: start at 8 MHz over these 20 cm.
- **On the rear board:** J502 1 `VBUS`, 2 `GND`, to J101; J503 1 `VBUS` red, 2 `USB_DN` white, 3 `USB_DP` green, 4 `GND` black. Measure the colours of
  the lead before soldering.
- **Reset:** R101 pulls `PERIPH_RST_N` down, so expander and screen wait for the firmware.
- **Bus of ADC and expander:** R102 `SDA_IO`, R103 `SCL_IO` to `+3V3`; with the module's own 10 kΩ together 3.2 kΩ.
- **Stick channel** `<AXIS>` = `PAN`, `TILT`, `ZOOM`, `FOCUS` for n = 1 to 4: R2n1 `+3V3`–`<AXIS>_H`; R2n2 `<AXIS>_L`–`GND`;
  R2n3 `<AXIS>_W`–`GND`; C2n1 `<AXIS>_W`–`GND`; J20n pin 1 `<AXIS>_H`, 2 `<AXIS>_W`, 3 `<AXIS>_L`. A stick whose pots share
  one supply and one ground wire works too: those two wires then go to one of the plugs, and the ends stay between 5 and 95 %.
- **Stick's button:** J205 pin 1 `STICK_SW_N`, 2 `GND`.
- **STOP:** R301 `STOP_N`–`+3V3`. Low is about 0.6 V over the diode at 0.3 mA; the ESP32 asks for less than 0.82 V (0.25 × VDD).
- **Lights:** R302 `LED_DATA`–`LED_D1`, which goes to J301; JP301 pad 1 `+3V3`, 2 `LED_V`, 3 `VBUS`, pads 1 and 2 closed as delivered; C302 on `LED_V`.
- **Screen:** J401 1 `GND`, 2 `+3V3`, 3 `SCL_OLED`, 4 `SDA_OLED`, 5 `PERIPH_RST_N`; R401 `SDA_OLED`, R402 `SCL_OLED` to `+3V3`; C401, C402 on `+3V3`.
- **Setup knob:** J402 1 `ENC_A`, 2 `GND`, 3 `ENC_B`, 4 `ENC_SW_N`; R403, R404, R405 to `+3V3` in that order. The second pin of its switch
  goes to its middle pin, at the knob.
- **Speed knob:** R406 `+3V3`–`SPEED_H`; J403 1 `SPEED_H`, 2 `SPEED_ADC`, 3 `GND`; R407 and C403 `SPEED_ADC`–`GND`.
- **Test points** TP101 to TP112: `VBUS`, `+3V3_ETH`, `+3V3`, `GND`, `GND`, `SDA_IO`, `SCL_IO`, `SDA_OLED`, `SCL_OLED`, `STOP_N`, `LED_DATA`,
  `PERIPH_RST_N`.

No two plugs on the board that could harm each other fit each other: 8 is the network, 6 is STOP, 5 is the screen, 4 the setup knob, 2
the button, 3 a pot; the 5 V comes in on another family, JST-PH. A pot on the wrong plug only moves the wrong thing; its name is on the silkscreen (CBB-24).

## Parts

JLC fits every SMD part, all on the top side; library type and stock from JLC's parts API on 2026-12-29.

| Ref | Part | LCSC | Library | Fitted by |
| --- | --- | --- | --- | --- |
| U301 | MCP23017-E/SO, SOIC-28 wide | C47023 | Extended, 4031 | JLC |
| U101, U102 | AMS1117-3.3, SOT-223 | C6186 | Basic | JLC |
| C103 to C108 | 10 µF 16 V tantalum, case A | C7171 | Basic | JLC |
| R211, R212, R221, R222, R231, R232, R241, R242 | 560 Ω 0603 | C23204 | Basic | JLC |
| R213, R223, R233, R243, R407 | 1 MΩ 0603 | C22935 | Basic | JLC |
| R101, R301, R403, R404, R405 | 10 kΩ 0603 | C25804 | Basic | JLC |
| R102, R103, R401, R402, R406 | 4.7 kΩ 0603 | C23162 | Basic | JLC |
| R302 | 330 Ω 0603 | C23138 | Basic | JLC |
| C211, C221, C231, C241 | 10 nF 0603 | C57112 | Basic | JLC |
| C301, C402, C403 | 100 nF 50 V 0603 | C14663 | Basic | JLC |
| C302 | 22 µF 25 V 0805 | C45783 | Basic | JLC |
| C101, C102, C401 | 10 µF 25 V 0805 | C15850 | Basic | JLC |
| JP301, TP101 to TP112 | solder jumper, test points | none | copper | nobody |

C301 sits at U301. The owner fits the rest; TinyTronics, read on its own pages on 2026-12-29, prices with VAT:

| Ref | Part | Number | Each | Stock |
| --- | --- | --- | --- | --- |
| A101 | female header 1×15, cut from 1×40, 000159 | 2 | €0.46 | 500+ |
| A201 | female header 1×10, cut from the rest of those | 1 | | |
| A302 to A315 | female header 1×5, 000501 | 28 | €0.16 | 1000+ |
| all modules | male header 1×40, to cut and solder to the modules | 5 | €0.40 | read without number |
| J201 to J204, J403 | JST-XH 3-pin, board part with its plug and cable, 002018 | 5 | €0.60 | 500+ |
| J402 | the same, 4-pin, 002019 | 1 | €0.80 | 500+ |
| J401 | the same, 5-pin, 002020 | 1 | €0.90 | 200+ |
| J205 | the same, 2-pin, 000561 | 1 | €0.40 | 100+ |
| J301 | the same, 6-pin, 004255 | 1 | €1.00 | 50+ |
| J102, J501 | the same, 8-pin, 004257; its loose ends go into J501 | 1 | €1.20 | 100+ |
| J101, J502 | JST-PH 2-pin, board part with its plug and cable | 1 | €0.60 `[schatting]` | to look up |
| J503 | USB-A to angled micro-USB lead, cut: BerryBase MicoUSB90blk | 1 | €1.60 | 98 |
| A502 | Pololu 3411, exp-tech.de; on a printed saddle with four M2 × 6 pan head screws, pads 1, 6, 7 and 8 joined to the board by straight wire | 1 | €3.27 | 6, both from a search listing: the shop's page did not open |

JST-XH and not the PH of Rev B: this set comes with its wires already crimped, and loose PH headers were hard to get for Rev B.

## The boards

**Main board:** 128 × 93.9 mm, parallel to the key field and 25.84 mm under its top. **Rear board:** 51.4 × 34 mm, level, on 6 mm posts on the floor,
at X 33 to 84.4 and against the rear wall. `hardware/controller/board_geom.py` holds outlines, holes,
heights and the modules' places, takes the controls from `mechanica/controller/panel_geom.py`, and checks CBB-18 to CBB-21.
`hardware/controller/check_layout.py` checks both board files against both. Coordinates of the main board: u as the panel's X, v up the
slope; of the rear board: the panel's own X and Y.

| Id | From | What must hold | Check |
| --- | --- | --- | --- |
| CBB-17 | CBX-42 | The 14 keys of the field within 0.05 mm of their place, seen square to the 6° slope; outline, holes and the ESP32 board as in `board_geom.py` | layout |
| CBB-18 | CBX-42 | Board, parts, modules and plugs at least 5.0 mm from the body of the stick, which is ASSUMED 40.4 mm wide | geometry, layout |
| CBB-19 | CBX-42 | To the inside of a 2.4 mm wall: the board at least 1.5 mm, the front key modules 0.2 mm; every lead under the board at least 1.0 mm above a 2.4 mm floor | geometry, layout |
| CBB-20 | CBX-05, 70 | USB-C and Ethernet lie level and side by side: faces in one line, flush with the outside of the rear wall (0 to 0.3 mm behind it), middles at most 0.3 mm apart in height. The rear board at least 1.0 mm from wall and main board, 15.0 mm from the stick for its wires; its modules at least 1.0 mm under knobs and STOP | geometry, layout |
| CBB-21 | CBX-42 | At least 1.0 mm between the bodies of knobs, screen and deck above, and the ESP32 board, its angled USB plug and all plugs with their wires below; parts under a module at most 3.0 mm high | geometry, layout |
| CBB-22 | CBX-53 | Under the ESP32 board's antenna, and 5 mm beyond its end, no copper on either side, no part and no hole | layout |
| CBB-23 | CBX-42 | All SMD on the top side; test points and JP301 not under a module; no pad, track or via within 3.5 mm of the middle of a mounting hole, on either board | layout |
| CBB-24 | CBX-42 | On the silkscreen: board name, revision, date and "TRIAL"; each plug's name with every pin's name; each key's name; supply voltages at their test points and at JP301; text at least 0.8 mm high with a 0.15 mm stroke | layout |
| CBB-25 | CBX-43 | `VBUS`, `+3V3`, `+3V3_ETH` and `LED_V` in tracks of at least 0.5 mm, except 5 mm in all at small pads; ground on both sides; C301 within 5 mm of U301's supply pin, each regulator's capacitors within 12 mm of it; each tab on at least 100 mm² of its own copper | layout |
| CBB-26 | CBX-42 | DRC through `kicad-cli` with schematic parity: nothing found, nothing unconnected, on either board | DRC |
| CBB-27 | CBX-53 | The network's six signals go from the ESP32 to J102 and nowhere else, with `GND` and `+3V3_ETH` beside the clock | netlist |
| CBB-28 | CBX-52, 53 | The rear board joins USB-C to J502 and J503 and the network module to J501, wire for wire as J102 | netlist |

**Heights,** from the deck down: the cap stands 3.5 mm out; its roof (at least 1.5) and the switch (15.2, Cherry MX1A drawing) put the key
module's face 13.2 mm deep; module 1.6, sockets 11.04 (8.5 and 2.54), board 1.6, leads 1.7. The front leads end 1.3 mm above the floor, so a
taller socket does not fit. On the rear board, from the floor up: post 6.0, board 1.6; then the network module on its header (2.54) with a jack
of 13.5, and the USB-C board on a printed saddle of 8.25 mm, which brings both middles to 20.9 mm above the table. The post leaves 14.1 mm
under the jack for a finger at the plug's clip.

**Assumed until the parts are in the house** (S5-04): the row distance and length of the owner's ESP32 boards, the size of the angled micro-USB plug and which way
it bends, height of the sockets and of the jack, thickness of module boards, and how deep pot, encoder and screen hang. Each is a named
number in `board_geom.py`.

**The stick is ASSUMED.** The board keeps 6.3 mm from it, so a body up to 53 mm wide in the same place still clears the board.

**In the housing** (CBX-70 to CBX-77, `mechanica/controller/housing_geom.py`): the bosses of the main board come from above, between the modules, and are at most
7 mm thick; the floor carries a post under each hole and a support under each front key. The rear board has three 3.2 mm holes and rests on a post without a
screw under its fourth corner. Two more holes of 2.6 mm hold the saddle under the USB-C board from below, with 0.3 mm of play to line it up with the wall.

## Open, and where it goes

- The lights on 3.3 V and the key levels, on the bench → S5-04. JP301 is the way out for the lights.
- The owner's joystick: separate or shared supply wires, and its resistance → S5-04
- Sizes marked ASSUMED in `board_geom.py`, on the parts themselves → S5-04
- The owner's ESP32 boards on the paper print: 30 pins, 25.4 mm between the rows → S5-04
- Price and stock of the Pololu 3411 on the shop's own page, before anything is bought → S5-04
- Heat of U101 with the whole screen lit, by calculation up to 119 °C inside with little copper → S5-04, measured
- Height of the owner's network jack and width of a network plug's boot, both ASSUMED, set the opening and the finger's room → S5-04
