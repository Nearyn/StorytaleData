import json,re,os
from collections import defaultdict
M=json.load(open('/tmp/db/model.json'))
J=lambda n: json.load(open('/tmp/db/%s.json'%n))
pt={int(r['entry']):r for r in J('page_text')}
order=[tuple(k) for k in M['order']]; B={tuple(k.split('\t',1)[0:1])+(int(k.split('\t',1)[1]),):v for k,v in M['B'].items()}
idx={k:n+1 for n,k in enumerate(order)}
def clean(t):
    t=t.replace('\r\n','\n').replace('\r','\n').replace('$B','\n').replace('$b','\n')
    return re.sub(r'[ \t]+\n','\n',t).strip()
def lq(s):
    return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\0','')+'"'
OUT='/tmp/db/out'; os.makedirs(OUT,exist_ok=True)
L=['-- Storytale : tous les ecrits du jeu (livres, lettres, plaques), pour la bibliotheque complete.',
   '-- Genere depuis les donnees du jeu. Ne pas modifier a la main.',
   'StorytaleReadables = { books = {']
for k in order:
    b=B[k]; parts=['t = '+lq(b['t']),'p = { '+', '.join(map(str,b['p']))+' }']
    if b['m']: parts.append('m = '+lq(b['m']))
    L.append('\t[%d] = { %s },'%(idx[k],', '.join(parts)))
L.append('}, pages = {')
for p in M['used']:
    L.append('\t[%d] = %s,'%(p,lq(clean(pt[p]['text']))))
L.append('}, items = {')
for o,k in sorted(M['owners']['i'].items(), key=lambda x:int(x[0])): L.append('\t[%s] = %d,'%(o,idx[(k[0],k[1])]))
L.append('}, objects = {')
for o,k in sorted(M['owners']['o'].items(), key=lambda x:int(x[0])): L.append('\t[%s] = %d,'%(o,idx[(k[0],k[1])]))
L.append('} }')
open(OUT+'/Readables.lua','w').write('\n'.join(L)+'\n')
# traductions
ptl=defaultdict(dict)
for r in J('acore_page_text_locale'): ptl[r['locale']][int(r['ID'])]=r['Text']
itl=defaultdict(dict)
for r in J('acore_item_template_locale'):
    if r['Name']: itl[r['locale']][int(r['ID'])]=r['Name']
gol=defaultdict(dict)
for r in J('acore_gameobject_template_locale'):
    if r['name']: gol[r['locale']][int(r['entry'])]=r['name']
stats={}
for loc in ('frFR','deDE','esES','esMX','ruRU','zhCN','zhTW','koKR','itIT','ptBR'):
    titles={}
    for kind,src in (('i',itl[loc]),('o',gol[loc])):
        for o,k in M['owners'][kind].items():
            n=idx[(k[0],k[1])]
            if int(o) in src and n not in titles: titles[n]=src[int(o)]
    pages={p:ptl[loc][p] for p in M['used'] if p in ptl[loc] and ptl[loc][p]}
    stats[loc]=(len(titles),len(pages))
    if not pages and not titles: continue
    L=['-- Storytale : traduction des ecrits (%s). Generee, ne pas modifier a la main.'%loc,
       'if GetLocale() ~= "%s" then return end'%loc,
       'StorytaleReadablesLocale = { titles = {']
    for n in sorted(titles): L.append('\t[%d] = %s,'%(n,lq(titles[n])))
    L.append('}, pages = {')
    for p in sorted(pages): L.append('\t[%d] = %s,'%(p,lq(clean(pages[p]))))
    L.append('} }')
    open(OUT+'/Readables_%s.lua'%loc,'w').write('\n'.join(L)+'\n')
print('books',len(order),'pages',len(M['used']))
for loc,(t,p) in stats.items(): print(loc,'titles',t,'pages',p,'/',len(M['used']))
