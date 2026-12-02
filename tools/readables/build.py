import json,re,os
J=lambda n: json.load(open('/tmp/db/%s.json'%n))
pt={int(r['entry']):r for r in J('page_text')}
go=J('gameobject_template'); it=J('item_template')
MAT={'2':'Stone','3':'Marble','4':'Silver','5':'Bronze'}
def clean(t):
    t=t.replace('\r\n','\n').replace('\r','\n').replace('$B','\n').replace('$b','\n')
    return t.strip()
books=[]  # (kind,id,title,firstpage,material)
for g in go:
    if g['type']=='9' and g['data0'] not in ('0',''):
        books.append(('o',int(g['entry']),g['name'],int(g['data0']),MAT.get(g['data2'])))
for i in it:
    if i.get('PageText','0') not in ('0',''):
        books.append(('i',int(i['entry']),i['name'],int(i['PageText']),MAT.get(i.get('PageMaterial','0'))))
def chain(p):
    out=[]; seen=set()
    while p and p in pt and p not in seen:
        seen.add(p); out.append(p); p=int(pt[p]['next_page'] or 0)
    return out
# un livre par (titre, premiere page) ; les objets et objets portes qui le partagent y sont rattaches
B={}; owners={'i':{},'o':{}}
for kind,oid,title,first,mat in books:
    pages=chain(first)
    if not pages: continue
    key=(title,first)
    if key not in B: B[key]={'t':title,'p':pages,'m':mat}
    elif mat and not B[key]['m']: B[key]['m']=mat
    owners[kind][oid]=key
order=sorted(B.keys(), key=lambda k:(k[0].lower(),k[1]))
idx={k:n+1 for n,k in enumerate(order)}
used=sorted({p for k in order for p in B[k]['p']})
json.dump({'order':[list(k) for k in order],'B':{f'{k[0]}\t{k[1]}':B[k] for k in order},'owners':{a:{str(o):list(k) for o,k in d.items()} for a,d in owners.items()},'used':used},open('/tmp/db/model.json','w'))
print('books',len(order),'pages',len(used),'objects',len(owners['o']),'items',len(owners['i']))
