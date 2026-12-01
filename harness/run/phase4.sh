#!/bin/sh
. /root/jsbench/env.sh
cd /root/jsbench/run
deadline=$(date -d '2026-12-02 03:00:00 GMT' +%s)
echo "phase4: full-suite extension start $(date +%H:%M:%S), deadline 03:00 GMT" >> runperf_status.log
for tool in scriptc scriptgo node visaljs js2wasm bun-aot perry porffor oseo-js quench-jit; do
  now=$(date +%s); rem=$((deadline-now-120))
  if [ $rem -le 0 ]; then echo "phase4: deadline reached before $tool" >> runperf_status.log; break; fi
  tries=0
  while [ $tries -lt 40 ]; do
    tries=$((tries+1))
    now=$(date +%s); rem=$((deadline-now-120)); [ $rem -le 0 ] && break
    node t262.mjs $tool 6 $rem /root/jsbench/t262/sample-full.json /root/jsbench/run/t262-$tool.jsonl >> /root/jsbench/run/t262-driver.log 2>&1 && break
    echo "phase4: $tool pass $tries interrupted, resuming" >> runperf_status.log; sleep 10
  done
  echo "phase4: $tool stopped $(date +%H:%M:%S) lines=$(wc -l < /root/jsbench/run/t262-$tool.jsonl)" >> runperf_status.log
done
echo "phase4: ALLDONE $(date +%H:%M:%S)" >> runperf_status.log
