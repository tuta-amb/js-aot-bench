#!/usr/bin/env python3
"""Build report.md, index.html, results.json from data/ (perf.json, feat.json, t262-<tool>.jsonl).
Usage: python3 harness/build_site.py  (run from repo root)"""
import json,os,re,math,collections,html,datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=R+'/data'
E=html.escape
perf=json.load(open(D+'/perf.json')); feat=json.load(open(D+'/feat.json'))
proposals=set(open(R+'/harness/proposals.txt').read().split())
HOST=set(open(R+'/harness/hosthook.txt').read().split())
TOTAL=45063
ORDER=['node','bun-run','bun-compile','bun-aot','porffor','perry','scriptc','scriptgo','visaljs','js2wasm','oseo','oseo-js','quench','quench-jit']
BASE={'node','bun-run','bun-compile'}
LABEL={'node':'node 22 (JIT baseline)','bun-run':'bun run (JIT baseline)','bun-compile':'bun --compile (JIT, not AOT)','bun-aot':'bun-aot (canary 1.4.6)',
 'js2wasm':'js2wasm (wasm in node)','oseo':'oseo (TS input)','oseo-js':'oseo (JS input)','quench':'quench (AOT, --build-aot)','quench-jit':'quench (JIT mode)'}
L=lambda t:LABEL.get(t,t)
SHORT={'bun-aot':'bun-aot','js2wasm':'js2wasm','oseo-js':'oseo (js)','quench-jit':'quench-jit','bun-compile':'bun-compile'}
PROGS=['hello','fib','mandel','sieve','strings','nbody','poly','app','asyncp','lib_lodash','lib_marked','lib_acorn','lib_dayjs']
# ---------- test262 data
T262={}
for t in ORDER:
    p=f'{D}/t262-{t}.jsonl'
    if os.path.exists(p):
        d={}
        for l in open(p):
            try: r=json.loads(l)
            except Exception: continue
            d[r['rel']]=r
        if d: T262[t]=d
def wilson(k,n):
    if not n: return (0,0)
    p=k/n; z=1.96; d=1+z*z/n; c=p+z*z/(2*n); a=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return ((c-a)/d,(c+a)/d)
def cnt(rs):
    c=collections.Counter(r['st'] for r in rs); return (c['P'],c['C'],c['F'],len(rs))
def pct(c):
    P,_,_,n=c
    if not n: return 'n/a'
    lo,hi=wilson(P,n); return f'{100*P/n:.1f}% ({100*lo:.1f}-{100*hi:.1f})'
def area(r):
    a=r['rel'].split('/')[1]; return a if a in('language','built-ins','annexB','staging') else 'other'
def norm(w):
    w=re.sub(r'/\S+','',w or ''); w=re.sub(r'\d+','N',w)
    ls=[l.strip() for l in w.replace('\\n','\n').splitlines() if l.strip() and not l.strip().startswith(('at ','Node.js','Bun v','^','~'))]
    return (ls[-1] if ls else w.strip())[:90]
def inter(tools):
    s=None
    for t in tools:
        k=set(T262[t]); s=k if s is None else s&k
    return s or set()
# ---------- perf cells
def cell(t,pg):
    c=perf.get(f'perf|{t}|{pg}')
    if not c: return ('n/a','na',None)
    b=c['build']; r=c.get('run')
    if b['rc']!=0: return ('build fail','bad',None)
    if not r: return ('n/a','na',None)
    if r.get('timeout'): return ('timeout','bad',None)
    if r['rc']!=0: return (f"crash rc={r['rc']}",'bad',None)
    if r.get('correct') is False: return (f"{r['wall']:g}s WRONG OUT",'bad',None)
    return (f"{r['wall']:.3f}s / {r['rss']:.0f}MB" if r['wall']<10 else f"{r['wall']:.2f}s / {r['rss']:.0f}MB",'ok',r['wall'])
def fsize(x): return f'{x/1e6:.2f} MB'
def bt(pg,t):
    c=perf.get(f'perf|{t}|{pg}')
    if not c or c['build']['rc']!=0: return 'fail' if c else 'n/a'
    return f"{c['build']['wall']:.1f}s"
