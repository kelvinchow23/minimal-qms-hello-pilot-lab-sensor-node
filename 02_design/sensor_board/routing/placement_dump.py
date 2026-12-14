"""placement_dump.py: dump the board's top-side pads, outline and footprints to JSON for placement_check.py.
Run with KiCad's python: "C:/Program Files/KiCad/10.0/bin/python.exe" placement_dump.py BOARD.kicad_pcb OUT.json
"""
import json, sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); f = lambda v: round(v / 1e6, 4)
out = {"edge": [], "fps": []}
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        arc = d.GetShape() == pcbnew.SHAPE_T_ARC
        out["edge"].append([d.GetShape(), f(d.GetStart().x), f(d.GetStart().y), f(d.GetEnd().x), f(d.GetEnd().y),
                            f(d.GetCenter().x) if arc else 0, f(d.GetCenter().y) if arc else 0])
for fp in b.GetFootprints():
    if fp.GetLayer() != pcbnew.F_Cu:
        continue
    pads = []
    for p in fp.Pads():
        if not p.IsOnLayer(pcbnew.F_Cu):
            continue
        poly = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(poly, pcbnew.F_Cu, 0, pcbnew.FromMM(0.01), pcbnew.ERROR_INSIDE)
        o = poly.Outline(0)
        pads.append({"n": p.GetNumber(), "net": p.GetNetname().split("/")[-1], "pts": [(f(o.CPoint(i).x), f(o.CPoint(i).y)) for i in range(o.PointCount())]})
    cy = fp.GetCourtyard(pcbnew.F_CrtYd); bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
    out["fps"].append({"ref": fp.GetReference(), "val": fp.GetValue(), "x": f(fp.GetPosition().x), "y": f(fp.GetPosition().y),
                       "rot": fp.GetOrientationDegrees(), "bb": [f(bb.GetLeft()), f(bb.GetTop()), f(bb.GetRight()), f(bb.GetBottom())], "pads": pads})
json.dump(out, open(sys.argv[2], "w"), indent=0)
print(len(out["fps"]), "footprints")
