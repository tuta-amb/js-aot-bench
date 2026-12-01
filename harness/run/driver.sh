. /root/jsbench/env.sh; cd /root/jsbench/run
for spec in "node 6 900" "bun-aot 6 1800" "scriptc 6 1800" "perry 6 1800" "scriptgo 6 1800" "porffor 6 1800" "visaljs 6 1800" "js2wasm 6 1800" "oseo-js 6 1800"; do
  set -- $spec; node t262.mjs $1 $2 $3 /root/jsbench/t262/sample-big.json /root/jsbench/run/t262-$1.jsonl
done
echo ALLDONE > /root/jsbench/run/t262-done
