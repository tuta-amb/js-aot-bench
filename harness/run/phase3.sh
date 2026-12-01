#!/bin/sh
. /root/jsbench/env.sh
cd /root/jsbench/run
echo "phase3: topup start $(date +%H:%M:%S)" >> runperf_status.log
for spec in "bun-aot 6 20000" "perry 6 20000" "porffor 6 20000" "visaljs 6 20000" "js2wasm 6 20000" "oseo-js 6 20000" "quench-jit 6 20000"; do
  set -- $spec
  n=$(wc -l < /root/jsbench/run/t262-$1.jsonl 2>/dev/null || echo 0)
  if [ "$n" -ge 2997 ]; then echo "phase3: $1 already complete" >> runperf_status.log; continue; fi
  node t262.mjs $1 $2 $3 /root/jsbench/t262/sample-big.json /root/jsbench/run/t262-$1.jsonl >> /root/jsbench/run/t262-driver.log 2>&1
  echo "phase3: t262 $1 done $(date +%H:%M:%S) lines=$(wc -l < /root/jsbench/run/t262-$1.jsonl)" >> runperf_status.log
done
echo "phase3: ALLDONE $(date +%H:%M:%S)" >> runperf_status.log