def bs(pg,t):
    c=perf.get(f'perf|{t}|{pg}')
    if not c or c['build']['rc']!=0: return 'n/a'
    return fsize(c['build']['size'])
# ---------- block model
B=[]  # (kind, ...)
def h2(i,t): B.append(('h2',i,t))
def h3(i,t): B.append(('h3',i,t))
def p(t): B.append(('p',t))
def li(items): B.append(('ul',items))
def table(head,rows,cls=None): B.append(('table',head,rows,cls))
def stacked(rows,legend=True): B.append(('stacked',rows))
def charts(cs): B.append(('charts',cs))
today=datetime.date.today().isoformat()
ntests=sum(len(v) for v in T262.values())
tools_perf=[t for t in ORDER if any(k.startswith(f'perf|{t}|') for k in perf)]
h2('synopsis','Synopsis: which one to use')
p("tl;dr: porffor for correctness and small binaries, bun-aot for speed, perry for TypeScript-native output. Numbers below are from this run; test262 is the same 9,867-test intersection for every row (Comparison C).")
table(['tool','t262','feat','fib','poly','size'],[
['porffor','93.8%','63','1.84s','6.69s','2.2MB'],
['bun-aot','91.4%','62','0.49s','0.15s','70MB'],
['perry','88.0%','59','0.90s','3.33s','11MB'],
['visaljs','81.7%','50','0.95s','8.29s','0.4MB'],
['node (JIT)','91.1%','53','2.08s','0.62s','n/a']])
p("Columns: t262 = test262 pass rate; feat = feature snippets passed of 68; fib and poly = run time; size = app binary size.")
li(["porffor (best correctness): 93.8% test262 vs node 91.1%, 63/68 feature snippets, 0.21 MB hello and 2.15 MB app, 2-3 MB RAM on most programs. Costs: slowest builds (17.2s for the app), fib 1.84s, poly 6.69s, and 2 of 4 library builds failed.",
"bun-aot (fastest): fib 0.49s, poly 0.15s, asyncp 0.009s, 91.4% test262, 0.3s builds. Costs: 69 MB binaries, canary 1.4.6 only (stable 1.4.5 has no AOT), experimental.",
"perry (TypeScript-native): 88.0% test262, 59/68 features, mandel 0.23s, 0.01 MB hello. Costs: 3 of 4 library builds failed, needed shims, the most compile errors.",
"The rest: visaljs 81.7% test262, poly 8.3s, but builds all 4 libraries. js2wasm is 49.1% and not viable. scriptc and scriptgo are typed subsets and score 0% test262 by design. quench and oseo are broken."])
p("Machine: 8 vCPU, 16 GB RAM (plus a temporary 8 GB swapfile that stayed essentially unused), x86_64 Debian 13, node v22.23.5. Run 2026-12-01 to 2026-12-02. Everything was re-run on this one box so the numbers are consistent with each other. Performance is the best of 3 runs (wall seconds / peak RSS), measured while the box was otherwise idle (before the test262 runs started). Outputs are checked against the Bun JIT output for each program.")
p("Prebuilt releases were used where they exist. Where a tool needs clang, a shim around zig cc (pip ziglang) was used for scriptc, scriptgo and perry (with a libunwind built from zig's bundled sources for perry); oseo used its own zig 0.16; visaljs ran with its OpenSSL feature disabled (NOOPENSSL=1); quench was built from source with two small patches (see Caveats). The shims and patches are in the repo under harness/.")
p("Note on authorship: this page and the harness were produced with AI assistance and may contain mistakes. The benchmark programs and feature snippets were rewritten for this run (the originals were lost), so they are new, not the same files as in the first version of this report.")
h2('not-covered-honest-gaps','Not covered (honest gaps)')
li(["geatsc: measured in the first version of this report (g++ stood in for clang++) but not re-run here, because rebuilding it needs a system compiler toolchain this box does not have and installing one would be a system change. Its old numbers are not carried over, so the comparison stays consistent.",
"Blue (bluejs.dev): site returned nothing, repo is GUI-focused. Not benchmarked. AssemblyScript: different language (typed subset to Wasm). Not benchmarked.",
"Feature tests are 68 small snippets of my own (ES2015 to ES2025, TC39 drafts, dynamic features), each printing PASS inside try/catch. They are not test262; test262 is its own section below.",
"Libraries (lodash, marked, acorn, dayjs) were bundled to one ESM file with rolldown first, then compiled. Direct node_modules resolution was not tested.",
"test262 coverage differs per compiler (each test is a separate compile). Pass rates are compared only on the intersection of test IDs that every compiler in the table ran. Per-compiler coverage is listed separately."])
# perf
h2('performance-wall-time-peak-rss','Performance (wall time / peak RSS)')
rows=[];cls=[]
for t in tools_perf:
    cs=[cell(t,pg) for pg in PROGS]; rows.append([L(t)]+[c[0] for c in cs]); cls.append(['']+[c[1] for c in cs])
