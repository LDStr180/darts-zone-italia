"""Dai dump JSONL del database ai file pubblici in data/. Esporta solo i campi elencati: mai giocate, note o colonne extra del foglio.
Uso: python3 -I tools/build.py --out data --matches F --edits F --modus F --modcls F --meta F [--chunks F F ...]
Senza --chunks l'archivio storico esistente resta com'è."""
import argparse,json,os
ap=argparse.ArgumentParser()
ap.add_argument('--out',required=True)
for k in('matches','edits','modus','modcls','meta'):ap.add_argument('--'+k,nargs='+',required=True)
ap.add_argument('--chunks',nargs='+')
a=ap.parse_args()
def load(fs):
    d={}
    for f in fs:
        for l in open(f,encoding='utf-8'):
            if l.strip().startswith('{'):
                x=json.loads(l);d[x['id']]=x['data']
    return d
def row(r):
    r=['' if v is None else str(v) for v in (r or [])]+['']*24
    o=r[:8]+['',r[9]]
    return o+['']*13+[r[23]] if r[23] else o
def pick(x,ks):return {k:x[k] for k in ks if k in x}
def save(n,o):
    p=os.path.join(a.out,n);t=p+'.tmp'
    with open(t,'w',encoding='utf-8') as f:json.dump(o,f,ensure_ascii=False,separators=(',',':'))
    os.replace(t,p);print(n,os.path.getsize(p))
meta=load(a.meta);st=meta.get('stato',{})
E={}
for k,e in load(a.edits).items():
    o={'v':{c:v for c,v in (e.get('v') or {}).items() if c in('0','1','2','3','4','5','6','7','9','23')}}
    if isinstance(e.get('qh'),list):o['qh']=[pick(q,('t','q','b')) for q in e['qh'] if isinstance(q,dict)]
    E[k]=o
live={'matches':{k:{'ts':m.get('ts',0),'c':m.get('c',''),'rows':[{'r':row(x.get('r'))} for x in m['rows'][:2]]} for k,m in load(a.matches).items() if isinstance(m.get('rows'),list)},
 'edits':E,
 'comp':{r['k']:r['c'] for r in meta.get('programma',{}).get('rows',[]) if r.get('k') and r.get('c')},
 'stato':pick(st,('ts','ts2','tsM')),
 'modus':{k:pick(m,('id','ev','wk','gr','d','t','p1','p2','l1','l2','a1','a2','t1','t2','c1','c2')) for k,m in load(a.modus).items()},
 'modcls':{k:pick(m,('ev','wk','gr','ts','rows')) for k,m in load(a.modcls).items()}}
assert live['matches'] and live['edits'],'dump vuoti: non pubblico'
old=os.path.join(a.out,'live.json')
if os.path.exists(old):
    with open(old,encoding='utf-8') as f:o=json.load(f)
    for k in('matches','edits','modus','modcls'):
        assert len(live[k])>=.95*len(o.get(k,{})),f'{k}: {len(live[k])} documenti contro {len(o[k])} già online, dump incompleto: non pubblico'
save('live.json',live)
if a.chunks:
    c=load(a.chunks);save('archivio.json',[[x['i'],row(x['r'])] for k in sorted(c) for x in c[k].get('rows',[]) if x and isinstance(x.get('r'),list)])
