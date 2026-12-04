"""Bottom-side silkscreen legend for the PowerMUX 54 (rev F), in the style of the PowerMUX 5C's back legend.

The legend is left-justified as read from the back: what each LED means, how the alarm contact works, and the licence.
Bottom-side text is mirrored so it reads correctly when the board is turned over. It replaces the old JLCJLCJLCJLC
order-number placeholder (the order is placed with "Remove Mark", so JLC prints no number).

The back is covered in vias (stitching and the routed board's vias), and a via hole through a stroke breaks the letter
(the 5C's first rev B legend read "ALAPM"). There's no via-free area tall enough for the 5C's single column, so the
legend is in two left-justified blocks, at the via-free places: the title and LEDs in the band near the rear, and the
alarm contact and licence at the lower left (as seen from the back). Every stroke clears every hole by at least 0.12 mm
and every exposed pad by 0.3 mm. The positions depend on the routing: after re-routing, run this script again and fix
any line it reports.

Usage (KiCad's Python):  python.exe back_silk.py        replaces the legend in powermux54.kicad_pcb and checks it
build_board.py also calls add_back_silk() so a rebuilt board gets the legend.
"""
import math
import os
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "powermux54.kicad_pcb")
REVISION = "F"

# (text, x, y, size, bold) in board coordinates. x is where each line starts as read from the back: the text is
# mirrored, so in board coordinates it runs from x towards smaller x.
BACK_LINES = [
    (f"PowerMUX 54  rev {REVISION}", 60.5, 14.50, 1.4, True),
    ("Dual 54V DC redundant power, 3.9A max", 60.5, 16.85, 0.8, False),
    ("LEDS (front edge)", 60.5, 19.05, 1.0, True),
    ("A OK  green: input A present, 49V or more", 60.5, 20.45, 0.8, False),
    ("B OK  green: input B present, 49V or more", 60.5, 21.75, 0.8, False),
    ("OUT  green: output is powered", 60.5, 23.05, 0.8, False),
    ("ALM  red: flashes while A or B is down", 60.5, 24.35, 0.8, False),
    ("ALARM CONTACT J4", 67.5, 38.00, 1.0, True),
    ("Isolated: 1 = +  2 = -", 67.5, 39.40, 0.8, False),
    ("CLOSED = both inputs OK", 67.5, 40.70, 0.8, False),
    ("OPEN = input lost, or no power", 67.5, 42.00, 0.8, False),
    ("Clears itself. Max 35V 50mA", 67.5, 43.20, 0.8, False),
    ("TEST = simulate loss of A", 67.5, 44.80, 0.8, False),
    ("OPEN SOURCE HARDWARE", 67.5, 47.00, 1.0, True),
    ("Licence: CERN-OHL-W v2", 67.5, 48.40, 0.8, False),
    ("CERN OHL v2 Weakly Reciprocal", 67.5, 49.70, 0.8, False),
    ("github.com/DMD486/PowerMUX-54", 67.5, 51.00, 0.8, False),
]
HOLE_CLEAR, PAD_CLEAR = 0.12, 0.3


def _text(board, txt, x, y, size, bold):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    t.SetLayer(pcbnew.B_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(size * (0.2 if bold else 0.15)))
    t.SetMirrored(True)
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    board.Add(t)
    return t


def add_back_silk(board):
    return [_text(board, *line) for line in BACK_LINES]


def _circle(polys, c, r, n=48):
    """Add a circle (as a polygon slightly outside the true circle) to a SHAPE_POLY_SET."""
    r /= math.cos(math.pi / n)
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for k in range(n):
        a = 2 * math.pi * k / n
        ch.Append(int(c.x + r * math.cos(a)), int(c.y + r * math.sin(a)))
    ch.SetClosed(True)
    polys.AddOutline(ch)


def check(board, texts):
    """List every legend line that comes too close to a hole (via, pad or mounting hole) or to a pad's opening in the
    bottom solder mask. Uses the real hole and pad shapes."""
    F = pcbnew.FromMM
    keep_out = pcbnew.SHAPE_POLY_SET()
    for v in board.GetTracks():
        if v.GetClass() == "PCB_VIA":
            _circle(keep_out, v.GetPosition(), v.GetDrillValue() / 2 + F(HOLE_CLEAR))
    for f in board.GetFootprints():
        for p in f.Pads():
            if p.GetDrillSizeX() > 0:
                p.TransformHoleToPolygon(keep_out, F(HOLE_CLEAR), F(0.005), pcbnew.ERROR_OUTSIDE)
            if p.IsOnLayer(pcbnew.B_Mask):
                p.TransformShapeToPolygon(keep_out, pcbnew.B_Mask, F(PAD_CLEAR), F(0.005), pcbnew.ERROR_OUTSIDE)
    keep_out.Simplify()
    edge = board.GetBoardEdgesBoundingBox()
    edge.Inflate(-F(1.0))
    bad = []
    for t in texts:
        ps = pcbnew.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(ps, pcbnew.B_SilkS, 0, F(0.005), pcbnew.ERROR_OUTSIDE)
        hit = ps.CloneDropTriangulation()
        hit.BooleanIntersection(keep_out)
        if hit.OutlineCount():
            bad.append((t.GetText(), "hole or pad"))
        if not edge.Contains(ps.BBox()):
            bad.append((t.GetText(), "edge"))
    return bad


if __name__ == "__main__":
    board = pcbnew.LoadBoard(PCB)
    old = [d for d in board.GetDrawings() if d.GetLayer() == pcbnew.B_SilkS and isinstance(d, pcbnew.PCB_TEXT)]
    for d in old:
        board.Remove(d)
    texts = add_back_silk(board)
    bad = check(board, texts)
    board.Save(PCB)
    print(f"removed {len(old)} old bottom-side text(s), added {len(texts)} legend lines")
    print("clear of every hole, pad and the edge" if not bad else "TOO CLOSE: " + "; ".join(f"{t} ({w})" for t, w in bad))