table(['tool']+PROGS,rows,cls)
p("Programs: hello (startup), fib(40), mandelbrot 1600x1200, sieve 5x10M plus 2M array work, strings, nbody, poly (class hierarchy dispatch), app (small mixed app), asyncp (promises/async), and lib_* = bundled npm library workloads (lodash groupBy/chain/cloneDeep on 200k items, marked 3000 renders, acorn parse 10x, dayjs 50k formats). Compile and run each had a time limit; a run killed for memory or time shows as crash/timeout. All spawned processes were memory-capped (ulimit 10 GB) after oseo binaries ate all RAM in an earlier attempt.")
h3('wall-time-charts','Wall time by program (log scale, correct runs only; gray = JIT baselines)')
cs=[]
for pg in PROGS:
    items=[(t,cell(t,pg)[2]) for t in tools_perf]; items=[(t,w) for t,w in items if w is not None]
    if not items: continue
    lo=min(w for _,w in items); hi=max(w for _,w in items)
    bars=[]
    for t,w in sorted(items,key=lambda x:x[1]):
        wd=8 if hi<=lo*1.0001 else 8+92*(math.log(max(w,1e-9))-math.log(max(lo,1e-9)))/(math.log(hi)-math.log(lo))
        bars.append((SHORT.get(t,t),wd,f'{w:.3f}s' if w<10 else f'{w:.1f}s',t in BASE))
    cs.append((pg,bars))
charts(cs)
h2('binary-size-and-build-time','Binary size and build time')
rows=[[L(t),bs('hello',t),bs('app',t),bt('hello',t),bt('app',t)] for t in tools_perf if t not in('node','bun-run')]
table(['tool','hello size','app size','build time hello','build time app'],rows)
p("Build times were measured on an idle box. scriptc and oseo cache precompiled runtimes after the first build, so repeat builds are fast. Large bun sizes are the embedded runtime. quench builds are slow (tens of seconds even for fib) because its AOT pipeline invokes cargo/rustc per program.")
# features
h2('feature-spec-coverage-68-snippets','Feature / spec coverage (68 snippets)')
p("P = compiled and printed PASS, C = compile failed, F = compiled but wrong output or crashed at run time. Node is the reference; it fails the draft proposals it does not implement.")
ftools=[t for t in ORDER if any(k.startswith(f'feat|{t}|') for k in feat)]
names=sorted({k.split('|',2)[2] for k in feat})
rows=[]
for t in ftools:
    c=collections.Counter(feat[f'feat|{t}|{n}']['st'] for n in names if f'feat|{t}|{n}' in feat)
    rows.append([L(t),f"{sum(c.values())}/{len(names)}",c['P'],c['C'],c['F']])
