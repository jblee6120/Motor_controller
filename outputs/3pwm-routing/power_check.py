"""KiCad 10 Python, geometry only. Does not save the PCB."""
from pathlib import Path
import pcbnew as p, csv, math,collections
D=Path(__file__).resolve().parent
file=next((D/'board').glob('*.kicad_pcb'))
b=p.LoadBoard(str(file))
edges=[q for q in b.GetDrawings() if q.GetLayer()==p.Edge_Cuts]
points=[v for q in edges for v in [q.GetStart(),q.GetEnd()]]
extents=[(min(getattr(v,i)for v in points),max(getattr(v,i)for v in points)) for i in 'xy']
assert extents==[(51000000,89000000)]*2
print('Edge.Cuts centerlines (nm)',extents)
print('layers' ,b.GetCopperLayerCount(),'drawing bounds with strokes mm',b.GetBoardEdgesBoundingBox().GetWidth()/1e6,b.GetBoardEdgesBoundingBox().GetHeight()/1e6)
def test(b):
 b.BuildConnectivity();c=b.GetConnectivity()
 for n,src,goals in [('V+','J1.P','Q1.8 Q3.8 Q5.8 U1.1 U4.4 C15.2'),('GNDPWR','J1.N','R6.2 R9.2 R12.2 U4.41 NT1.1'),('GND','NT1.2','U3.15 U4.32 C17.1 C18.1')]:
  f,pin=src.split('.');q=next(k for k in b.FindFootprintByReference(f).Pads() if k.GetNumber()==pin)
  assert q.GetNetname()==n
  a=[p.Cast_to_PAD(j) for j in c.GetConnectedItems(q) if j.Type()==q.Type()]
  ids={k.GetParentFootprint().GetReference()+'.'+k.GetNumber() for k in a}
  print(src,n,'pads',len(a),' '.join(x+('=YES' if x in ids else '=NO')for x in goals.split()))
test(b)
zs=[(z,z.GetFilledPolysList(z.GetLayer()))for z in b.Zones() if z.GetLayer() in [p.In1_Cu,p.In4_Cu]]
cnt=collections.defaultdict(collections.Counter)
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):continue
 n=t.GetNetname()
 if n in ('GND','V+','GNDPWR','+3V','+5V'):continue
 a=t.GetStart();d=t.GetEnd()-a;l=t.GetLength()/1e6;steps=max(1,math.ceil(l/.05))
 ref=p.In1_Cu if t.GetLayer() in (p.F_Cu,p.In2_Cu) else p.In4_Cu
 r=cnt[(n,b.GetLayerName(t.GetLayer()),b.GetLayerName(ref))]
 for i in range(steps):
  k=(i+.5)/steps;v=p.VECTOR2I(round(a.x+k*d.x),round(a.y+k*d.y))
  key=next((z.GetNetname()for z,poly in zs if z.GetLayer()==ref and poly.Contains(v)),'gap')
  r[key]+=l/steps
with open(D/'reference.csv','w',encoding='utf-8-sig',newline='')as h:
 w=csv.writer(h);cols=['GND','GNDPWR','+3V','V+','gap'];w.writerow(['net','signal','reference','length_mm']+cols)
 for key,r in sorted(cnt.items()):w.writerow([*key,round(sum(r.values()),3),*[round(r[k],3)for k in cols]])
for threshold in (.5,3):
 b=p.LoadBoard(str(file))
 for t in list(b.GetTracks()):
  if not isinstance(t,p.PCB_VIA) and t.GetWidth()<threshold*1e6:b.Delete(t)
 print('frozen copper, removed segments under',threshold,'mm');test(b)
