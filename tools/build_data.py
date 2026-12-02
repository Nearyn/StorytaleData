# Construit Data.lua a partir du dump SQL de classic-db (CMaNGOS, GPLv3) :
#   zcat ClassicDB_*.sql.gz > db.sql && python3 tools/build_data.py db.sql
import re,sys,collections
def tuples(s):
    # parse "(...),(...)" respecting quotes
    out=[];i=0;n=len(s)
    while i<n:
        if s[i]=='(':
            i+=1;row=[];cur='';q=False
            while True:
                c=s[i]
                if q:
                    if c=='\\': cur+=s[i+1]; i+=2; continue
                    if c=="'": q=False
                    else: cur+=c
                else:
                    if c=="'": q=True
                    elif c==',': row.append(cur);cur=''
                    elif c==')': row.append(cur);break
                    else: cur+=c
                i+=1
            out.append(row)
        i+=1
    return out
T=collections.defaultdict(list)
for line in open(sys.argv[1] if len(sys.argv)>1 else 'db.sql',encoding='utf-8',errors='replace'):
    m=re.match(r"INSERT INTO `(\w+)` VALUES (.*);\s*$",line,re.S)
    if m and m.group(1) in ('creature','creature_template','creature_movement','creature_movement_template'):
        T[m.group(1)]+=tuples(m.group(2))
flags={int(r[0]):int(r[16]) for r in T['creature_template']}
names={int(r[0]):r[1] for r in T['creature_template']}
spawn={}
ground=collections.defaultdict(list); npcs=collections.defaultdict(list)
for r in T['creature']:
    g,i,mp=int(r[0]),int(r[1]),int(r[2]); x,y,z=map(float,r[4:7]); mv=int(r[11]); sd=float(r[10])
    spawn[g]=(i,mp)
    inter=flags.get(i,0)!=0
    if inter: npcs[i].append((mp,x,y,z))
    # (tous les PNJ fixes comptent : dans une boutique, ils sont sur le meme plancher que le joueur)
    ground[mp].append((x,y,z))
for r in T['creature_movement']:
    g=int(r[0]); 
    if g not in spawn: continue
    i,mp=spawn[g]; x,y,z=map(float,r[2:5]); ground[mp].append((x,y,z))
    if flags.get(i,0): npcs[i].append((mp,x,y,z))
ent_maps=collections.defaultdict(set)
for g,(i,mp) in spawn.items(): ent_maps[i].add(mp)
for r in T['creature_movement_template']:
    i=int(r[0]); x,y,z=map(float,r[3:6])
    for mp in ent_maps.get(i,()):
        ground[mp].append((x,y,z))
        if flags.get(i,0): npcs[i].append((mp,x,y,z))
print({m:len(v) for m,v in ground.items() if len(v)>1000}, len(npcs), sum(len(v) for v in npcs.values()))

ground,npcs=dict(ground),dict(npcs)
L=["-- Storytale Heights : altitudes des PNJ et points au sol connus (WoW Classic), pour la camera de",
   "-- conversation de Storytale. Donnees tirees de la base classic-db du projet CMaNGOS (GPLv3).",
   "local G, N = {}, {}", "StorytaleHeightsData = { g = G, n = N, cell = 16 }"]
for mp,pts in sorted(ground.items()):
    vox=set((round(x),round(y),round(z*5)) for x,y,z in pts)
    cells=collections.defaultdict(list)
    for x,y,z in vox: cells[(x//16,y//16)].append(f"{x} {y} {z}")
    L.append(f"G[{mp}] = {{")
    for (cx,cy),v in sorted(cells.items()):
        L.append(f"[{(cx+2000)*4000+(cy+2000)}]=\"{';'.join(v)}\",")
    L.append("}")
for i,sp in sorted(npcs.items()):
    v=sorted(set((mp,round(x),round(y),round(z*5)) for mp,x,y,z in sp))
    L.append(f"N[{i}]=\"{';'.join(f'{a} {b} {c} {d}' for a,b,c,d in v)}\"")
open('Data.lua','w').write("\n".join(L)+"\n")