table(['tool','tested','PASS','compile fail','run fail'],rows,[['','','','bad','bad']]*len(rows))
stacked([(SHORT.get(L(t),t),[ (collections.Counter(feat[f'feat|{t}|{n}']['st'] for n in names if f'feat|{t}|{n}' in feat)[k]) for k in 'PCF'],len(names)) for t in ftools])
h3('per-feature-matrix','Per-feature matrix')
rows=[];cls=[]
for n in names:
    rows.append([n]+[feat.get(f'feat|{t}|{n}',{}).get('st','-') for t in ftools]); cls.append(['']+['m-'+{'P':'p','C':'c','F':'f','-':'nt'}[feat.get(f'feat|{t}|{n}',{}).get('st','-')] for t in ftools])
table(['feature']+[SHORT.get(t,t) for t in ftools],rows,cls)
p("Per-snippet failure reasons are in data/feat.json.")
# test262
h2('test262','test262 (official suite, sampled per compiler)')
p("Method: the official test262 harness (assert.js, sta.js, per-test includes, doneprintHandle.js for async tests) is prepended to each test; each test is compiled alone to a native binary (js2wasm: to wasm, run in node) and run. PASS = exit 0 plus the done marker for async tests. Sloppy mode unless the test is marked onlyStrict. Excluded: intl402 (3,405 tests), negative-syntax tests, module tests and raw tests, which leaves 45,063 applicable tests out of 53,823 files (test262 commit 380d42b7). Draft and experimental proposal tests (staging, decorators, ShadowRealm, Temporal and similar) are included. The harness only provides a minimal $262 (gc, evalScript, global, an empty agent), so tests that need $262.createRealm, detachArrayBuffer, agent, IsHTMLDDA or the atomics helper fail for every compiler, node included; the 'excl. host-hook tests' column drops them (list in harness/hosthook.txt).")
p("Each compile is a separate process of 0.3 to 21 s, so the full 45,063 tests per compiler (about 500 CPU-hours in total) did not fit in the time budget. Every compiler ran the same fixed shuffled order of the full applicable suite, so each compiler's coverage is a random prefix of that order, and the pass rates carry a 95% Wilson confidence interval (in parentheses). A first stratified sample (seed 262, 6% of every directory plus up to 30 tests per proposal feature) was used earlier; the numbers below come from the shuffled full-suite order.")
h3('t262-coverage','Coverage per compiler (own test set)')
rows=[]
for t in [x for x in ORDER if x in T262]:
    rs=list(T262[t].values()); c=cnt(rs); ms=sum(r['secs'] for r in rs)/len(rs)
    rows.append([L(t),f'{c[3]:,}',f'{100*c[3]/TOTAL:.1f}%',c[0],c[1],c[2],pct(c),f'{ms:.1f}s'])
table(['tool','tests run','% of suite','PASS','compile fail','run fail','pass rate (95% CI)','mean s/test'],rows)
p("Rates in this table are on each compiler's own test set, so they are not directly comparable across rows. Use the intersection tables below to compare.")
GROUPS=[('A','All compilers with a full-size run, baseline included',['node','scriptc','scriptgo','porffor','perry','bun-aot','visaljs','js2wasm']),
        ('B','Leading compilers (no baseline), larger intersection',['porffor','perry','bun-aot','visaljs','js2wasm']),
        ('C','Leading compilers without js2wasm (js2wasm has the smallest coverage), baseline included',['node','porffor','perry','bun-aot','visaljs'])]
