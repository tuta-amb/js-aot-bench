#!/bin/sh
# reaper.sh: kill hung per-test compiler children (zig clang/cc/ld) running > 600 s. Added by Instinct for js-aot-bench.
# Only runs during t262 passes; never touches cargo/rustc (quench build) or node drivers.
while true; do
  ps -eo pid=,etimes=,args= | awk '$2>600 && /\/root\/jsbench\/zig\/ziglang\/zig (clang|cc|c\+\+|ld)|porf_builtins\.c/ && !/awk/ {print $1}' | while read p; do
    echo "$(date +%H:%M:%S) reaped pid $p" >> /root/jsbench/run/reaper.log
    kill -9 $p
  done
  sleep 60
done
