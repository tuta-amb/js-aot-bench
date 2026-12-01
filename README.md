# js-aot-bench

Benchmark of JavaScript/TypeScript ahead-of-time compilers, plus the static
site that presents the results.

**Site: https://tuta-amb.github.io/js-aot-bench/**

Tools measured: bun AOT (canary 1.4.6), porffor, perry, scriptc, scriptgo,
oseo, visaljs, js2wasm, geatsc - with node and bun-run as JIT baselines.

- 9 handwritten programs (hello, fib, mandelbrot, sieve, strings, nbody,
  class raytrace, records/JSON/sort app, async): wall time, peak RSS, output
  check, binary size, build time
- 68 feature snippets (ES2015 to ES2025, TC39 drafts, dynamic features)
- 4 real npm libraries (lodash, marked, acorn, dayjs, bundled with rolldown
  first)

Files: `index.html` (the site), `report.md` (the report as markdown),
`results.json` (raw benchmark data).

Method: 2 vCPU / 1 GB x86_64 Linux box, node v22.23.5, prebuilt releases,
best of 3. A zig cc shim stood in for clang for scriptc/scriptgo/perry and
g++ for geatsc, which can shift sizes and speeds for those tools.

## Slop disclaimer

This repo is AI-generated slop, written commit-by-commit by an AI assistant
at the account owner's request. The benchmark ran once on one small 2 vCPU /
1 GB box, best of 3, against the tools' prebuilt releases only; Quench, Blue
and AssemblyScript were not benchmarked at all, and test262 was not
re-measured. Numbers are directional, not absolute. Read the report's
caveats section before quoting any of it.

## Harness and patches

`harness/` holds the code used to produce the test262, performance and feature runs: the runner scripts (`harness/run/`), the compiler-wrapper shims (`harness/bin/`), the quench source patches (`harness/patches/`, marked PATCH(jsbench)), the benchmark programs (`harness/bench/`, rewritten for this run) and the test262 sampler (`harness/sample.py`). Results data lands in this repo at milestones. Run in progress: see report for coverage.

Note: much of this repo was produced with AI assistance and may contain mistakes. Treat numbers as a snapshot and check the harness before relying on them.

`harness/run/reaper.sh`: background loop that kills hung per-test compiler children (zig clang/cc/ld older than 10 minutes). Added after three hung porffor-spawned zig clang processes held workers for 2-4 hours.
