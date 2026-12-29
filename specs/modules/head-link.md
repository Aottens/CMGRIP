# Module spec: head link (LNK)

Status: **proposal of S5-01 (2026-12-29); gate 1 is the owner's approval of its PR.** Protocol version 1.
Grows out of FW-04 to FW-07 in `specs/PRD.md` and the owner's controller requirements of 2026-12-29
(`docs/briefs/S5-01.md`). Head, controller (`specs/modules/controller.md`), the simulator on the Mac and Bitfocus
Companion all speak this one link. Nothing here has run: every number is a choice or a calculation
(`hardware/calc/controller.py`).

## What it does

A head listens for OSC messages over UDP on the local network. Whoever wants to drive it sends movements, preset
commands and stop. Whoever wants to know how it is subscribes and gets its status. The head decides: it keeps its own
limits, its own presets, and who is driving it.

One rule carries the safety: **a movement has a lifetime.** Every move command says for how many milliseconds it
counts. A joystick panel sends a short lifetime over and over; if it stops sending, the head stops. Companion sends
one message on press and one on release, so it gives a longer lifetime.

## Messages

`f` is a 32-bit float, `i` a 32-bit integer, `s` a string of printable ASCII. An `i` where an `f` is asked is taken as
that number: Companion sends a number without a decimal point as an integer (generic-osc module v3.0.0, source read
2026-12-29).

**To the head, UDP port 8000**

| Address | Arguments | What the head does |
| --- | --- | --- |
| `/ptz/move` | `f` pan °/s, `f` tilt °/s, `f` zoom %/s, `f` focus %/s, `i` lifetime ms | drives all four axes at these speeds until the next move or the end of the lifetime |
| `/ptz/stop` | none | brakes all axes and holds; accepted from anybody, also as a broadcast |
| `/ptz/preset/recall` | `i` preset 1..16 | goes to the preset |
| `/ptz/preset/store` | `i` preset 1..16 | stores where it stands now |
| `/ptz/subscribe` | `s` name of the sender | sends status to this address and port for the next 10 s |
| `/ptz/info` | none | answers once with `/ptz/info` |
| `/ptz/name` | `s` new name, 1 to 16 characters | keeps the name over power loss and announces it |

**From the head, to the address and port the question came from**

| Address | Arguments, in this order |
| --- | --- |
| `/ptz/status` | `s` id, `s` state, `f` pan °, `f` tilt °, `f` zoom %, `f` focus %, `i` preset it stands on (0 = none), `i` preset it is going to (0 = none), `i` filled presets as bits (bit 0 = preset 1), `s` name of who is driving (empty = nobody), `s` fault (empty = none) |
| `/ptz/info` | `s` id, `s` name, `s` firmware version, `i` protocol version, `i` number of presets, `f` top speed of pan, tilt (°/s), zoom and focus (%/s); 0 = that axis is not fitted |
| `/ptz/preset/stored` | `i` preset, sent once it is in memory that survives power loss |
| `/ptz/error` | `s` address of the refused message, `s` reason |

States: `idle`, `moving` (somebody drives it), `recalling`, `stopped` (after `/ptz/stop`, until the next accepted
command), `not_ready` (no known position yet), `fault`.
Reasons: `args`, `range`, `in_use`, `moving`, `empty`, `send_zero_first`, `not_ready`, `fault`.

## Acceptance criteria

The check behind each id: **host** is a host test in `firmware/test/` on plain C++ that head, controller and simulator
share, **calc** is `hardware/calc/controller.py`, **owner** is a run on real hardware (gate 3).

### Connection

- **LNK-01** OSC 1.0 over UDP and IPv4. The head listens on port 8000 and answers to the source address and port of
  the message. A message fits in one packet of at most 512 bytes. OSC bundles are unpacked and their time tag is
  ignored. *Host.*
- **LNK-02** A message that is cut off, has the wrong number or type of arguments, or holds a number that is not
  finite changes nothing and never moves the head. Known address: the head answers `args` or `range`. Unknown address:
  silence. *Host, with a list of broken packets.*
- **LNK-03 Identity.** A head's id is the 12 hexadecimal digits of its chip's own MAC address, in lower case. It never
  changes; name and IP address may. *Host for the format; owner for a head that got a new address.*
- **LNK-04 Discovery.** The head announces the mDNS service `_ptzhead._udp` with its name as the instance name and
  `id`, `name` and `proto` in the TXT record, and answers to `ptz-<last 6 digits of the id>.local`. It announces again
  each time its link or address comes back. A controller on the same network shows a new head within 10 s. *Host for
  the record; owner for the 10 s.*
- **LNK-05 A network without a router.** Without a DHCP answer within 10 s the head and the controller take a
  link-local address (169.254.x.x, RFC 3927), so a switch or one cable between them is enough. *Owner.*
- **LNK-06 By hand.** Everything but the search works with only the head's IP address: the asker sends `/ptz/info` and
  learns the id from the answer. *Host.*
- **LNK-07 Version.** `proto` is 1. An asker that finds a higher number says so and does not drive the head. New
  arguments are only added at the end of `/ptz/status` and `/ptz/info`; a reader ignores what it does not know.
  *Host.*
- **LNK-08 Units and directions.** Degrees and degrees per second for pan and tilt; percent of the travel for zoom (0
  = wide, 100 = tele) and focus (0 = near, 100 = far). Seen from behind the camera, positive pan turns it to the right
  and positive tilt points it up. The head's own configuration makes this true for each head (FW-08). *Host for the
  sign through the configuration; owner for the real directions.*

### Moving and stopping

- **LNK-10 Move.** `/ptz/move` sets all axes at once; an axis at zero stands still. The head limits speed and
  acceleration to its own values, whatever is asked. A joystick panel repeats the command every 40 ms while the stick
  is out of its centre, and sends three zeros when it returns. *Host.*
