import fs from 'fs'; import path from 'path'; import {runProc,TOOLS,B} from './lib.mjs';
const [,, tool, conc, budget, sampleFile, outFile]=process.argv;
const R=B+'/t262/test262'; const CONC=+conc; const BUD=+budget*1000;
const sample=JSON.parse(fs.readFileSync(sampleFile));
const props=new Set(fs.readFileSync(B+'/t262/proposals.txt','utf8').split(/\s+/).filter(Boolean));
const isdraft=t=>t.rel.startsWith('test/staging')||t.features.some(f=>props.has(f));
// deterministic shuffle
let seed=7; const rnd=()=>{seed=(seed*1103515245+12345)%2147483648; return seed/2147483648};
const sh=a=>{a=a.slice(); for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]]} return a};
const main=sh(sample.filter(t=>!isdraft(t))), dr=sh(sample.filter(t=>isdraft(t)));
const seq=[...main.slice(0,1000),...dr.slice(0,200),...main.slice(1000),...dr.slice(200)];
const done=new Set(); if(fs.existsSync(outFile)) for(const l of fs.readFileSync(outFile,'utf8').split('\n')) if(l) done.add(JSON.parse(l).rel);
const H={}; const rd=n=>H[n]??=fs.readFileSync(R+'/harness/'+n,'utf8');
const PRE=`function print(s){console.log(s)}
var $262={gc:function(){},evalScript:function(s){return (0,eval)(s)},global:(typeof globalThis!=='undefined'?globalThis:this),agent:{}};
`;
const T=TOOLS[tool]; const ext=T.ext;
const t0=Date.now(); let idx=0,count=0;
async function worker(w){
  const dir=`${B}/work/t262_${tool.replace(/[^a-z0-9-]/gi,'_')}_${w}`; fs.mkdirSync(dir,{recursive:true});
  if(tool==='js2wasm'){ fs.mkdirSync(dir,{recursive:true}); }
  while(true){
    if(Date.now()-t0>BUD) return; const t=seq[idx++]; if(!t) return; if(done.has(t.rel)) continue;
    const asy=t.flags.includes('async');
    const inc=['assert.js','sta.js',...(asy?['doneprintHandle.js']:[]),...t.includes.filter(i=>i!=='assert.js'&&i!=='sta.js')];
    let body=(t.flags.includes('onlyStrict')?'"use strict";\n':'')+PRE+inc.map(rd).join('\n')+'\n'+fs.readFileSync(R+'/'+t.rel,'utf8')+'\n'+(asy?'':'\nconsole.log("T262_DONE_OK");\n');
    for(const f of fs.readdirSync(dir)) fs.rmSync(path.join(dir,f),{recursive:true,force:true});
    const base='t'; fs.writeFileSync(`${dir}/${base}.${ext}`,body);
    const b0=Date.now(); let st=null,why='';
    if(T.build){ const [c,a]=T.build(base); const r=await runProc(c,a,{cwd:dir,timeout:120000}); if(r.rc!==0||!fs.existsSync(dir+'/'+T.art(base))){st='C';why=r.rc==='timeout'?'compile timeout':(r.err||r.out).slice(-300);} }
    if(!st){ const [c,a]=T.run(base); const r=await runProc(c,a,{cwd:dir,timeout:20000});
      if(r.rc==='timeout'){st='F';why='run timeout';}
      else if(asy){const ok=r.out.includes('Test262:AsyncTestComplete')&&!r.out.includes('Test262:AsyncTestFailure'); st=ok?'P':'F'; why=ok?'':(r.out+r.err).slice(-300);}
      else {const ok=r.rc===0&&r.out.includes('T262_DONE_OK'); st=ok?'P':'F'; why=ok?'':(`rc=${r.rc} `+(r.err||r.out)).slice(-300);} }
    fs.appendFileSync(outFile,JSON.stringify({tool,rel:t.rel,key:t.key,features:t.features,draft:isdraft(t),async_:asy,st,why,secs:(Date.now()-b0)/1000})+'\n'); count++;
  }
}
await Promise.all(Array.from({length:CONC},(_,i)=>worker(i)));
console.log(tool,'ran',count);
