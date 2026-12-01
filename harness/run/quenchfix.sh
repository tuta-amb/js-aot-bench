#!/bin/sh
. /root/jsbench/env.sh
cd /root/jsbench/run
echo "quenchfix: feat rerun start $(date +%H:%M:%S)" >> runperf_status.log
node feat.mjs /root/jsbench/run/feat.json quench 2 >> runperf_status.log 2>&1
echo "quenchfix: perf rerun start $(date +%H:%M:%S)" >> runperf_status.log
node perf.mjs /root/jsbench/run/perf.json quench "hello,fib,mandel,sieve,strings,nbody,poly,app,asyncp,lib_acorn,lib_dayjs,lib_lodash,lib_marked" 3 >> runperf_status.log 2>&1
echo "quenchfix: done $(date +%H:%M:%S)" >> runperf_status.log
