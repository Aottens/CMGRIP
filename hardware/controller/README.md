# hardware/controller/

The controller's carrier board, apart from Rev B in the folder above: a schematic and a **trial** layout, never to be ordered. What each part is for:
`specs/modules/controller-board.md`. Change the schematic through the scripts, not in KiCad. From the repo root:

1. `python3 hardware/controller/make_libs.py`: footprints of the three modules, library tables, project file.
2. `python3 hardware/controller/circuit.py`: the schematic, read back through KiCad, and `bom.csv`.
3. `python3 hardware/controller/check_controller.py`: every pin, value and part against the spec, and ERC.
4. `python3 hardware/calc/controller.py`: pins, supply, circuit and the cost of the order, from `bom.csv`.

The board is the other way round: `ptz-controller.kicad_pcb` is the truth and no script writes it anew ("The board method" in
`CLAUDE.md`). Change it in place, with KiCad closed for a script:

1. `python3 hardware/controller/board_geom.py`: outline, holes, heights and the room in the panel, from
   `mechanica/controller/panel_geom.py`.
2. `board_tools.py`, run with KiCad's own Python: `sync` after a change of the schematic, `dsn` and `ses` before and after
   Freerouting, `ground` for the ground vias, `paper` for `print-1op1.pdf`. Its first lines show how.
3. `check_layout.py`, also with KiCad's Python: the board against the form, the spec and the schematic, and DRC.

`board-in-panel.png` shows the board in the panel, drawn from the numbers of `board_geom.py`.

The GPIO of each net is in `PINS` in `hardware/calc/controller.py`, nowhere else. `jlc_parts.json` holds JLC's prices and stock as
read on 2026-12-29; delete it to read them again.
