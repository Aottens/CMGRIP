#!/usr/bin/env python3
"""Small steps on the controller's board file, in place. The .kicad_pcb is the truth: nothing here writes it anew.

Run with KiCad's Python, from the repo root, and only while KiCad does not have the board open:
  KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
  $KP hardware/controller/board_tools.py sync           nets, values and fields from the schematic, after a change there
  $KP hardware/controller/board_tools.py dsn x.dsn      export for Freerouting
  $KP hardware/controller/board_tools.py ses x.ses      the routed session in, in place of all tracks and vias, then ground
  $KP hardware/controller/board_tools.py ground         fill both pours and tie them together with vias where that is still missing
  $KP hardware/controller/board_tools.py paper x.pdf    both boards at 1:1 on A4 with a ruler, to lay the real parts on
With "rear" as the last word, sync, dsn, ses and ground work on the rear board.
"""
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "tools")]
import board_geom as g  # noqa: E402
import netlist  # noqa: E402
import pcbnew  # noqa: E402

PCB = os.path.join(HERE, "ptz-controller.kicad_pcb")
SCH = os.path.join(HERE, "ptz-controller.kicad_sch")
RECT = (g.U0, g.V0, g.U1, g.V1)
VIA_R, STEP = 0.35, 10.0        # room a ground via needs in the pour, and about one via per STEP of board
KEEP = []                       # removed items stay referenced: KiCad's Python breaks the board when it frees them


def mm(v):
    return pcbnew.FromMM(float(v))


def save(board):
    pcbnew.SaveBoard(PCB, board, True)      # True: leave the project file alone, make_libs.py writes it


def sync(board):
    tree = netlist.export(SCH)
    comps, pins = netlist.components(tree), netlist.pin_nets(tree)
    nets, changed = board.GetNetsByName(), 0
    on_board = {f.GetReference(): f for f in board.GetFootprints()}
    assert set(comps) == {r for r in on_board if not r.startswith("H")}, "a part came or went: place or remove it first"
    for ref, comp in comps.items():
        fp = on_board[ref]
        assert comp["footprint"].split(":")[1] == fp.GetFPID().GetLibItemName().wx_str(), f"{ref}: another footprint"
        fp.SetValue(comp["value"])
        for key, value in comp["fields"].items():
            if key != "Footprint" and (not fp.HasField(key) or fp.GetFieldText(key) != value):
                fp.SetField(key, value)
                fp.GetField(key).SetVisible(False)
        for pad in fp.Pads():
            want = pins.get((ref, pad.GetNumber()), "")
            if pad.GetNetname() != want:
                if not nets.has_key(want):      # an open pin that was renamed
                    board.Add(pcbnew.NETINFO_ITEM(board, want))
                    nets = board.GetNetsByName()
                pad.SetNet(nets[want])
                changed += 1
    save(board)
    print(f"{changed} pads changed net")


