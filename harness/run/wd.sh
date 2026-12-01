#!/bin/sh
# watchdog: kill heavy jobs if MemAvailable < 2.5GB
while true; do
  a=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  if [ "$a" -lt 2500 ]; then
    echo "$(date +%T) low mem $a MB, killing" >> /root/jsbench/run/watchdog.log
    pkill -f t262.mjs; pkill -f driver.sh; pkill cargo; pkill rustc; pkill -f perf.mjs
    sleep 20
  fi
  sleep 3
done
