# CMGRIP

CMGRIP is the camera motion system of the Colourmotion brand (colourmotion.nl): a motorised pan and tilt head, a desk
panel that drives it, and later a slider. At its core is a driver board with its firmware, designed together from
scratch: one board that can drive any head the owner builds. A new 3D head is being designed at the same time, so each
can shape the other.

## Names
- **CMGRIP** is the whole system; in text it is "the camera motion system".
- **CMGRIP Head**, **CMGRIP Panel** and **CMGRIP Slider** are the devices. They have no mark of their own.
- Folders, files, code and spec ids keep the names they have: `controller` is the panel, "PTZ head" is the head.
- Name and mark are decided in `Aottens/colourmotion`; the lockups in `docs/images/brand/` are copies of its masters
  and are never edited here.

## Owner
Aernout Ottens: product owner, reviewer, orders the boards and does the bring-up. Claude designs and builds.

## Core value
A new head with different mechanics needs a configuration change only: no new board, no new firmware (CORE-01).

## Scope
- v1, later and out of scope: `specs/PRD.md`. Criteria in `specs/modules/`.
- Unplaced ideas: `IDEAS.md`.
- Earlier designs in `docs/history/` and the firmware in `../PTZ-head` are reference only.

## Stack
KiCad 10 with KiCAD-MCP-Server, kicad-happy and Freerouting; JLCPCB with SMD assembly; an ESP32-S3 module and C++ firmware.
