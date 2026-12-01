import json,os,re,math,collections,html,sys
H=os.path.expanduser('~/h'); REPO='/tmp/js-aot-bench'
ORDER=['node','bun-aot','porffor','perry','scriptc','scriptgo','visaljs','oseo','js2wasm','geatsc','quench']
LABEL={'node':'node 22 (JIT baseline)','bun-aot':'bun-aot (canary 1.4.6)','js2wasm':'js2wasm (wasm in node)','geatsc':'geatsc (C++ via g++)'}
data={}
for t in ORDER:
    p=f'{H}/res-{t}.jsonl'
    if os.path.exists(p): data[t]=[json.loads(l) for l in open(p)]
node={r['rel']:r for r in data.get('node',[])}
def wilson(p,n):
    if n==0: return (0,0)
    z=1.96; d=1+z*z/n; c=p+z*z/(2*n); a=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-a)/d,(c+a)/d)
def cnt(rs): 
    c=collections.Counter(r['st'] for r in rs); return c['P'],c['C'],c['F'],len(rs)
def pct(p,n): 
    if not n: return 'n/a'
    lo,hi=wilson(p/n,n); return f'{100*p/n:.1f}% ({100*lo:.0f}-{100*hi:.0f})'
def area(r):
    a=r['rel'].split('/')[1]; return a
def norm(w):
    w=re.sub(r'/tmp/\S+','',w); w=re.sub(r'\d+','N',w); 
    lines=[l.strip() for l in w.replace('\\n','\n').splitlines() if l.strip() and not l.strip().startswith(('at ','Node.js','Bun v','^','~'))]
    return (lines[-1] if lines else w.strip())[:90]
summ={}
for t,rs in data.items():
    P,C,F,n=cnt(rs); nd=[r for r in rs if not r['draft']]; dr=[r for r in rs if r['draft']]
    ref=[node[r['rel']] for r in rs if r['rel'] in node]
    s=dict(n=n,P=P,C=C,F=F,rate=P/n if n else None,ci=wilson(P/n,n) if n else None,
      std=cnt(nd),draft=cnt(dr),node_same=cnt(ref),
      areas={a:cnt([r for r in rs if area(r)==a]) for a in ['language','built-ins','annexB','staging']},
      mean_secs=sum(r['secs'] for r in rs)/n if n else 0,
      why_C=collections.Counter(norm(r['why']) for r in rs if r['st']=='C').most_common(5),
      why_F=collections.Counter(norm(r['why']) for r in rs if r['st']=='F').most_common(5))
    # per feature (drafts)
    pf=collections.defaultdict(list)
    for r in rs:
        if r['draft']:
            fs=[f for f in r['features'] if f in ('decorators','ShadowRealm','import-defer','immutable-arraybuffer','await-dictionary','Temporal','explicit-resource-management','legacy-regexp','source-phase-imports','export-defer','import-text','import-bytes','Iterator.prototype.join','error-stack-accessor','nonextensible-applies-to-private')] or ['staging/'+r['rel'].split('/')[2]]
            for f in fs: pf[f].append(r)
    s['draft_features']={f:cnt(v) for f,v in pf.items()}
    summ[t]=s
json.dump(dict(summary=summ,meta=dict(sample=1097,note='stratified random sample of test262 (tc39/test262 HEAD), intl402/negative/module/raw excluded')),open(f'{H}/test262-summary.json','w'),indent=1,default=list)
# all raw rows
with open(f'{H}/test262-raw.json','w') as o: json.dump({t:rs for t,rs in data.items()},o)
tools=[t for t in ORDER if t in summ]
# markdown
md=['## test262 results','',
'Method: official test262 harness (assert.js, sta.js, per-test includes, async tests via doneprintHandle.js) is prepended to each test, each test is compiled alone to a native binary (or wasm for js2wasm) and run. PASS = exit code 0 and the done marker printed (async tests: Test262:AsyncTestComplete). Tests run in sloppy mode unless flagged onlyStrict (the strict-mode twin of unflagged tests is not run). Excluded: intl402, negative, module and raw tests. $262 is a small stub (gc, evalScript, global); tests needing createRealm, agent or detachArrayBuffer fail for everyone.','',
'This is a sample, not the full suite (about 45,000 tests; each test is a separate compile, 1 to 7 s here). A stratified random sample of 1,097 tests (about 2% of every directory) plus up to 12 tests per proposal feature was fixed first; every tool then ran the same shuffled order for a time budget, so n differs per tool. The 95% Wilson interval is shown in brackets. Draft = tests under test/staging or tagged with a feature that features.txt lists as a proposal (stage 3 and below), and Temporal.','',
'| tool | tested | PASS | compile fail | run fail | pass rate (95% CI) | standard tests | draft tests | node on same tests |','|---|---|---|---|---|---|---|---|---|']
for t in tools:
    s=summ[t]; sd=s['std']; dd=s['draft']; nn=s['node_same']
    md.append(f"| {LABEL.get(t,t)} | {s['n']} | {s['P']} | {s['C']} | {s['F']} | {pct(s['P'],s['n'])} | {pct(sd[0],sd[3])} | {pct(dd[0],dd[3])} | {pct(nn[0],nn[3]) if t!='node' else '-'} |")
