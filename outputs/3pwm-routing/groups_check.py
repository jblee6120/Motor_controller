from pathlib import Path
import os,pcbnew as p,collections,csv
O=Path(__file__).resolve().parent;L=O/'board'
b=p.LoadBoard(str(next(L.glob('*pcb'))));b.BuildConnectivity();c=b.GetConnectivity()
seen=set();groups=[];counts=collections.Counter()
for f in b.GetFootprints():
 for q in f.Pads():
  n=q.GetNetname()
  if not n or n.startswith('unconnected-')or q.m_Uuid.AsString()in seen:continue
  pads=[p.Cast_to_PAD(j)for j in c.GetConnectedItems(q) if j.Type()==q.Type()]
  seen.update(t.m_Uuid.AsString()for t in pads);counts[n]+=1
  groups.append([n,counts[n],len(pads),' '.join(sorted(set(t.GetParentFootprint().GetReference()+'.'+t.GetNumber()for t in pads)))])
with (O/'groups.csv').open('w',encoding='utf-8-sig',newline='')as s:
 a=csv.writer(s);a.writerow(['Net','그룹','물리패드','부품.핀']);a.writerows(sorted(groups))
print('Split pads',[(k,v)for k,v in counts.items() if v>1])
for n in ['V+','GNDPWR']:
 print(n,'connector and bridge same component',any(k==n and 'J1.'in pads and (('Q1.'in pads and 'Q3.'in pads and 'Q5.'in pads) if n=='V+' else ('R6.'in pads and 'R9.'in pads and 'R12.'in pads)) for k,i,num,pads in groups))
print('width distribution in mm',collections.Counter(round(t.GetWidth()/1e6,4)for t in b.GetTracks() if not isinstance(t,p.PCB_VIA)))
print('Via centers in pad (2D shape hit, includes EP)');inside=collections.Counter()
for f in b.GetFootprints():
 for q in f.Pads():
  if q.GetDrillSize().x:continue
  for t in b.GetTracks():
   if isinstance(t,p.PCB_VIA) and q.HitTest(t.GetPosition()):inside[(f.GetReference(),q.GetNumber(),t.GetNetname())]+=1
print(inside)
print('Pad via hits',sum(inside.values()))
assert not any(v>1 for v in counts.values())
