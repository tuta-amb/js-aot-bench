#!/bin/sh
. /root/jsbench/env.sh
cd /root/jsbench/run
i=0
while [ $i -lt 60 ]; do
  i=$((i+1))
  node perf.mjs /root/jsbench/run/perf.json "node,bun-run,bun-compile,bun-aot,porffor,perry,scriptc,scriptgo,oseo,oseo-js,visaljs,js2wasm,quench" "hello,fib,mandel,sieve,strings,nbody,poly,app,asyncp,lib_acorn,lib_dayjs,lib_lodash,lib_marked" 3 >> /root/jsbench/run/perf.log 2>&1 && break
  echo "runperf: pass $i ended abnormally, resuming in 10s" >> /root/jsbench/run/perf.log
  sleep 10
done
echo "runperf: loop finished after $i passes" >> /root/jsbench/run/perf.log
