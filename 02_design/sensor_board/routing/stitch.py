import pcbnew, sys
p = sys.argv[1]; b = pcbnew.LoadBoard(p); MM = pcbnew.FromMM
gnd = b.FindNet("GND")
for x, y in [tuple(map(float, s.split(","))) for s in sys.argv[2:]]:
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y))); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3))
    v.SetNet(gnd); b.Add(v)
b.Save(p)
