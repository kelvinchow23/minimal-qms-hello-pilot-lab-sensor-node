"""List tracks that run bare inside a footprint's own solder-mask opening (a mask shape drawn in the footprint, as the
BMP581's one opening round all its pads) within 0.35 mm of a pad of another net: bare copper there can be bridged to
that pad by solder. A pad's own exit and a link between two neighbouring pads of one net are not listed.
   python.exe mask_check.py <board.kicad_pcb>"""
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
n = 0
for f in b.GetFootprints():
    for g in f.GraphicalItems():
        if g.GetLayer() not in (pcbnew.F_Mask, pcbnew.B_Mask):
            continue
        cu = pcbnew.F_Cu if g.GetLayer() == pcbnew.F_Mask else pcbnew.B_Cu
        poly = pcbnew.SHAPE_POLY_SET()
        g.TransformShapeToPolygon(poly, g.GetLayer(), 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
        pads = pcbnew.SHAPE_POLY_SET()
        for p in f.Pads():
            p.TransformShapeToPolygon(pads, cu, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
        for t in b.GetTracks():
            if t.Type() != pcbnew.PCB_TRACE_T or t.GetLayer() != cu:
                continue
            ts = pcbnew.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(ts, cu, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
            ts.BooleanIntersection(poly)
            ts.BooleanSubtract(pads)
            area = ts.Area() / 1e12
            near = []
            for q in f.Pads():
                if q.GetNetCode() == t.GetNetCode():
                    continue
                zone = pcbnew.SHAPE_POLY_SET()
                q.TransformShapeToPolygon(zone, cu, pcbnew.FromMM(0.35), pcbnew.FromMM(0.005), pcbnew.ERROR_OUTSIDE)
                hit = ts.CloneDropTriangulation()
                hit.BooleanIntersection(zone)
                if hit.Area() > 0:
                    near.append(q)
            if area > 0.03 and near:  # a pad's straight exit crosses the 0.095 mm between pad end (Bosch land pattern) and opening edge: 0.024 mm2
                n += 1
                print("  %s: %s track %.2f,%.2f to %.2f,%.2f, %.3f mm2 bare inside the opening" % (
                    f.GetReference(), t.GetNetname(), t.GetStart().x / 1e6, t.GetStart().y / 1e6,
                    t.GetEnd().x / 1e6, t.GetEnd().y / 1e6, area))
print("bare tracks next to another net's pad inside a footprint's mask opening: %d" % n)
