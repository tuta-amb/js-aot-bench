#!/bin/sh
. /root/jsbench/env.sh
cd /root/jsbench/run
echo "phase2: quench-jit perf start $(date +%H:%M:%S)" >> runperf_status.log
node perf.mjs /root/jsbench/run/perf.json quench-jit "hello,fib,mandel,sieve,strings,nbody,poly,app,asyncp,lib_acorn,lib_dayjs,lib_lodash,lib_marked" 3 >> runperf_status.log 2>&1
echo "phase2: t262 resume start $(date +%H:%M:%S)" >> runperf_status.log
for spec in "bun-aot 6 1800" "scriptc 6 1800" "perry 6 1800" "scriptgo 6 1800" "porffor 6 1800" "visaljs 6 1800" "js2wasm 6 1800" "oseo-js 6 1800" "quench-jit 6 1800"; do
  set -- $spec
  node t262.mjs $1 $2 $3 /root/jsbench/t262/sample-big.json /root/jsbench/run/t262-$1.jsonl >> /root/jsbench/run/t262-driver.log 2>&1
  echo "phase2: t262 $1 done $(date +%H:%M:%S) lines=$(wc -l < /root/jsbench/run/t262-$1.jsonl)" >> runperf_status.log
done
echo "phase2: ALLDONE $(date +%H:%M:%S)" >> runperf_status.log