SUM={}
for gid,gname,gt in GROUPS:
    gt=[t for t in gt if t in T262]
    if len(gt)<2: continue
    S=inter(gt)
    if not S: continue
    h3('t262-group-'+gid.lower(),f'Comparison {gid}: {gname} (same {len(S):,} tests for every row)')
    rows=[];stk=[]
    for t in gt:
        rs=[T262[t][k] for k in S]; c=cnt(rs); nd=cnt([r for r in rs if not r['draft']]); dr=cnt([r for r in rs if r['draft']])
        ar={a:cnt([r for r in rs if area(r)==a]) for a in ['language','built-ins','annexB','staging']}
        nh=cnt([r for r in rs if r['rel'] not in HOST]); rows.append([L(t),c[0],c[1],c[2],pct(c),pct(nd),pct(nh),f'{dr[0]}/{dr[3]}']); stk.append((SHORT.get(t,t),[c[0],c[1],c[2]],c[3]))
        SUM.setdefault(gid,{})[t]=dict(n=c[3],P=c[0],C=c[1],F=c[2],std=nd,draft=dr,areas=ar)
    table(['tool','PASS','compile fail','run fail','pass rate (95% CI)','standard tests','excl. host-hook tests','draft tests PASS/tested'],rows)
    stacked(stk)
    rows=[[L(t)]+[f"{SUM[gid][t]['areas'][a][0]}/{SUM[gid][t]['areas'][a][3]}" for a in ['language','built-ins','annexB','staging']] for t in gt]
    table(['tool','language','built-ins','annexB','staging'],rows)
    if gid=='B' or (gid=='A' and 'B' not in [g[0] for g in GROUPS]):
        pf=collections.defaultdict(lambda:collections.defaultdict(list))
        for t in gt:
            for k in S:
                r=T262[t][k]
                if r['draft']:
                    for f in r['features']:
                        if f in proposals: pf[f][t].append(r)
        if pf:
            rows=[]
            for f in sorted(pf):
                rows.append([f]+[ (lambda c:f'{c[0]}/{c[3]}' if c[3] else '-')(cnt(pf[f].get(t,[]))) for t in gt])
            B.append(('p',f'Draft / experimental proposal features on the same {len(S):,} tests (PASS / tested); only features with tests in the intersection appear.'))
            table(['feature']+[SHORT.get(t,t) for t in gt],rows)
h3('t262-fail','Most common failure causes (own test set, first error line, numbers normalized)')
items=[]
for t in [x for x in ORDER if x in T262 and x!='node']:
    rs=list(T262[t].values())
    wc=collections.Counter(norm(r['why']) for r in rs if r['st']=='C').most_common(3)
    wf=collections.Counter(norm(r['why']) for r in rs if r['st']=='F').most_common(3)
    sub=[f'compile fail x{v}: {k}' for k,v in wc]+[f'run fail x{v}: {k}' for k,v in wf]
    items.append((L(t),sub))
