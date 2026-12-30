"""Run with KiCad 10 Python after CLI DRC, using paths relative to the project."""
import pcbnew as p
from pathlib import Path
import csv,json,collections,re,xml.etree.ElementTree as ET
O=Path(__file__).resolve().parent;H=O/'board'
def save(f,h,r):
 with (O/(f+'.csv')).open('w',encoding='utf-8-sig',newline='')as s:
  a=csv.writer(s);a.writerow(h.split('|'));a.writerows(r)
def read(f):
 x=ET.parse(f)
 return {q.get('ref'):(q.findtext('value'),q.findtext('footprint'))for q in x.findall('.//comp')},{(v.get('ref'),v.get('pin')):q.get('name').replace('/PWM-Pad','{slash}PWM-Pad') for q in x.findall('.//net') for v in q}
old=read(O/'baseline.xml')
c,pins=read(O/'netlist.xml');assert old==(c,pins)
b=p.LoadBoard(str(next(H.glob('*.kicad_pcb'))));assert b.GetCopperLayerCount()==6
fs={f.GetReference():f for f in b.GetFootprints()}
assert set(c)=={k for k in fs if not fs[k].IsBoardOnly()}
assert len(fs)==145
pn={};places=[]
for k,f in sorted(fs.items()):
 v=f.GetPosition();places.append([k,f.GetValue(),f.GetLayerName(),round(v.x/1e6-70,6),round(v.y/1e6-70,6),f.GetOrientationDegrees(),f.IsDNP(),f.IsBoardOnly(),f.GetPath().AsString()])
 if k not in c:continue
 assert f.GetValue()==c[k][0] and str(f.GetFPID().GetLibItemName())==c[k][1].split(':')[-1]
 for q in f.Pads():
  if q.GetNumber():
   key=(k,q.GetNumber());assert pins.get(key,'')==q.GetNetname(),key
   if key in pins:pn[key]=q.GetNetname()
assert pn==pins
save('position_review','Ref|Value|Side|OffsetX_mm|OffsetY_mm|Angle_deg|DNP|BoardOnly|Path',places)
v=json.load(open(O/'drc.json'));assert not v['schematic_parity']
todo=[];count=collections.Counter()
objects={q.m_Uuid.AsString():q.GetNetname()for q in list(b.GetTracks())+list(b.Zones())+[q for f in b.GetFootprints() for q in f.Pads()]}
for j in v['unconnected_items']:
 a,z=j['items'];net=objects[a['uuid']];count[net]+=1
 todo.append([net,*[q for i in [a,z]for q in (i['description'],i['pos']['x'],i['pos']['y'])]])
save('open_connections','Net|From|X1|Y1|To|X2|Y2',sorted(todo))
stats=collections.defaultdict(collections.Counter);layers=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
for t in b.GetTracks():
 st=stats[t.GetNetname()]
 if isinstance(t,p.PCB_VIA):st['vias']+=1
 else:st[b.GetLayerName(t.GetLayer())]+=t.GetLength()/1e6;st['seg']+=1
save('nets','Net|미연결|선분|비아|F_mm|In1_mm|In2_mm|In3_mm|In4_mm|B_mm',[[n,count[n],stats[n]['seg'],stats[n]['vias'],*[round(stats[n][k],3)for k in layers]]for n in sorted(set(pins.values()))])
print('parts',len(c),'pins',len(pins),'nets',len(set(pins.values())),'board',len(fs),'surfaces',collections.Counter(f.GetLayerName()for f in fs.values()))
print('segments',sum(z['seg']for z in stats.values()),'vias',sum(z['vias']for z in stats.values()),'zones',len(b.Zones()))
print('DRC',collections.Counter(q['type']for q in v['violations']),'unconnected',len(todo),'nets',len(count),'parity',len(v['schematic_parity']))
print(count)
