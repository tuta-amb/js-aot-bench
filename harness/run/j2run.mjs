import fs from 'fs'; import path from 'path'; import {pathToFileURL} from 'url';
const dir=process.argv[2], name=process.argv[3];
const {createImports}=await import(pathToFileURL(path.join(dir,name+'.imports.js')).href);
const imp=createImports();
const {instance}=await WebAssembly.instantiate(fs.readFileSync(path.join(dir,name+'.wasm')),imp);
if(imp.setExports) imp.setExports(instance.exports);
const e=instance.exports; const f=e.main||e._start||e.run||e.default;
if(f) f();