B.append(('nested',items))
h2('per-tool-notes','Per-tool notes')
li(["bun-aot (canary 1.4.6): oven-sh/bun. bun compile; docs call AOT experimental. Only in canary 1.4.6 (stable 1.4.5 has no AOT). Output embeds the Bun runtime without JIT. bun --compile and bun run are shown as JIT references.",
"porffor: porffor.dev, alpha 27. JS to C to native. Own engine semantics, no JIT. Claims 76.8% of 1,295 npm packages compile.",
"perry: PerryTS/perry, Rust + LLVM, TS/JS to native via SWC and LLVM. Needed the zig shim and a libunwind link here.",
"scriptc: vercel-labs/scriptc, experimental, statically typed TS subset to native (LLVM). Fast to compile, rejects dynamic code at build time.",
"scriptgo: pilotworks/scriptgo, v0.1.0-alpha.7, Go + LLVM IR, TS only. Its README claims 4,154 test262 passes (23.6% of attempted) on a 25k subset (project's own claim, not re-measured).",
"oseo: dahlia/oseo v0.1.0, compiles functions to native via C and zig. Binaries from fib, mandel and similar ran away with memory (see Caveats), so every oseo run is memory-capped.",
"visaljs: invisal/visaljs v0.0.11, JS to C to native; Express/Next.js focus.",
"js2wasm: loopdive/js2 v0.71.0, JS/TS to WasmGC, early research prototype; README claims 88.1% standalone test262 (project's own claim). Wall times include loading node.",
"quench: source build (Rust). AOT mode (--build-aot) passes most feature snippets but fails 11 of 13 performance programs with an object-records limit (2^30) in the whole-program build; JIT mode runs but gave wrong output or timed out. Built with LTO off and a link-flag patch (documented deviations)."])
h2('caveats-observed','Caveats observed')
li(["Memory incident: an early attempt with 6 parallel test workers plus a quench build ran the box out of memory and forced a reboot; after that a temporary swapfile, a RAM watchdog and per-process memory caps were added. oseo fib binaries consumed 16 GB plus swap before the cap was added.",
"Three hung porffor-spawned zig clang processes held 3 of 8 test workers for 2 to 4 hours before they were noticed; a reaper (harness/run/reaper.sh) now kills compiler children older than 10 minutes. This reduced porffor's effective throughput during that period.",
"Loads above the core count during bun-aot and js2wasm test262 runs come from those tools using several threads per compile; the other compilers were single-threaded per compile.",
"quench (JIT mode) fails every test262 test at run time (every test ends in a Rust panic, so 0 of 45,063; its feature snippets also crash; its 0% is a tool failure here, not a measurement of spec conformance. oseo (JS input) only reached 3,087 tests and is listed in the coverage table only. "
"scriptc and scriptgo reject the untyped JavaScript of the test262 harness at compile time (scriptgo even with // @ts-nocheck: 'any type is not supported in native subset'), so their test262 pass rate is 0% by construction, not by a runner bug. They are typed-TypeScript-subset compilers.",
"scriptgo, oseo and js2wasm show wrong output, crashes or timeouts on several programs (see the table); these may be real tool limits or consequences of the shims used.",
"Peak RSS is sampled every 3 ms from /proc, so very short runs can show 0 MB (below the sampling resolution).",
"js2wasm: the first pass of its run/test262 measurements failed with WebAssembly out-of-memory errors caused by the 10 GB virtual-memory cap this harness put on every process (wasm reserves large virtual areas). The cap was raised to 48 GB for js2wasm runs, the four affected performance cells and the affected test262 results were re-run, and the numbers here are the re-runs.",
"Compiler shims (zig cc as gcc/clang, libunwind, NOOPENSSL for visaljs, quench source patches) may change binary sizes and speeds for those tools. The patches are in harness/patches and harness/bin."])
h2('data','Data')
B.append(('links',[('results.json','raw performance and feature results plus test262 summaries'),('data/','raw per-test test262 results (jsonl per compiler), perf.json, feat.json'),('report.md','the report as markdown'),('harness/','runner scripts, compiler shims, quench patches, benchmark programs, this generator'),('https://github.com/tuta-amb/js-aot-bench','this repo')]))
# ---------- render md
md=['# JS/TS AOT compiler benchmark report','']
for b in B:
    k=b[0]
    if k=='h2': md+=['',f'## {b[2]}','']
    elif k=='h3': md+=['',f'### {b[2]}','']
    elif k=='p': md+=[b[1],'']
    elif k=='ul': md+=[f'- {x}' for x in b[1]]+['']
    elif k=='nested':
        for n,sub in b[1]:
            md.append(f'- **{n}**'); md+= [f'  - {s}' for s in sub]
        md.append('')
    elif k=='links': md+=[f'- [{a}]({a}) - {d}' if not a.startswith('http') else f'- {a} - {d}' for a,d in b[1]]+['']
    elif k=='table':
        head,rows=b[1],b[2]
        md.append('| '+' | '.join(map(str,head))+' |'); md.append('|'+'---|'*len(head))
        for r in rows: md.append('| '+' | '.join(str(c) for c in r)+' |')
        md.append('')
    elif k in('stacked','charts'): pass
open(R+'/report.md','w').write('\n'.join(md)+'\n')
# ---------- render html
head=open(R+'/harness/site-head.html').read()
def slug(t): return re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-')
out=[]
tiles=[(len([t for t in tools_perf]),'compiler configs + baselines'),(len(PROGS),'benchmark programs'),(len(names),'feature snippets'),(f'{ntests:,}','test262 test runs'),('2026-12-01','run date')]
body=['<div class="tiles">'+''.join(f'<div class="tile"><div class="tile-n">{n}</div><div class="tile-l">{l}</div></div>' for n,l in tiles)+'</div>']
def stk_html(rows):
    o=['<div class="stacked">']
    for n,vals,tot in rows:
        tot=tot or 1
        o.append(f'<div class="stack-row"><span class="bar-label">{E(n)}</span><span class="stack-track"><span class="seg sp" style="width:{100*vals[0]/tot:.1f}%"></span><span class="seg sc" style="width:{100*vals[1]/tot:.1f}%"></span><span class="seg sf" style="width:{100*vals[2]/tot:.1f}%"></span></span><span class="bar-val">{vals[0]}/{tot}</span></div>')
    o.append('</div><div class="legend"><span class="lg sp"></span>pass<span class="lg sc"></span>compile fail<span class="lg sf"></span>run fail</div>')
    return ''.join(o)
