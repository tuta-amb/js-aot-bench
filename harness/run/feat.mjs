import fs from 'fs'; import path from 'path'; import {runProc,TOOLS,B} from './lib.mjs'; import {S} from './snips.mjs';
const [,, outFile, toolsArg, concArg]=process.argv; const CONC=+(concArg||2);
const res=fs.existsSync(outFile)?JSON.parse(fs.readFileSync(outFile)):{};
for(const tool of toolsArg.split(',')){
  const T=TOOLS[tool]; const names=Object.keys(S).filter(n=>!res[`feat|${tool}|${n}`]); let i=0;
  const worker=async w=>{ const dir=`${B}/work/feat_${tool.replace(/[^a-z0-9-]/gi,'_')}_${w}`; fs.mkdirSync(dir,{recursive:true});
    while(i<names.length){ const n=names[i++]; for(const f of fs.readdirSync(dir)) fs.rmSync(path.join(dir,f),{recursive:true,force:true});
      fs.writeFileSync(`${dir}/t.${T.ext}`,S[n]); let st,why='';
      if(T.build){ const [c,a]=T.build('t'); const r=await runProc(c,a,{cwd:dir,timeout:600000}); if(r.rc!==0||!fs.existsSync(dir+'/'+T.art('t'))){st='C';why=r.rc==='timeout'?'compile timeout':(r.err||r.out).split('\n').filter(l=>l.trim()).slice(0,3).join(' / ').slice(-250);} }
      if(!st){ const [c,a]=T.run('t'); const r=await runProc(c,a,{cwd:dir,timeout:20000}); const ok=r.rc===0&&r.out.trim()==='PASS'; st=ok?'P':'F'; why=ok?'':(r.rc==='timeout'?'run timeout':`rc=${r.rc} `+(r.err||r.out).split('\n').filter(l=>l.trim()).slice(0,2).join(' / ').slice(0,250)); }
      res[`feat|${tool}|${n}`]={st,why}; fs.writeFileSync(outFile,JSON.stringify(res,null,1)); } };
  await Promise.all(Array.from({length:CONC},(_,w)=>worker(w))); console.log('feat done',tool);
}
