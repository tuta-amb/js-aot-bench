. /root/jsbench/env.sh
cd /root/jsbench/run
deadline=$(date -d '2026-12-02 03:00:00 GMT' +%s)
log(){ echo "phase6: $* at $(date +%H:%M:%S)" >> runperf_status.log; }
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
while pgrep -f "[p]erf.mjs" >/dev/null; do sleep 5; done
log "start (js2wasm cap fix applied; js2wasm redo first)"
runtool js2wasm 4500
runtool visaljs 2400
runtool node 1800
runtool scriptc 900
runtool scriptgo 900
runtool oseo-js 1800
runtool quench-jit 1800
log "catch-up phase done, entering sliced extension"
while :; do
  for pair in "porffor 3000" "perry 1500" "bun-aot 1200" "visaljs 1200" "js2wasm 1200"; do
    set -- $pair
    now=$(date +%s); rem=$((deadline-now-120)); [ $rem -le 0 ] && break 2
    b=$2; [ $b -gt $rem ] && b=$rem
    runtool $1 $b
  done
done
log "ALLDONE (deadline)"