for b in B:
    k=b[0]
    if k=='h2': body.append(f'<h2 id="{b[1]}">{E(b[2])}</h2>')
    elif k=='h3': body.append(f'<h3 id="{b[1]}">{E(b[2])}</h3>')
    elif k=='p': body.append(f'<p>{E(b[1])}</p>')
    elif k=='ul': body.append('<ul>'+''.join(f'<li>{E(x)}</li>' for x in b[1])+'</ul>')
    elif k=='nested': body.append('<ul>'+''.join(f'<li><strong>{E(n)}</strong><ul>'+''.join(f'<li><code>{E(s)}</code></li>' for s in sub)+'</ul></li>' for n,sub in b[1])+'</ul>')
    elif k=='links': body.append('<ul class="data-links">'+''.join(f'<li><a href="{E(a)}">{E(a)}</a> - {E(d)}</li>' for a,d in b[1])+'</ul>')
    elif k=='table':
        head_,rows,cls=b[1],b[2],b[3]
        o=['<div class="tablewrap"><table>','<tr>'+''.join(f'<th>{E(str(h))}</th>' for h in head_)+'</tr>']
        for i,r in enumerate(rows):
            o.append('<tr>'+''.join(f'<td class="{(cls[i][j] if cls else "")}">{E(str(c))}</td>' for j,c in enumerate(r))+'</tr>')
        o.append('</table></div>'); body.append('\n'.join(o))
    elif k=='stacked': body.append(stk_html(b[1]))
    elif k=='charts':
        o=['<div class="charts">']
        for title,bars in b[1]:
            o.append(f'<div class="chart" role="img" aria-label="wall time for {E(title)}"><div class="chart-title">{E(title)}</div>')
            for n,wd,v,base in bars:
                o.append(f'<div class="bar-row"><span class="bar-label">{E(n)}</span><span class="bar-track"><span class="bar{" base" if base else ""}" style="width:{wd:.1f}%"></span></span><span class="bar-val">{v}</span></div>')
            o.append('</div>')
        o.append('</div>'); body.append('\n'.join(o))
nav=[('performance-wall-time-peak-rss','Performance'),('wall-time-charts','Charts'),('binary-size-and-build-time','Size &amp; build'),('feature-spec-coverage-68-snippets','Features'),('test262','test262'),('per-tool-notes','Tools'),('caveats-observed','Caveats'),('not-covered-honest-gaps','Gaps'),('data','Data')]
page=head+'\n</head>\n<body>\n<header>\n<span class="t">JS AOT bench</span>\n<nav>\n'+'\n'.join(f'<a href="#{i}">{t}</a>' for i,t in nav)+'\n</nav>\n</header>\n<main>\n<h1>JS/TS AOT compiler benchmark report</h1>\n'+'\n'.join(body)+f'\n</main>\n<footer>\nMeasured 2026-12-01 to 2026-12-02 on one 8 vCPU / 16 GB x86_64 Linux box, node v22.23.5, best of 3 for performance. Produced with AI assistance; may contain mistakes. Numbers are from one box; treat them as directional.\n</footer>\n</body>\n</html>\n'
page=page.replace('</head>\n</head>','</head>')
open(R+'/index.html','w').write(page)
json.dump(dict(perf=perf,feat=feat,test262_summary={g:v for g,v in SUM.items()},test262_coverage={t:len(v) for t,v in T262.items()},generated=today),open(R+'/results.json','w'))
print('ok',{t:len(v) for t,v in T262.items()})