md+=['','### By area (PASS / tested)','','| tool | language | built-ins | annexB | staging |','|---|---|---|---|---|']
for t in tools:
    a=summ[t]['areas']; md.append(f"| {LABEL.get(t,t)} | "+' | '.join(f"{a[k][0]}/{a[k][3]}" for k in ['language','built-ins','annexB','staging'])+' |')
feats=sorted({f for t in tools for f in summ[t]['draft_features']})
md+=['','### Draft / experimental features (PASS / tested)','','| feature | '+' | '.join(LABEL.get(t,t) for t in tools)+' |','|---|'+'---|'*len(tools)]
for f in feats:
    md.append(f'| {f} | '+' | '.join((lambda c:f'{c[0]}/{c[3]}' if c[3] else '-')(summ[t]['draft_features'].get(f,(0,0,0,0))) for t in tools)+' |')
md+=['','### Most common failure causes (first error line, numbers normalized)','']
for t in tools:
    if t=='node': continue
    s=summ[t]; md.append(f"- **{LABEL.get(t,t)}**")
    for k,v in s['why_C'][:3]: md.append(f"  - compile fail x{v}: `{k}`")
    for k,v in s['why_F'][:3]: md.append(f"  - run fail x{v}: `{k}`")
md.append('')
open(f'{H}/t262-section.md','w').write('\n'.join(md))
# html
E=html.escape
def tbl(head,rows):
    return '<div class="tablewrap"><table>\n<tr>'+''.join(f'<th>{E(h)}</th>' for h in head)+'</tr>\n'+'\n'.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'\n</table></div>'
h=['<h2 id="test262">test262 results (sampled)</h2>']
h.append('<p>Official test262 harness prepended to each test, each test compiled alone and run (js2wasm: compiled to wasm and run in node). PASS = exit 0 plus the done marker (async tests: <code>Test262:AsyncTestComplete</code>). Sloppy mode unless the test is flagged onlyStrict. Excluded: intl402, negative, module and raw tests. A small <code>$262</code> stub is provided; tests that need createRealm, agent or detachArrayBuffer fail for everyone.</p>')
h.append('<p><strong>This is a sample, not the full suite.</strong> test262 has about 45,000 tests and each one is a separate native compile (1 to 7 s on this 2 vCPU box). A fixed stratified random sample of 1,097 tests (about 2% of every directory) plus up to 12 tests per proposal feature was shuffled once; every tool ran the same order for a time budget, so the tested count differs per tool. Intervals are 95% Wilson. Draft = test/staging or a feature that test262 lists as a proposal (stage 3 and below), plus Temporal.</p>')
h.append('<div class="stacked">')
for t in tools:
    s=summ[t]; n=s['n'] or 1
    h.append(f'<div class="stack-row"><span class="bar-label">{E(t)}</span><span class="stack-track"><span class="seg sp" style="width:{100*s["P"]/n:.1f}%"></span><span class="seg sc" style="width:{100*s["C"]/n:.1f}%"></span><span class="seg sf" style="width:{100*s["F"]/n:.1f}%"></span></span><span class="bar-val">{s["P"]}/{s["n"]}</span></div>')
h.append('</div><div class="legend"><span class="lg sp"></span>pass<span class="lg sc"></span>compile fail<span class="lg sf"></span>run fail</div>')
rows=[]
for t in tools:
    s=summ[t]; sd=s['std']; dd=s['draft']; nn=s['node_same']
    rows.append([E(LABEL.get(t,t)),s['n'],s['P'],s['C'],s['F'],E(pct(s['P'],s['n'])),E(pct(sd[0],sd[3])),E(pct(dd[0],dd[3])),E(pct(nn[0],nn[3])) if t!='node' else '-'])
h.append(tbl(['tool','tested','PASS','compile fail','run fail','pass rate (95% CI)','standard tests','draft tests','node on same tests'],rows))
h.append('<h3>By area (PASS / tested)</h3>')
h.append(tbl(['tool','language','built-ins','annexB','staging'],[[E(LABEL.get(t,t))]+[f"{summ[t]['areas'][k][0]}/{summ[t]['areas'][k][3]}" for k in ['language','built-ins','annexB','staging']] for t in tools]))
h.append('<h3>Draft / experimental features (PASS / tested)</h3>')
def cell(c):
    if not c[3]: return '<td class="na">-</td>'
    cls='ok' if c[0]==c[3] else ('bad' if c[0]==0 else '')
    return f'<td class="{cls}">{c[0]}/{c[3]}</td>'
rows=''
for f in feats:
    rows+=f'<tr><td>{E(f)}</td>'+''.join(cell(summ[t]['draft_features'].get(f,(0,0,0,0))) for t in tools)+'</tr>\n'
h.append('<div class="tablewrap"><table>\n<tr><th>feature</th>'+''.join(f'<th>{E(t)}</th>' for t in tools)+'</tr>\n'+rows+'</table></div>')
h.append('<h3>Most common failure causes</h3><ul>')
for t in tools:
    if t=='node': continue
    s=summ[t]; items=''.join(f'<li>compile fail x{v}: <code>{E(k)}</code></li>' for k,v in s['why_C'][:3])+''.join(f'<li>run fail x{v}: <code>{E(k)}</code></li>' for k,v in s['why_F'][:3])
    h.append(f'<li><strong>{E(LABEL.get(t,t))}</strong><ul>{items}</ul></li>')
h.append('</ul>')
open(f'{H}/t262-section.html','w').write('\n'.join(h)+'\n')
print({t:(summ[t]['n'],summ[t]['P']) for t in tools})
