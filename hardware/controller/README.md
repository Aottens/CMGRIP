# hardware/controller/

The controller's carrier board: schematic only, apart from Rev B in the folder above. What each part is for:
`specs/modules/controller-board.md`. Change it through the scripts, not in KiCad. From the repo root:

1. `python3 hardware/controller/make_libs.py`: footprints of the three modules, library tables, project file.
2. `python3 hardware/controller/circuit.py`: the schematic, read back through KiCad, and `bom.csv`.
3. `python3 hardware/controller/check_controller.py`: every pin, value and part against the spec, and ERC.
4. `python3 hardware/calc/controller.py`: pins, supply, circuit and the cost of the order, from `bom.csv`.

The GPIO of each net is in `PINS` in `hardware/calc/controller.py`, nowhere else. `jlc_parts.json` holds JLC's prices and stock as
read on 2026-12-29; delete it to read them again.
