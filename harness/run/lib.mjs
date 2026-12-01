import {spawn,spawnSync} from 'child_process'; import fs from 'fs'; import path from 'path';
export const B='/root/jsbench';
export function runProc(cmd,args,{cwd,timeout=60000,env}={}) {
  return new Promise(res=>{
    const t0=performance.now(); let out='',err='',peak=0,done=false,timedOut=false;
    const capkb=(typeof timeout==='object'?0:0)||0;
    const useCap=!arguments[2]||arguments[2].cap!==false; const kb=(arguments[2]&&arguments[2].capkb)||((args||[]).some(a=>String(a).includes('j2run'))?50331648:10485760);
    const sc=useCap?['sh',['-c','ulimit -v '+kb+'; exec "$@"','sh',cmd,...args]]:[cmd,args];
    const p=spawn(sc[0],sc[1],{cwd,env:env||process.env,stdio:['ignore','pipe','pipe']});
    p.stdout.on('data',d=>{ if(out.length<20000) out+=d }); p.stderr.on('data',d=>{ if(err.length<20000) err+=d });
    const poll=setInterval(()=>{ try{ const s=fs.readFileSync(`/proc/${p.pid}/status`,'utf8'); const m=/VmHWM:\s+(\d+)/.exec(s); if(m) peak=Math.max(peak,+m[1]); }catch{} },3);
    const to=setTimeout(()=>{timedOut=true; try{process.kill(-p.pid,'SIGKILL')}catch{}; p.kill('SIGKILL')},timeout);
    p.on('close',(rc,sig)=>{ clearInterval(poll); clearTimeout(to); res({rc:timedOut?'timeout':(rc===null?'sig:'+sig:rc),wall:(performance.now()-t0)/1000,rss:peak/1024,out,err,timeout:timedOut}); });
    p.on('error',e=>{ clearInterval(poll); clearTimeout(to); res({rc:'spawn',wall:0,rss:0,out:'',err:String(e),timeout:false}); });
  });
}
const J2=B+'/run/j2run.mjs';
// tool table: given src dir files (js/ts), prog name, work dir -> {build:[cmd,args]|null, run:[cmd,args], art, pre?}
export const TOOLS={
 'node':      {ext:'js', build:null, run:(p)=>['node',[p+'.js']], art:(p)=>p+'.js'},
 'bun-run':   {ext:'js', build:null, run:(p)=>['bun',[p+'.js']], art:(p)=>p+'.js'},
 'bun-compile': {ext:'js', build:(p)=>['bun',['build','--compile',p+'.js','--outfile','out']], run:()=>['./out',[]], art:()=>'out'},
 'bun-aot':   {ext:'js', build:(p)=>['bun',['build','--compile','--aot',p+'.js','--outfile','out']], run:()=>['./out',[]], art:()=>'out'},
 'porffor':   {ext:'js', build:(p)=>['porf',['native',p+'.js','-o','out']], run:()=>['./out',[]], art:()=>'out'},
 'perry':     {ext:'ts', build:(p)=>['perry',['compile',p+'.ts','-o','out']], run:()=>['./out',[]], art:()=>'out'},
 'scriptc':   {ext:'ts', build:(p)=>['scriptc',['build',p+'.ts','-o','out']], run:()=>['./out',[]], art:()=>'out'},
 'scriptgo':  {ext:'ts', build:(p)=>['scriptgo',['build',p+'.ts','-o','out']], run:()=>['./out',[]], art:()=>'out'},
 'oseo':      {ext:'ts', build:(p)=>['oseo',['build',p+'.ts','-o','out']], run:()=>['sh',['-c','ulimit -v 6291456; exec ./out']], art:()=>'out'},
 'oseo-js':   {ext:'js', build:(p)=>['oseo',['build',p+'.js','-o','out']], run:()=>['sh',['-c','ulimit -v 6291456; exec ./out']], art:()=>'out'},
 'visaljs':   {ext:'js', build:(p)=>['visaljs',['build',p+'.js','-o','out']], run:()=>['./out',[]], art:()=>'out'},
 'js2wasm':   {ext:'ts', build:(p)=>['js2wasm',[p+'.ts','-o','.','--target','node']], run:(p)=>['node',['--experimental-wasm-imported-strings',J2,'.',p]], art:(p)=>p+'.wasm'},
 'quench':    {ext:'js', build:(p)=>['quench',['--build-aot',p+'.js','-o','out']], run:()=>['./out',[]], art:()=>'out'},
 'quench-jit':{ext:'js', build:null, run:(p)=>['quench',[p+'.js']], art:(p)=>p+'.js'},
};
