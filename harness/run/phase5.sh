#!/bin/sh
. /root/jsbench/env.sh
cd /root/jsbench/run
deadline=$(date -d '2026-12-02 03:00:00 GMT' +%s)
log(){ echo "phase5: $* at $(date +%H:%M:%S)" >> runperf_status.log; }
runtool(){ tool=$1; bud=$2
  t=0
  while [ $t -lt 80 ]; do t=$((t+1))
    now=$(date +%s); rem=$((deadline-now-60)); [ $rem -le 0 ] && { log "deadline cut during $tool"; return; }
    [ $bud -gt $rem ] && bud=$rem
    node t262.mjs $tool 8 $bud /root/jsbench/t262/sample-full.json /root/jsbench/run/t262-$tool.jsonl >> /root/jsbench/run/t262-driver.log 2>&1 && break
    log "$tool interrupted (pass $t), resuming in 10s"; sleep 10
  done
  log "$tool stopped lines=$(wc -l < /root/jsbench/run/t262-$tool.jsonl 2>/dev/null || echo 0)"
}
log "start (8 workers, common-N allocations, deadline 03:00 GMT)"
runtool porffor 19800
runtool perry 10800
runtool bun-aot 9900
runtool js2wasm 4680
runtool visaljs 3960
runtool scriptc 720
runtool scriptgo 900
runtool node 1440
runtool oseo-js 1800
runtool quench-jit 3600
log "common-N phase done, entering proportional extension"
while :; do
  now=$(date +%s); rem=$((deadline-now-120)); [ $rem -le 0 ] && break
  runtool porffor $rem
  now=$(date +%s); rem=$((deadline-now-120)); [ $rem -le 0 ] && break
  runtool perry $rem
  now=$(date +%s); rem=$((deadline-now-120)); [ $rem -le 0 ] && break
  runtool bun-aot $rem
  now=$(date +%s); rem=$((deadline-now-120)); [ $rem -le 0 ] && break
  runtool js2wasm $rem
  now=$(date +%s); rem=$((deadline-now-120)); [ $rem -le 0 ] && break
  runtool visaljs $rem
  now=$(date +%s); rem=$((deadline-now-120)); [ $rem -le 0 ] && break
  runtool scriptc $rem
  now=$(date +%s); rem=$((deadline-now-120)); [ $rem -le 0 ] && break
  runtool scriptgo $rem
  now=$(date +%s); rem=$((deadline-now-120)); [ $rem -le 0 ] && break
  runtool node $rem
done
log "ALLDONE (deadline)"
