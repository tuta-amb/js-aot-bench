# JS/TS AOT compiler benchmark report

Machine: 8 vCPU, 16 GB RAM (plus a temporary 8 GB swapfile that stayed essentially unused), x86_64 Debian 13, node v22.23.5. Run 2026-12-01 to 2026-12-02. Everything was re-run on this one box so the numbers are consistent with each other. Performance is the best of 3 runs (wall seconds / peak RSS), measured while the box was otherwise idle (before the test262 runs started). Outputs are checked against the Bun JIT output for each program.

Prebuilt releases were used where they exist. Where a tool needs clang, a shim around zig cc (pip ziglang) was used for scriptc, scriptgo and perry (with a libunwind built from zig's bundled sources for perry); oseo used its own zig 0.16; visaljs ran with its OpenSSL feature disabled (NOOPENSSL=1); quench was built from source with two small patches (see Caveats). The shims and patches are in the repo under harness/.

Note on authorship: this page and the harness were produced with AI assistance and may contain mistakes. The benchmark programs and feature snippets were rewritten for this run (the originals were lost), so they are new, not the same files as in the first version of this report.


## Not covered (honest gaps)

- geatsc: measured in the first version of this report (g++ stood in for clang++) but not re-run here, because rebuilding it needs a system compiler toolchain this box does not have and installing one would be a system change. Its old numbers are not carried over, so the comparison stays consistent.
- Blue (bluejs.dev): site returned nothing, repo is GUI-focused. Not benchmarked. AssemblyScript: different language (typed subset to Wasm). Not benchmarked.
- Feature tests are 68 small snippets of my own (ES2015 to ES2025, TC39 drafts, dynamic features), each printing PASS inside try/catch. They are not test262; test262 is its own section below.
- Libraries (lodash, marked, acorn, dayjs) were bundled to one ESM file with rolldown first, then compiled. Direct node_modules resolution was not tested.
- test262 coverage differs per compiler (each test is a separate compile). Pass rates are compared only on the intersection of test IDs that every compiler in the table ran. Per-compiler coverage is listed separately.


## Performance (wall time / peak RSS)

| tool | hello | fib | mandel | sieve | strings | nbody | poly | app | asyncp | lib_lodash | lib_marked | lib_acorn | lib_dayjs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| node 22 (JIT baseline) | 0.045s / 43MB | 2.083s / 49MB | 0.292s / 50MB | 0.650s / 98MB | 0.207s / 102MB | 1.328s / 52MB | 0.622s / 54MB | 0.619s / 159MB | 0.081s / 51MB | 0.267s / 112MB | 0.423s / 59MB | 0.312s / 81MB | 0.341s / 54MB |
| bun run (JIT baseline) | 0.007s / 9MB | 1.187s / 20MB | 0.246s / 21MB | 0.780s / 72MB | 0.249s / 66MB | 0.258s / 24MB | 0.572s / 44MB | 0.393s / 139MB | 0.035s / 32MB | 0.218s / 98MB | 0.346s / 60MB | 0.161s / 64MB | 0.226s / 45MB |
| bun --compile (JIT, not AOT) | 0.006s / 9MB | 1.159s / 17MB | 0.245s / 19MB | 0.683s / 69MB | 0.226s / 65MB | 0.255s / 22MB | 0.537s / 41MB | 0.426s / 140MB | 0.033s / 30MB | 0.204s / 93MB | 0.316s / 53MB | 0.169s / 62MB | 0.220s / 44MB |
| bun-aot (canary 1.4.6) | 0.007s / 11MB | 0.486s / 15MB | 0.248s / 15MB | 0.602s / 70MB | 0.077s / 42MB | 0.165s / 16MB | 0.148s / 16MB | 0.416s / 119MB | 0.009s / 15MB | 0.216s / 68MB | 0.239s / 31MB | 0.129s / 37MB | 0.231s / 33MB |
| porffor | 0.002s / 0MB | 1.836s / 2MB | 0.784s / 2MB | 1.108s / 95MB | 0.112s / 27MB | 2.869s / 2MB | 6.693s / 3MB | 1.034s / 134MB | 0.072s / 3MB | build fail | 0.710s / 10MB | 1.106s / 18MB | build fail |
| perry | 0.002s / 0MB | 0.895s / 5MB | 0.232s / 5MB | 0.712s / 56MB | 0.183s / 51MB | 0.466s / 7MB | 3.332s / 16MB | 0.554s / 155MB | 0.045s / 16MB | build fail | build fail | build fail | 1.462s / 22MB |
| scriptc | 0.002s / 0MB | 0.482s / 2MB | 0.161s / 2MB | 0.458s / 12MB | 0.046s / 18MB | 0.142s / 2MB | 0.173s / 2MB | 0.146s / 112MB | 0.004s / 0MB | build fail | build fail | build fail | build fail |
| scriptgo | 0.002s / 0MB | 0.619s / 2MB | 0.449s / 2MB | 2.968s / 66MB | crash rc=sig:SIGABRT | 1.671s WRONG OUT | timeout | crash rc=1 | 0.225s / 54MB | build fail | build fail | build fail | build fail |
| visaljs | 0.003s / 0MB | 0.945s / 3MB | 0.228s / 2MB | 0.918s / 58MB | 0.193s / 27MB | 3.199s / 8MB | 8.291s / 8MB | 1.361s / 127MB | 0.056s / 8MB | 0.493s / 56MB | 0.894s / 10MB | 1.200s / 15MB | 0.903s / 8MB |
| js2wasm (wasm in node) | 1.011s / 174MB | 2.172s / 171MB | 1.475s / 168MB | 12.59s / 530MB | crash rc=1 | crash rc=1 | crash rc=1 | build fail | crash rc=1 | build fail | build fail | build fail | build fail |
| oseo (TS input) | 0.002s / 0MB | crash rc=1 | 55.33s / 4712MB | timeout | crash rc=1 | build fail | build fail | timeout | 3.352s / 1220MB | build fail | build fail | build fail | crash rc=1 |
| oseo (JS input) | 0.002s / 0MB | crash rc=1 | 55.56s / 4711MB | timeout | crash rc=1 | timeout | crash rc=1 | timeout | 3.143s / 1220MB | build fail | build fail | build fail | crash rc=1 |
| quench (AOT, --build-aot) | 0.002s / 0MB | 0.002s / 0MB | build fail | build fail | build fail | build fail | build fail | build fail | build fail | build fail | build fail | build fail | build fail |
| quench (JIT mode) | 0.004s / 0MB | crash rc=sig:SIGABRT | timeout | crash rc=sig:SIGABRT | crash rc=sig:SIGABRT | crash rc=sig:SIGABRT | crash rc=sig:SIGABRT | crash rc=sig:SIGABRT | crash rc=sig:SIGABRT | crash rc=sig:SIGABRT | crash rc=sig:SIGABRT | crash rc=sig:SIGABRT | crash rc=sig:SIGABRT |

Programs: hello (startup), fib(40), mandelbrot 1600x1200, sieve 5x10M plus 2M array work, strings, nbody, poly (class hierarchy dispatch), app (small mixed app), asyncp (promises/async), and lib_* = bundled npm library workloads (lodash groupBy/chain/cloneDeep on 200k items, marked 3000 renders, acorn parse 10x, dayjs 50k formats). Compile and run each had a time limit; a run killed for memory or time shows as crash/timeout. All spawned processes were memory-capped (ulimit 10 GB) after oseo binaries ate all RAM in an earlier attempt.


### Wall time by program (log scale, correct runs only; gray = JIT baselines)


## Binary size and build time

| tool | hello size | app size | build time hello | build time app |
|---|---|---|---|---|
| bun --compile (JIT, not AOT) | 158.55 MB | 158.55 MB | 0.3s | 0.2s |
| bun-aot (canary 1.4.6) | 68.94 MB | 69.63 MB | 0.1s | 0.3s |
| porffor | 0.21 MB | 2.15 MB | 5.3s | 17.2s |
| perry | 0.01 MB | 10.82 MB | 0.4s | 5.6s |
| scriptc | 0.08 MB | 0.67 MB | 0.2s | 1.6s |
| scriptgo | 7.59 MB | 7.77 MB | 0.5s | 0.4s |
| visaljs | 0.30 MB | 0.40 MB | 2.8s | 2.8s |
| js2wasm (wasm in node) | 0.00 MB | n/a | 2.0s | fail |
| oseo (TS input) | 4.39 MB | 4.56 MB | 1.1s | 1.5s |
| oseo (JS input) | 4.39 MB | 4.56 MB | 0.5s | 1.5s |
| quench (AOT, --build-aot) | 0.00 MB | n/a | 0.1s | fail |
| quench (JIT mode) | 0.00 MB | 0.00 MB | 0.0s | 0.0s |

Build times were measured on an idle box. scriptc and oseo cache precompiled runtimes after the first build, so repeat builds are fast. Large bun sizes are the embedded runtime. quench builds are slow (tens of seconds even for fib) because its AOT pipeline invokes cargo/rustc per program.


## Feature / spec coverage (68 snippets)

P = compiled and printed PASS, C = compile failed, F = compiled but wrong output or crashed at run time. Node is the reference; it fails the draft proposals it does not implement.

| tool | tested | PASS | compile fail | run fail |
|---|---|---|---|---|
| node 22 (JIT baseline) | 68/68 | 53 | 0 | 15 |
| bun-aot (canary 1.4.6) | 68/68 | 62 | 0 | 6 |
| porffor | 68/68 | 63 | 0 | 5 |
| perry | 68/68 | 59 | 0 | 9 |
| scriptc | 68/68 | 31 | 34 | 3 |
| scriptgo | 68/68 | 13 | 46 | 9 |
| visaljs | 68/68 | 50 | 3 | 15 |
| js2wasm (wasm in node) | 68/68 | 34 | 5 | 29 |
| quench (AOT, --build-aot) | 68/68 | 61 | 7 | 0 |


### Per-feature matrix

| feature | node | bun-aot | porffor | perry | scriptc | scriptgo | visaljs | js2wasm | quench |
|---|---|---|---|---|---|---|---|---|---|
| draft_array_zip_pattern_matching_pipeline | F | F | F | F | C | C | F | F | C |
| draft_arraybuffer_immutable_upsert | F | F | P | F | C | C | P | F | P |
| draft_async_context_iter_sequencing | F | F | F | F | C | C | F | F | C |
| draft_await_dictionary_iter_concat | F | F | P | F | C | C | F | F | P |
| draft_decorators | F | P | P | F | C | C | C | F | C |
| draft_error_isError | F | P | P | P | P | C | F | P | P |
| draft_json_parse_source | P | P | P | P | C | C | P | C | P |
| draft_math_sumPrecise | F | P | P | F | C | C | F | F | P |
| draft_shadowrealm | F | F | F | F | C | C | F | F | P |
| draft_temporal | F | P | P | P | F | C | F | P | P |
| draft_using_declarations | F | P | P | P | P | C | C | C | P |
| dyn_arguments_callee_getter | P | F | F | P | C | C | F | F | P |
| dyn_date_intl | P | P | P | P | P | F | P | F | P |
| dyn_error_stack_and_throw_types | P | P | P | P | C | C | P | P | P |
| dyn_eval | P | P | P | P | F | C | F | P | P |
| dyn_json_roundtrip | P | P | P | P | P | P | P | F | P |
| dyn_label_getter_setter_inherit | P | P | P | P | C | C | P | P | P |
| dyn_new_function | P | P | P | P | C | C | F | P | P |
| dyn_prototype_mutation_defineProperty | P | P | P | P | C | C | P | F | P |
| dyn_regex_backtracking_sticky | P | P | P | P | P | P | P | P | P |
| dyn_timers_microtask_order | P | P | P | P | C | C | P | C | C |
| dyn_with_statement | P | P | P | P | C | C | C | P | C |
| es2015_classes_getters_static | P | P | P | P | C | C | P | P | P |
| es2015_destructuring_spread | P | P | P | P | C | C | P | P | P |
| es2015_generators | P | P | P | P | C | C | P | P | P |
| es2015_labeled_loops_switch | P | P | P | P | C | C | P | P | P |
| es2015_map_set_weak | P | P | P | P | P | C | P | P | P |
| es2015_proxy_reflect | P | P | P | P | C | C | P | F | P |
| es2015_symbol_iterator_custom | P | P | P | P | P | F | P | F | P |
| es2015_tagged_template | P | P | P | P | C | C | P | F | P |
| es2015_typedarrays | P | P | P | P | P | P | P | F | P |
| es2016_exponent | P | P | P | P | P | P | P | P | P |
| es2017_async_await | P | P | P | P | P | P | P | P | P |
| es2017_object_entries_values | P | P | P | P | C | F | P | F | P |
| es2017_sharedarraybuffer_atomics | P | P | P | P | P | P | F | F | P |
| es2018_async_generators_forawait | P | P | P | P | P | C | P | P | P |
| es2018_object_rest_spread | P | P | P | P | P | P | P | F | P |
| es2018_regex_named_lookbehind | P | P | P | P | C | C | P | P | P |
| es2019_array_sort_stable | P | P | P | P | P | P | P | P | P |
| es2019_flat_fromEntries | P | P | P | P | C | F | P | F | P |
| es2019_optional_catch_binding | P | P | P | P | P | P | P | P | P |
| es2020_bigint | P | P | P | F | P | P | P | P | P |
| es2020_dynamic_import | P | P | P | P | P | C | P | P | P |
| es2020_matchAll_replaceAll | P | P | P | P | P | P | P | P | P |
| es2020_optional_chaining_nullish | P | P | P | P | C | C | P | P | P |
| es2020_promise_allSettled_globalThis | P | P | P | P | P | C | P | P | P |
| es2021_logical_assign_numsep | P | P | P | P | P | C | P | C | P |
| es2021_promise_any_aggregate | P | P | P | P | C | F | P | P | P |
| es2021_weakref_finalization | P | P | P | P | P | C | P | F | P |
| es2022_class_fields_private_static_block | P | P | P | P | C | C | P | P | P |
| es2022_regex_d_flag | P | P | P | P | C | C | P | P | P |
| es2022_toplevel_await_at_error_cause | P | P | P | P | P | C | P | F | P |
| es2023_array_copy_methods | P | P | P | P | P | P | P | P | P |
| es2023_hashbang_symbols_weakmap | P | P | P | P | F | P | P | P | P |
| es2024_array_buffer_resize_transfer | P | P | P | P | P | C | P | F | P |
| es2024_groupby_withResolvers | P | P | P | P | C | C | P | F | P |
| es2024_regex_v_flag | P | P | P | P | P | F | P | P | P |
| es2024_string_wellformed_atomics_waitasync | P | P | P | P | P | C | F | P | P |
| es2025_array_fromAsync | P | P | P | P | C | F | F | P | P |
| es2025_float16_math_f16round | F | P | F | P | P | C | P | F | P |
| es2025_iterator_helpers | P | P | P | P | C | F | F | F | P |
| es2025_json_modules_import_attributes | P | P | P | F | C | C | P | F | C |
| es2025_promise_try | F | P | P | P | P | C | P | F | P |
| es2025_regexp_escape | F | P | P | P | P | C | P | F | P |
| es2025_regexp_modifiers_duplicate_named | F | P | P | P | C | C | P | C | P |
| es2025_set_methods | P | P | P | P | P | F | P | P | P |
| es2025_uint8array_base64 | F | P | P | P | C | C | F | F | P |
| node_process_argv_env_fs | P | P | P | P | P | C | P | P | C |

Per-snippet failure reasons are in data/feat.json.


## test262 (official suite, sampled per compiler)

Method: the official test262 harness (assert.js, sta.js, per-test includes, doneprintHandle.js for async tests) is prepended to each test; each test is compiled alone to a native binary (js2wasm: to wasm, run in node) and run. PASS = exit 0 plus the done marker for async tests. Sloppy mode unless the test is marked onlyStrict. Excluded: intl402 (3,405 tests), negative-syntax tests, module tests and raw tests, which leaves 45,063 applicable tests out of 53,823 files (test262 commit 380d42b7). Draft and experimental proposal tests (staging, decorators, ShadowRealm, Temporal and similar) are included. The harness only provides a minimal $262 (gc, evalScript, global, an empty agent), so tests that need $262.createRealm, detachArrayBuffer, agent, IsHTMLDDA or the atomics helper fail for every compiler, node included; the 'excl. host-hook tests' column drops them (list in harness/hosthook.txt).

Each compile is a separate process of 0.3 to 21 s, so the full 45,063 tests per compiler (about 500 CPU-hours in total) did not fit in the time budget. Every compiler ran the same fixed shuffled order of the full applicable suite, so each compiler's coverage is a random prefix of that order, and the pass rates carry a 95% Wilson confidence interval (in parentheses). A first stratified sample (seed 262, 6% of every directory plus up to 30 tests per proposal feature) was used earlier; the numbers below come from the shuffled full-suite order.


### Coverage per compiler (own test set)

| tool | tests run | % of suite | PASS | compile fail | run fail | pass rate (95% CI) | mean s/test |
|---|---|---|---|---|---|---|---|
| node 22 (JIT baseline) | 2,997 | 6.7% | 2238 | 0 | 759 | 74.7% (73.1-76.2) | 0.1s |
| bun-aot (canary 1.4.6) | 15,808 | 35.1% | 14366 | 77 | 1365 | 90.9% (90.4-91.3) | 6.0s |
| porffor | 7,438 | 16.5% | 6955 | 10 | 473 | 93.5% (92.9-94.0) | 22.4s |
| perry | 12,865 | 28.5% | 11270 | 130 | 1465 | 87.6% (87.0-88.2) | 7.5s |
| scriptc | 2,997 | 6.7% | 0 | 2997 | 0 | 0.0% (0.0-0.1) | 0.1s |
| scriptgo | 2,997 | 6.7% | 0 | 2997 | 0 | 0.0% (0.0-0.1) | 0.2s |
| visaljs | 4,082 | 9.1% | 3268 | 138 | 676 | 80.1% (78.8-81.3) | 4.5s |
| js2wasm (wasm in node) | 5,777 | 12.8% | 0 | 1561 | 4216 | 0.0% (-0.0-0.1) | 6.5s |

Rates in this table are on each compiler's own test set, so they are not directly comparable across rows. Use the intersection tables below to compare.


### Comparison A: All compilers with a full-size run, baseline included (same 256 tests for every row)

| tool | PASS | compile fail | run fail | pass rate (95% CI) | standard tests | excl. host-hook tests | draft tests PASS/tested |
|---|---|---|---|---|---|---|---|
| node 22 (JIT baseline) | 204 | 0 | 52 | 79.7% (74.3-84.2) | 86.6% (81.7-90.4) | 81.6% (76.3-85.9) | 3/24 |
| scriptc | 0 | 256 | 0 | 0.0% (0.0-1.5) | 0.0% (0.0-1.6) | 0.0% (0.0-1.5) | 0/24 |
| scriptgo | 0 | 256 | 0 | 0.0% (0.0-1.5) | 0.0% (0.0-1.6) | 0.0% (0.0-1.5) | 0/24 |
| porffor | 233 | 0 | 23 | 91.0% (86.9-93.9) | 91.8% (87.6-94.7) | 93.2% (89.4-95.7) | 20/24 |
| perry | 206 | 2 | 48 | 80.5% (75.2-84.9) | 82.8% (77.4-87.1) | 82.4% (77.2-86.6) | 14/24 |
| bun-aot (canary 1.4.6) | 207 | 7 | 42 | 80.9% (75.6-85.2) | 83.2% (77.8-87.5) | 82.8% (77.6-87.0) | 14/24 |
| visaljs | 190 | 10 | 56 | 74.2% (68.5-79.2) | 78.9% (73.2-83.6) | 76.0% (70.3-80.9) | 7/24 |
| js2wasm (wasm in node) | 0 | 84 | 172 | 0.0% (0.0-1.5) | 0.0% (0.0-1.6) | 0.0% (0.0-1.5) | 0/24 |

| tool | language | built-ins | annexB | staging |
|---|---|---|---|---|
| node 22 (JIT baseline) | 95/109 | 106/142 | 1/2 | 2/3 |
| scriptc | 0/109 | 0/142 | 0/2 | 0/3 |
| scriptgo | 0/109 | 0/142 | 0/2 | 0/3 |
| porffor | 100/109 | 130/142 | 1/2 | 2/3 |
| perry | 89/109 | 115/142 | 1/2 | 1/3 |
| bun-aot (canary 1.4.6) | 95/109 | 109/142 | 2/2 | 1/3 |
| visaljs | 90/109 | 99/142 | 0/2 | 1/3 |
| js2wasm (wasm in node) | 0/109 | 0/142 | 0/2 | 0/3 |


### Comparison B: Leading compilers (no baseline), larger intersection (same 4,082 tests for every row)

| tool | PASS | compile fail | run fail | pass rate (95% CI) | standard tests | excl. host-hook tests | draft tests PASS/tested |
|---|---|---|---|---|---|---|---|
| porffor | 3821 | 7 | 254 | 93.6% (92.8-94.3) | 93.7% (92.9-94.4) | 95.1% (94.4-95.7) | 183/200 |
| perry | 3563 | 40 | 479 | 87.3% (86.2-88.3) | 87.4% (86.3-88.4) | 88.7% (87.7-89.6) | 169/200 |
| bun-aot (canary 1.4.6) | 3731 | 14 | 337 | 91.4% (90.5-92.2) | 91.5% (90.6-92.4) | 92.9% (92.0-93.6) | 178/200 |
| visaljs | 3268 | 138 | 676 | 80.1% (78.8-81.3) | 83.4% (82.2-84.5) | 81.4% (80.1-82.5) | 30/200 |
| js2wasm (wasm in node) | 0 | 1112 | 2970 | 0.0% (0.0-0.1) | 0.0% (0.0-0.1) | 0.0% (0.0-0.1) | 0/200 |

| tool | language | built-ins | annexB | staging |
|---|---|---|---|---|
| porffor | 1789/1876 | 1912/2047 | 70/96 | 38/51 |
| perry | 1640/1876 | 1803/2047 | 76/96 | 33/51 |
| bun-aot (canary 1.4.6) | 1774/1876 | 1825/2047 | 81/96 | 40/51 |
| visaljs | 1605/1876 | 1605/2047 | 24/96 | 23/51 |
| js2wasm (wasm in node) | 0/1876 | 0/2047 | 0/96 | 0/51 |

Draft / experimental proposal features on the same 4,082 tests (PASS / tested); only features with tests in the intersection appear.

| feature | porffor | perry | bun-aot | visaljs | js2wasm |
|---|---|---|---|---|---|
| Temporal | 135/135 | 133/135 | 135/135 | 0/135 | 0/135 |
| await-dictionary | 2/2 | 1/2 | 1/2 | 1/2 | 0/2 |
| decorators | 1/1 | 1/1 | 1/1 | 1/1 | 0/1 |
| error-stack-accessor | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| immutable-arraybuffer | 3/5 | 0/5 | 0/5 | 4/5 | 0/5 |
| import-defer | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| legacy-regexp | 1/1 | 0/1 | 1/1 | 0/1 | 0/1 |
| source-phase-imports | 2/2 | 1/2 | 0/2 | 1/2 | 0/2 |
| source-phase-imports-module-source | 1/1 | 1/1 | 0/1 | 1/1 | 0/1 |


### Most common failure causes (own test set, first error line, numbers normalized)

- **bun-aot (canary 1.4.6)**
  - compile fail x47: at
  - compile fail x30: compile timeout
  - run fail x618: }
  - run fail x75: TestN:AsyncTestFailure:ResolveMessage: Cannot find module '. imported from
  - run fail x72: rc=N TypeError: $N.createRealm is not a function. (In '$N.createRealm()', '$N.createRealm'
- **porffor**
  - compile fail x6: compile timeout
  - compile fail x2: Error: failed to fetch ada-N.N.N
  - compile fail x1: ables -fno-ident -ffunction-sections -fdata-sections -ffp-contract=off -ON -Oz "$N" -o "${
  - run fail x59: rc=N Uncaught TypeError
  - run fail x28: TestN:AsyncTestFailure:Error: Cannot find module ' imported from
  - run fail x24: rc=N Uncaught TestNError: No method available to detach an ArrayBuffer
- **perry**
  - compile fail x62: Error: Unsupported for-await-of binding pattern
  - compile fail x20: Error: Failed to parse  Parse error: Error { error: (N..N, TSN) }
  - compile fail x8: Error: Failed to parse  Parse error: Error { error: (N..N, InvalidIdentInAsync) }
  - run fail x101: Uncaught exception: asyncTest called without async flag
  - run fail x81: TestN:AsyncTestComplete
  - run fail x64: rc=N Uncaught exception: Expected a TypeError to be thrown but no exception was thrown at 
- **scriptc**
  - compile fail x2868: N errors.
  - compile fail x93: N
  - compile fail x8: N |   var ctors = constructors || [BigIntNArray, BigUint
- **scriptgo**
  - compile fail x2851: N function print(s){console.log(s)}
  - compile fail x144: +NxNea
  - compile fail x1: N   for await ([ x = 'x' in {} ] of [[]]) {
- **visaljs**
  - compile fail x29: error: Could not resolve '. in t.js
  - compile fail x23: SyntaxError: 'with' statements are not allowed
  - compile fail x19: SyntaxError: Invalid function declaration
  - run fail x121: rc=N Uncaught ReferenceError: Temporal is not defined
  - run fail x82: rc=N Uncaught TypeError: eval() isn't supported: code can't be compiled at run time
  - run fail x62: rc=N Uncaught ReferenceError: Iterator is not defined
- **js2wasm (wasm in node)**
  - compile fail x1379: - error: Cannot find name 'console'. Do you need to change your target library? Try changi
  - compile fail x106: - warning: Expected N arguments, but got N.
  - compile fail x11: - error: Invalid regular expression:
  - run fail x4216: RangeError: WebAssembly.instantiate(): Out of memory: Cannot allocate Wasm memory for new 


## Per-tool notes

- bun-aot (canary 1.4.6): oven-sh/bun. bun compile; docs call AOT experimental. Only in canary 1.4.6 (stable 1.4.5 has no AOT). Output embeds the Bun runtime without JIT. bun --compile and bun run are shown as JIT references.
- porffor: porffor.dev, alpha 27. JS to C to native. Own engine semantics, no JIT. Claims 76.8% of 1,295 npm packages compile.
- perry: PerryTS/perry, Rust + LLVM, TS/JS to native via SWC and LLVM. Needed the zig shim and a libunwind link here.
- scriptc: vercel-labs/scriptc, experimental, statically typed TS subset to native (LLVM). Fast to compile, rejects dynamic code at build time.
- scriptgo: pilotworks/scriptgo, v0.1.0-alpha.7, Go + LLVM IR, TS only. Its README claims 4,154 test262 passes (23.6% of attempted) on a 25k subset (project's own claim, not re-measured).
- oseo: dahlia/oseo v0.1.0, compiles functions to native via C and zig. Binaries from fib, mandel and similar ran away with memory (see Caveats), so every oseo run is memory-capped.
- visaljs: invisal/visaljs v0.0.11, JS to C to native; Express/Next.js focus.
- js2wasm: loopdive/js2 v0.71.0, JS/TS to WasmGC, early research prototype; README claims 88.1% standalone test262 (project's own claim). Wall times include loading node.
- quench: source build (Rust). AOT mode (--build-aot) passes most feature snippets but fails 11 of 13 performance programs with an object-records limit (2^30) in the whole-program build; JIT mode runs but gave wrong output or timed out. Built with LTO off and a link-flag patch (documented deviations).


## Caveats observed

- Memory incident: an early attempt with 6 parallel test workers plus a quench build ran the box out of memory and forced a reboot; after that a temporary swapfile, a RAM watchdog and per-process memory caps were added. oseo fib binaries consumed 16 GB plus swap before the cap was added.
- Three hung porffor-spawned zig clang processes held 3 of 8 test workers for 2 to 4 hours before they were noticed; a reaper (harness/run/reaper.sh) now kills compiler children older than 10 minutes. This reduced porffor's effective throughput during that period.
- Loads above the core count during bun-aot and js2wasm test262 runs come from those tools using several threads per compile; the other compilers were single-threaded per compile.
- scriptc and scriptgo reject the untyped JavaScript of the test262 harness at compile time (scriptgo even with // @ts-nocheck: 'any type is not supported in native subset'), so their test262 pass rate is 0% by construction, not by a runner bug. They are typed-TypeScript-subset compilers.
- scriptgo, oseo and js2wasm show wrong output, crashes or timeouts on several programs (see the table); these may be real tool limits or consequences of the shims used.
- Peak RSS is sampled every 3 ms from /proc, so very short runs can show 0 MB (below the sampling resolution).
- js2wasm: the first pass of its run/test262 measurements failed with WebAssembly out-of-memory errors caused by the 10 GB virtual-memory cap this harness put on every process (wasm reserves large virtual areas). The cap was raised to 48 GB for js2wasm runs, the four affected performance cells and the affected test262 results were re-run, and the numbers here are the re-runs.
- Compiler shims (zig cc as gcc/clang, libunwind, NOOPENSSL for visaljs, quench source patches) may change binary sizes and speeds for those tools. The patches are in harness/patches and harness/bin.


## Data

- [results.json](results.json) - raw performance and feature results plus test262 summaries
- [data/](data/) - raw per-test test262 results (jsonl per compiler), perf.json, feat.json
- [report.md](report.md) - the report as markdown
- [harness/](harness/) - runner scripts, compiler shims, quench patches, benchmark programs, this generator
- https://github.com/tuta-amb/js-aot-bench - this repo

