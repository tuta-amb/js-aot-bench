import fs from 'fs'; import path from 'path'; import {runProc,TOOLS,B} from './lib.mjs';
const [,, outFile, toolsArg, progsArg, nrunsArg]=process.argv;
const tools=toolsArg.split(','); const progs=progsArg.split(','); const NR=+(nrunsArg||3);
const res=fs.existsSync(outFile)?JSON.parse(fs.readFileSync(outFile)):{};
const expected={};
for(const prog of progs){
  const isLib=prog.startsWith('lib_');
  const src= isLib? `${B}/libs/${prog}.js` : null;
  // expected from node
  const nd=`${B}/work/node/${prog}`; fs.mkdirSync(nd,{recursive:true});
  if(isLib) fs.copyFileSync(src,nd+'/'+prog+'.js'); else fs.copyFileSync(`${B}/bench/js/${prog}.js`,nd+'/'+prog+'.js');
  const e=await runProc('node',[prog+'.js'],{cwd:nd,timeout:120000}); expected[prog]=e.out.trim();
  for(const tool of tools){
    const T=TOOLS[tool]; const key=`perf|${tool}|${prog}`; if(res[key]) continue;
    const dir=`${B}/work/${tool.replace(/[^a-z0-9-]/gi,'_')}/${prog}`; fs.rmSync(dir,{recursive:true,force:true}); fs.mkdirSync(dir,{recursive:true});
    const f=isLib?(T.ext==='ts'?null:src):`${B}/bench/${T.ext}/${prog}.${T.ext}`;
    if(isLib&&T.ext==='ts') fs.copyFileSync(src,`${dir}/${prog}.ts`); else fs.copyFileSync(f,`${dir}/${prog}.${T.ext}`);
    let build={rc:0,wall:0,size:0,err:''};
    if(T.build){ const [c,a]=T.build(prog); const r=await runProc(c,a,{cwd:dir,timeout:300000}); build={rc:r.rc,wall:+r.wall.toFixed(2),size:0,err:(r.err||r.out).slice(-300)}; }
    const art=path.join(dir,T.art(prog)); try{build.size=fs.statSync(art).size}catch{ if(build.rc===0&&T.build) build.rc='noartifact' }
    let run=null;
    if(build.rc===0){
      const runs=[]; for(let i=0;i<NR;i++){ const [c,a]=T.run(prog); const r=await runProc(c,a,{cwd:dir,timeout:60000}); runs.push(r); if(r.rc!==0) break; }
      const ok=runs.filter(r=>r.rc===0); const best=(ok.length?ok:runs).reduce((a,b)=>a.wall<b.wall?a:b);
      const correct=ok.length>0 && best.out.trim()===expected[prog];
      run={wall:+best.wall.toFixed(3),rss:+best.rss.toFixed(1),rc:best.rc,timeout:best.timeout,out:correct?null:best.out.slice(0,200),err:best.err.slice(-200),n:runs.length,correct};
    }
    res[key]={build,run}; fs.writeFileSync(outFile,JSON.stringify(res,null,1));
    console.log(key,build.rc,build.wall,build.size,run&&run.correct,run&&run.wall,run&&run.rss);
  }
}
