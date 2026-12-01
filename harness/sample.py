import os,re,json,random,sys,collections
R='/tmp/t262/test262'
random.seed(262)
def fm(s):
    m=re.search(r'/\*---(.*?)---\*/',s,re.S)
    y=m.group(1) if m else ''
    def lst(k):
        m=re.search(r'^'+k+r':\s*\[(.*?)\]',y,re.M|re.S)
        if m: return [x.strip() for x in m.group(1).split(',') if x.strip()]
        m=re.search(r'^'+k+r':\s*\n((?:\s+-.*\n?)+)',y,re.M)
        if m: return [l.strip()[1:].strip() for l in m.group(1).splitlines() if l.strip()]
        return []
    return dict(includes=lst('includes'),flags=lst('flags'),features=lst('features'),negative='negative:' in y)
feat_proposals=set(open('/tmp/t262/proposals.txt').read().split()) if os.path.exists('/tmp/t262/proposals.txt') else set()
tests=[]
for d,_,fs in os.walk(R+'/test'):
    for f in fs:
        if not f.endswith('.js') or '_FIXTURE' in f: continue
        p=os.path.join(d,f); rel=p[len(R)+1:]
        if rel.startswith('test/intl402'): continue
        s=open(p,encoding='utf8').read()
        m=fm(s)
        if m['negative'] or any(x in m['flags'] for x in ('module','raw')): continue
        m['rel']=rel; tests.append(m)
print(len(tests),file=sys.stderr)
groups=collections.defaultdict(list)
for t in tests:
    parts=t['rel'].split('/')
    key='/'.join(parts[1:3]) if parts[1] in('built-ins','language','annexB') else parts[1]+('/'+parts[2] if parts[1]=='staging' else '')
    t['key']=key; groups[key].append(t)
K=float(sys.argv[1]) if len(sys.argv)>1 else 0.02
sel=[]
for k,v in sorted(groups.items()):
    n=min(len(v),max(2,round(len(v)*K)))
    sel+=random.sample(v,n)
# draft/proposal extras
byf=collections.defaultdict(list)
for t in tests:
    for f in t['features']:
        if f in feat_proposals: byf[f].append(t)
have={t['rel'] for t in sel}
for f,v in byf.items():
    cur=[t for t in sel if f in t['features']]
    need=max(0,min(30,len(v))-len(cur))
    pool=[t for t in v if t['rel'] not in have]
    for t in random.sample(pool,min(need,len(pool))): sel.append(t); have.add(t['rel'])
json.dump(sel,open('/tmp/t262/sample.json','w'))
print(len(sel),'selected;',len(byf),'proposal features',file=sys.stderr)