- **LNK-11 Lifetime.** When the lifetime ends without a new move, all axes brake to a standstill and hold. A lifetime
  is 1 to 10 000 ms; anything else is `range`. The panel uses 250 ms, so five lost packets in a row do no harm. By
  calculation the head turns on for at most 15° at 60°/s before it brakes. *Host, calc.*
- **LNK-12 Stop.** On `/ptz/stop` all axes brake at the head's highest safe deceleration, a recall is dropped and the
  state becomes `stopped` at once. It needs no subscription, works while somebody else drives, and repeating it is
  harmless. *Host.*
- **LNK-13 Zero first.** After a stop, a refusal (LNK-40) or a recall that replaced its move, the head refuses a move
  that is not zero from a client that was moving it or tried to, with `send_zero_first`. That client is free again
  after it sent zeros or was silent for 1 s. So a stick that is still pushed over does not start the head again.
  *Host.*

### Status

- **LNK-20 Subscribing.** A subscription lasts 10 s and is renewed by sending it again. The head serves at least 8 at
  the same time; a ninth replaces none and gets `in_use`. *Host.*
- **LNK-21 Status.** A subscriber gets `/ptz/status` at once, then at every change of state, preset, driver or fault,
  every 100 ms while an axis moves and every 500 ms at rest. A head is **lost** after 1.5 s without status, so three
  messages in a row were missed. *Host, calc.*
- **LNK-22 Faults.** With a driver fault, a failed sensor or a bad supply voltage the state is `fault` with the reason
  in words, and moves and recalls are refused until the cause is gone (FW-07). *Host.*
- **LNK-23 Who are you.** `/ptz/info` gives id, name, versions, presets and top speeds without a subscription. A new
  name is kept over a power loss, announced again (LNK-04) and refused with `args` when it is empty, longer than 16
  characters or not printable ASCII. *Host.*

### Presets

- **LNK-30 In the head.** The head keeps 16 presets of pan, tilt, zoom and focus over a power loss (FW-04). So every
  controller and Companion see the same ones. *Host for the record; owner for the power loss.*
- **LNK-31 Recall.** The state becomes `recalling` with the preset as target. All axes start together; pan and tilt
  land within TGT-05. On arrival "stands on" gets its number and keeps it until the head moves away. The same recall
  twice is the same as once. An empty preset gives `empty`; the head stays where it is. *Host; owner for the landing.*
- **LNK-32 Store.** Allowed only at a standstill, otherwise `moving`. The head answers `/ptz/preset/stored` after the
  write. The sender repeats the store up to 3 times, 300 ms apart, until that answer comes; storing twice at a
  standstill gives the same preset. *Host.*
- **LNK-33 A recall finishes by itself.** It is one bounded move to a known place, so it does not need the link. A
  lost controller does not stop it; `/ptz/stop` or a move from anybody does. *Host.*

### Two controllers on one head

- **LNK-40 Who drives.** A client is an IP address. The first client that sends a move that is not zero drives the
  head until it sends zero or its lifetime ends. Until then moves, recalls and stores from others are refused with
  `in_use`, and the status names the driver by the name it subscribed with, or by its IP address. *Host with two
  clients.*
- **LNK-41 Recalls hold nobody off.** During a recall a move from any client that is free to move (LNK-13) cancels it
  and takes over; a second recall replaces the first. *Host.*
- **LNK-42 Stop is for everybody** (LNK-12), whoever drives. *Host.*

### Companion and other senders

- **LNK-50** Everything works with Companion's generic OSC module and no code of our own, as in the table below.
  *Owner, with Companion and the simulator.*
- **LNK-51 No password.** Whoever is on the network can drive a head, as with any OSC device. So the link only moves,
  stops, names and stores. It cannot change limits, network settings or firmware: those have their own, protected way
  in (FW-08, FW-09). *Host: the list of addresses is closed.*

| What the Companion user wants | Button |
| --- | --- |
| Pan right while pressed | press: `/ptz/move` with `10.0 0.0 0.0 0.0 5000`; release: `/ptz/move` with `0.0 0.0 0.0 0.0 5000` |
| Recall preset 3 | press: `/ptz/preset/recall` with `3` |
| Store preset 3 | a button with a long press: `/ptz/preset/store` with `3` |
| Stop | press: `/ptz/stop` |
| Button lights up on arrival | "Listen for feedback" on, and a trigger that sends `/ptz/subscribe` every 5 s; the feedback compares the seventh argument of `/ptz/status` |

If the release is lost, the head stops at the end of the lifetime: at most 10 s, here 5 s. The user picks the
lifetime: short is safer, but the button then stops while still held.

## How FW-04 to FW-07 map

| PRD | Served by |
| --- | --- |
| FW-04 presets kept over power loss | LNK-30, LNK-31, LNK-32. "Named" is not in version 1: presets have numbers, as the controller shows them |
| FW-05 control sources side by side, OSC first | LNK-01, LNK-02, LNK-40, LNK-50 |
| FW-06 feedback of position, state, faults | LNK-20, LNK-21, LNK-22 |
| FW-07 stops on lost control or a fault | LNK-11, LNK-12, LNK-22, LNK-33 |

## What differs from the earlier firmware

`PTZ-head` used port 8000 too, with one address per axis (`/ptz/pan f`) and a watchdog of 5 s for everybody. One
address for all axes stops them together and lets one packet carry a diagonal; the lifetime makes the watchdog the
sender's choice inside the head's limit. Old Companion buttons therefore need the new addresses. It also found that
mDNS falls silent after a new address, hence "announces again" in LNK-04.