def fill(board):
    board.BuildConnectivity()
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def ground():
    """Fill the pours; then a via wherever two pieces of ground overlap that have none, and one per STEP of board."""
    board = pcbnew.LoadBoard(PCB)
    gnd = board.GetNetsByName()["GND"]
    pours = {z.GetLayer(): z for z in board.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND"}
    for z in pours.values():
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
    fill(board)
    pieces = {la: [z.GetFilledPolysList(la).UnitSet(i) for i in range(z.GetFilledPolysList(la).OutlineCount())] for la, z in pours.items()}
    ring = [(mm(VIA_R * math.cos(a * math.pi / 8)), mm(VIA_R * math.sin(a * math.pi / 8))) for a in range(16)]

    def piece(la, x, y):
        for i, p in enumerate(pieces[la]):
            if p.Contains(pcbnew.VECTOR2I(x, y)):
                return i if all(p.Contains(pcbnew.VECTOR2I(x + dx, y + dy)) for dx, dy in ring) else None
        return None
    done, linked, n = set(), {la: set() for la in pours}, 0
    u0, v0, u1, v1 = RECT
    coarse = [(mm(g.OX + u0 + i + 0.5), mm(g.OY - v0 - j - 0.5)) for i in range(int(u1 - u0)) for j in range(int(v1 - v0))]

    def fine():                         # the pieces the coarse grid missed, point by point
        for la, ps in pieces.items():
            for i, p in enumerate(ps):
                box = p.BBox()
                for x in range(box.GetLeft(), box.GetRight(), mm(0.2)):
                    for y in range(box.GetTop(), box.GetBottom(), mm(0.2)):
                        if i not in linked[la]:
                            yield x, y
    there = [(v.GetPosition().x, v.GetPosition().y) for v in board.GetTracks() if v.Type() == pcbnew.PCB_VIA_T and v.GetNetname() == "GND"]
    for grid in (there, coarse, fine()):
        for x, y in grid:
            f, b = piece(pcbnew.F_Cu, x, y), piece(pcbnew.B_Cu, x, y)
            cell = (x // mm(STEP), y // mm(STEP))
            if f is None or b is None or (grid is not there and (f, b) in done and cell in done):
                continue
            done |= {(f, b), cell}
            linked[pcbnew.F_Cu].add(f)
            linked[pcbnew.B_Cu].add(b)
            if grid is there or any(math.hypot(x - a, y - c) < mm(0.9) for a, c in there):
                continue
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(pcbnew.VECTOR2I(x, y))
            via.SetDrill(mm(0.3))
            via.SetWidth(pcbnew.F_Cu, mm(0.6))
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            via.SetNet(gnd)
            board.Add(via)
            n += 1
    for z in pours.values():
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    save(board)
    board = pcbnew.LoadBoard(PCB)
    fill(board)
    save(board)
    print(f"{n} ground vias")


def dsn(board, path):
    """For a route from scratch: without tracks, and without the top pour, because the router would call a ground pad joined
    that lies in a loose piece of it."""
    for t in list(board.GetTracks()):
        KEEP.append(t)
        board.Remove(t)
    for z in list(board.Zones()):
        if not z.GetIsRuleArea() and z.GetLayer() == pcbnew.F_Cu:
            KEEP.append(z)
            board.Remove(z)
    assert pcbnew.ExportSpecctraDSN(board, path), "DSN export failed"


def ses(board, path):
    for t in list(board.GetTracks()):
        KEEP.append(t)
        board.Remove(t)
    assert pcbnew.ImportSpecctraSES(board, path), "SES import failed"
    save(board)
    board = pcbnew.LoadBoard(PCB)
    for t in board.GetTracks():         # the router pairs a wide drill with a small via now and then
        if t.Type() == pcbnew.PCB_VIA_T and t.GetWidth(pcbnew.F_Cu) - t.GetDrill() < mm(0.3):
            t.SetDrill(t.GetWidth(pcbnew.F_Cu) - mm(0.3))
    save(board)
    ground()


def paper(path):
    """Both boards at true size with a ruler along two sides, and the stick's body beside them. For the owner, so in Dutch."""
    board, rear = pcbnew.LoadBoard(PCB), pcbnew.LoadBoard(os.path.join(HERE, "rear", "ptz-controller-rear.kicad_pcb"))
    KEEP.append(rear)
    for new in [*(fp.Duplicate(False).Cast() for fp in rear.GetFootprints()), *(d.Duplicate().Cast() for d in rear.GetDrawings())]:
        for pad in new.Pads() if new.GetClass() == "FOOTPRINT" else []:
            pad.SetNetCode(0)
        KEEP.append(new)
        board.Add(new)          # it lies beside the main board, as in the panel
    out = os.path.join(tempfile.mkdtemp(), "paper.kicad_pcb")

    def at(u, v):
        return pcbnew.VECTOR2I(mm(g.OX + u), mm(g.OY - v))

    def line(a, b, w=0.15):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(at(*a))
        s.SetEnd(at(*b))
        s.SetWidth(mm(w))
        s.SetLayer(pcbnew.Dwgs_User)
        board.Add(s)

    def text(s, u, v, h=2.0):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(s)
        t.SetPosition(at(u, v))
        t.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h)))
        t.SetTextThickness(mm(h / 8))
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        t.SetLayer(pcbnew.Dwgs_User)
        board.Add(t)
    for fp in board.GetFootprints():
        fp.Value().SetVisible(False)
        if fp.GetReference().startswith(("J", "TP")):   # a plug and a test point have their name printed there
            fp.Reference().SetVisible(False)
        for item in list(fp.GraphicalItems()):          # the makers' own texts on the fab layer; moved to a layer that is not printed
            if item.GetClass() == "PCB_TEXT" and item.GetLayer() == pcbnew.F_Fab:
                item.SetLayer(pcbnew.Cmts_User)
    u0, v0 = g.U0, g.V0 - 12
    for i in range(101):
        long = 5 if i % 10 == 0 else 3.5 if i % 5 == 0 else 2
        line((u0 + i, v0), (u0 + i, v0 + long))
        line((g.U0 - 12, g.V0 + i), (g.U0 - 12 + long, g.V0 + i))
        if i % 10 == 0:
            text(str(i), u0 + i - 1, v0 - 2.2, 1.5)
            text(str(i), g.U0 - 17, g.V0 + i, 1.5)
    line((u0, v0), (u0 + 100, v0))
    line((g.U0 - 12, g.V0), (g.U0 - 12, g.V0 + 100))
    text("Printplaten van de bediening, 1:1. Proefversie, niet bestellen.", g.U0, g.V1 + 36, 3.0)
    text("Print op 100 % (werkelijke grootte). Meet beide linialen na: van 0 tot 100 is precies 100 mm.", g.U0, g.V1 + 30)
    text("Leg dan de onderdelen erop: elk pootje op zijn gat, elke module binnen zijn hoekjes.", g.U0, g.V1 + 26)
    h = g.panel.STICK_BODY / 2
    (u, v) = g.STICK
    for a, b in (((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h))):
        line((u + a[0], v + a[1]), (u + b[0], v + b[1]), 0.3)
    text("Joystick, aangenomen", u - h + 3, v + 2)
    text(f"{2 * h:.1f} x {2 * h:.1f} mm", u - h + 3, v - 2)
    pcbnew.SaveBoard(out, board, True)
    subprocess.run([netlist.CLI, "pcb", "export", "pdf", "--mode-single", "--black-and-white", "--drill-shape-opt", "2",
                    "-l", "F.Fab,F.SilkS,F.Mask,Edge.Cuts,Dwgs.User", "-o", path, out], check=True, capture_output=True)


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if args[-1:] == ["rear"]:
        PCB, SCH = (os.path.join(HERE, "rear", f"ptz-controller-rear.kicad_{x}") for x in ("pcb", "sch"))
        RECT = (g.R_U0, g.R_V0, g.R_U1, g.R_V1)
    if cmd == "sync":
        sync(pcbnew.LoadBoard(PCB))
    elif cmd == "dsn":
        dsn(pcbnew.LoadBoard(PCB), args[0])
    elif cmd == "ses":
        ses(pcbnew.LoadBoard(PCB), args[0])
    elif cmd == "ground":
        ground()
    elif cmd == "paper":
        paper(args[0])
    else:
        sys.exit(__doc__)
