# JS/TS AOT compiler benchmark report


## Synopsis: which one to use

tl;dr: porffor for correctness and small binaries, bun-aot for speed, perry for TypeScript-native output. Numbers below are from this run; test262 is the same 9,867-test intersection for every row (Comparison C).

| tool | t262 | feat | fib | poly | size |
|---|---|---|---|---|---|
| porffor | 93.8% | 63 | 1.84s | 6.69s | 2.2MB |
| bun-aot | 91.4% | 62 | 0.49s | 0.15s | 70MB |
| perry | 88.0% | 59 | 0.90s | 3.33s | 11MB |
| visaljs | 81.7% | 50 | 0.95s | 8.29s | 0.4MB |
| node (JIT) | 91.1% | 53 | 2.08s | 0.62s | n/a |

Columns: t262 = test262 pass rate; feat = feature snippets passed of 68; fib and poly = run time; size = app binary size.

- porffor (best correctness): 93.8% test262 vs node 91.1%, 63/68 feature snippets, 0.21 MB hello and 2.15 MB app, 2-3 MB RAM on most programs. Costs: slowest builds (17.2s for the app), fib 1.84s, poly 6.69s, and 2 of 4 library builds failed.
- bun-aot (fastest): fib 0.49s, poly 0.15s, asyncp 0.009s, 91.4% test262, 0.3s builds. Costs: 69 MB binaries, canary 1.4.6 only (stable 1.4.5 has no AOT), experimental.
- perry (TypeScript-native): 88.0% test262, 59/68 features, mandel 0.23s, 0.01 MB hello. Costs: 3 of 4 library builds failed, needed shims, the most compile errors.
- The rest: visaljs 81.7% test262, poly 8.3s, but builds all 4 libraries. js2wasm is 49.1% and not viable. scriptc and scriptgo are typed subsets and score 0% test262 by design. quench and oseo are broken.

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
| js2wasm (wasm in node) | 1.011s / 174MB | 2.172s / 171MB | 1.475s / 168MB | 12.59s / 530MB | 1.356s / 213MB | timeout | timeout | build fail | crash rc=1 | build fail | build fail | build fail | build fail |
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
| node 22 (JIT baseline) | 45,063 | 100.0% | 36634 | 0 | 8429 | 81.3% (80.9-81.7) | 0.1s |
| bun-aot (canary 1.4.6) | 18,249 | 40.5% | 16593 | 80 | 1576 | 90.9% (90.5-91.3) | 6.0s |
| porffor | 10,221 | 22.7% | 9575 | 12 | 634 | 93.7% (93.2-94.1) | 21.0s |
| perry | 16,082 | 35.7% | 14093 | 158 | 1831 | 87.6% (87.1-88.1) | 7.5s |
| scriptc | 45,063 | 100.0% | 0 | 45063 | 0 | 0.0% (0.0-0.0) | 0.1s |
| scriptgo | 38,257 | 84.9% | 0 | 38257 | 0 | 0.0% (0.0-0.0) | 0.2s |
| visaljs | 11,035 | 24.5% | 9041 | 389 | 1605 | 81.9% (81.2-82.6) | 4.4s |
| js2wasm (wasm in node) | 8,588 | 19.1% | 4216 | 2305 | 2067 | 49.1% (48.0-50.1) | 5.9s |
| oseo (JS input) | 3,087 | 6.9% | 2692 | 82 | 313 | 87.2% (86.0-88.3) | 4.7s |
| quench (JIT mode) | 45,063 | 100.0% | 0 | 0 | 45063 | 0.0% (0.0-0.0) | 0.0s |

Rates in this table are on each compiler's own test set, so they are not directly comparable across rows. Use the intersection tables below to compare.


### Comparison A: All compilers with a full-size run, baseline included (same 8,588 tests for every row)

| tool | PASS | compile fail | run fail | pass rate (95% CI) | standard tests | excl. host-hook tests | draft tests PASS/tested |
|---|---|---|---|---|---|---|---|
| node 22 (JIT baseline) | 7807 | 0 | 781 | 90.9% (90.3-91.5) | 92.6% (92.0-93.1) | 92.3% (91.7-92.9) | 41/200 |
| scriptc | 0 | 8588 | 0 | 0.0% (0.0-0.0) | 0.0% (0.0-0.0) | 0.0% (0.0-0.0) | 0/200 |
| scriptgo | 0 | 8588 | 0 | 0.0% (0.0-0.0) | 0.0% (0.0-0.0) | 0.0% (0.0-0.0) | 0/200 |
| porffor | 8060 | 12 | 516 | 93.9% (93.3-94.3) | 93.9% (93.4-94.4) | 95.3% (94.8-95.7) | 183/200 |
| perry | 7558 | 91 | 939 | 88.0% (87.3-88.7) | 88.1% (87.4-88.8) | 89.4% (88.7-90.0) | 169/200 |
| bun-aot (canary 1.4.6) | 7868 | 25 | 695 | 91.6% (91.0-92.2) | 91.7% (91.1-92.3) | 93.0% (92.5-93.6) | 178/200 |
| visaljs | 7021 | 299 | 1268 | 81.8% (80.9-82.6) | 83.3% (82.5-84.1) | 83.0% (82.2-83.8) | 30/200 |
| js2wasm (wasm in node) | 4216 | 2305 | 2067 | 49.1% (48.0-50.1) | 49.8% (48.8-50.9) | 49.8% (48.8-50.9) | 37/200 |

| tool | language | built-ins | annexB | staging |
|---|---|---|---|---|
| node 22 (JIT baseline) | 3826/4033 | 3734/4257 | 181/218 | 40/51 |
| scriptc | 0/4033 | 0/4257 | 0/218 | 0/51 |
| scriptgo | 0/4033 | 0/4257 | 0/218 | 0/51 |
| porffor | 3842/4033 | 3996/4257 | 155/218 | 38/51 |
| perry | 3552/4033 | 3775/4257 | 172/218 | 33/51 |
| bun-aot (canary 1.4.6) | 3824/4033 | 3800/4257 | 178/218 | 40/51 |
| visaljs | 3447/4033 | 3473/4257 | 54/218 | 23/51 |
| js2wasm (wasm in node) | 2470/4033 | 1583/4257 | 135/218 | 16/51 |


### Comparison B: Leading compilers (no baseline), larger intersection (same 8,588 tests for every row)

| tool | PASS | compile fail | run fail | pass rate (95% CI) | standard tests | excl. host-hook tests | draft tests PASS/tested |
|---|---|---|---|---|---|---|---|
| porffor | 8060 | 12 | 516 | 93.9% (93.3-94.3) | 93.9% (93.4-94.4) | 95.3% (94.8-95.7) | 183/200 |
| perry | 7558 | 91 | 939 | 88.0% (87.3-88.7) | 88.1% (87.4-88.8) | 89.4% (88.7-90.0) | 169/200 |
| bun-aot (canary 1.4.6) | 7868 | 25 | 695 | 91.6% (91.0-92.2) | 91.7% (91.1-92.3) | 93.0% (92.5-93.6) | 178/200 |
| visaljs | 7021 | 299 | 1268 | 81.8% (80.9-82.6) | 83.3% (82.5-84.1) | 83.0% (82.2-83.8) | 30/200 |
| js2wasm (wasm in node) | 4216 | 2305 | 2067 | 49.1% (48.0-50.1) | 49.8% (48.8-50.9) | 49.8% (48.8-50.9) | 37/200 |

| tool | language | built-ins | annexB | staging |
|---|---|---|---|---|
| porffor | 3842/4033 | 3996/4257 | 155/218 | 38/51 |
| perry | 3552/4033 | 3775/4257 | 172/218 | 33/51 |
| bun-aot (canary 1.4.6) | 3824/4033 | 3800/4257 | 178/218 | 40/51 |
| visaljs | 3447/4033 | 3473/4257 | 54/218 | 23/51 |
| js2wasm (wasm in node) | 2470/4033 | 1583/4257 | 135/218 | 16/51 |

Draft / experimental proposal features on the same 8,588 tests (PASS / tested); only features with tests in the intersection appear.

| feature | porffor | perry | bun-aot | visaljs | js2wasm |
|---|---|---|---|---|---|
| Temporal | 135/135 | 133/135 | 135/135 | 0/135 | 18/135 |
| await-dictionary | 2/2 | 1/2 | 1/2 | 1/2 | 1/2 |
| decorators | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 |
| error-stack-accessor | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| immutable-arraybuffer | 3/5 | 0/5 | 0/5 | 4/5 | 0/5 |
| import-defer | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| legacy-regexp | 1/1 | 0/1 | 1/1 | 0/1 | 1/1 |
| source-phase-imports | 2/2 | 1/2 | 0/2 | 1/2 | 0/2 |
| source-phase-imports-module-source | 1/1 | 1/1 | 0/1 | 1/1 | 0/1 |


### Comparison C: Leading compilers without js2wasm (js2wasm has the smallest coverage), baseline included (same 9,867 tests for every row)

| tool | PASS | compile fail | run fail | pass rate (95% CI) | standard tests | excl. host-hook tests | draft tests PASS/tested |
|---|---|---|---|---|---|---|---|
| node 22 (JIT baseline) | 8985 | 0 | 882 | 91.1% (90.5-91.6) | 92.5% (92.0-93.0) | 92.5% (91.9-93.0) | 41/200 |
| porffor | 9255 | 12 | 600 | 93.8% (93.3-94.3) | 93.8% (93.3-94.3) | 95.2% (94.8-95.6) | 183/200 |
| perry | 8687 | 101 | 1079 | 88.0% (87.4-88.7) | 88.1% (87.5-88.7) | 89.4% (88.8-90.0) | 169/200 |
| bun-aot (canary 1.4.6) | 9018 | 27 | 822 | 91.4% (90.8-91.9) | 91.4% (90.9-92.0) | 92.8% (92.3-93.3) | 178/200 |
| visaljs | 8059 | 354 | 1454 | 81.7% (80.9-82.4) | 83.1% (82.3-83.8) | 82.9% (82.2-83.7) | 30/200 |

| tool | language | built-ins | annexB | staging |
|---|---|---|---|---|
| node 22 (JIT baseline) | 4407/4651 | 4305/4881 | 206/254 | 40/51 |
| porffor | 4425/4651 | 4581/4881 | 181/254 | 38/51 |
| perry | 4098/4651 | 4333/4881 | 196/254 | 33/51 |
| bun-aot (canary 1.4.6) | 4399/4651 | 4349/4881 | 203/254 | 40/51 |
| visaljs | 3958/4651 | 3993/4881 | 60/254 | 23/51 |


### Most common failure causes (own test set, first error line, numbers normalized)

- **bun-aot (canary 1.4.6)**
  - compile fail x50: at
  - compile fail x30: compile timeout
  - run fail x715: }
  - run fail x87: TestN:AsyncTestFailure:ResolveMessage: Cannot find module '. imported from
  - run fail x83: rc=N TypeError: $N.createRealm is not a function. (In '$N.createRealm()', '$N.createRealm'
- **porffor**
  - compile fail x8: compile timeout
  - compile fail x2: Error: failed to fetch ada-N.N.N
  - compile fail x1: ables -fno-ident -ffunction-sections -fdata-sections -ffp-contract=off -ON -Oz "$N" -o "${
  - run fail x76: rc=N Uncaught TypeError
  - run fail x42: TestN:AsyncTestFailure:Error: Cannot find module ' imported from
  - run fail x32: rc=N Uncaught SyntaxError: Dynamic code evaluation is not supported
- **perry**
  - compile fail x75: Error: Unsupported for-await-of binding pattern
  - compile fail x24: Error: Failed to parse  Parse error: Error { error: (N..N, TSN) }
  - compile fail x11: Error: Failed to parse  Parse error: Error { error: (N..N, InvalidIdentInAsync) }
  - run fail x124: Uncaught exception: asyncTest called without async flag
  - run fail x102: TestN:AsyncTestComplete
  - run fail x82: rc=N Uncaught exception: Expected a TypeError to be thrown but no exception was thrown at 
- **scriptc**
  - compile fail x42924: N errors.
  - compile fail x1419: N
  - compile fail x211: N | function verifyNotEnumerable(obj, n
- **scriptgo**
  - compile fail x37400: N function print(s){console.log(s)}
  - compile fail x794: +NxNea
  - compile fail x4: N   \uNet
- **visaljs**
  - compile fail x82: error: Could not resolve '. in t.js
  - compile fail x63: SyntaxError: 'with' statements are not allowed
  - compile fail x58: SyntaxError: Cannot assign to 'arguments' in strict mode
  - run fail x249: rc=N Uncaught TypeError: eval() isn't supported: code can't be compiled at run time
  - run fail x135: rc=N Uncaught ReferenceError: Iterator is not defined
  - run fail x121: rc=N Uncaught ReferenceError: Temporal is not defined
- **js2wasm (wasm in node)**
  - compile fail x2022: - error: Cannot find name 'console'. Do you need to change your target library? Try changi
  - compile fail x162: - warning: Expected N arguments, but got N.
  - compile fail x18: - warning: IR path failed for $DONOTEVALUATE: function typeIdx parity mismatch: IR=N, lega
  - run fail x1180: Exception [WebAssembly.Exception] {}
  - run fail x219: N:N
  - run fail x91: lib
- **oseo (JS input)**
  - compile fail x34: t.js:N:N: error[OSEON]: The Function constructor requires dynamic source and is unsupporte
  - compile fail x26: file: error[OSEON]: The module source could not be read.
  - compile fail x9: t.js:N:N: error[OSEON]: ImportExpression is outside the MN profile.
  - run fail x121: OSEO_THROWN ReferenceError
  - run fail x100: rc=N t.js:N:N: error[OSEON]: eval compiles source text at run time, which is outside the a
  - run fail x50: OSEO_THROWN TestNError
- **quench (JIT mode)**
  - run fail x45063: note: run with `RUST_BACKTRACE=N` environment variable to display a backtrace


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
- quench (JIT mode) fails every test262 test at run time (every test ends in a Rust panic, so 0 of 45,063; its feature snippets also crash; its 0% is a tool failure here, not a measurement of spec conformance. oseo (JS input) only reached 3,087 tests and is listed in the coverage table only. scriptc and scriptgo reject the untyped JavaScript of the test262 harness at compile time (scriptgo even with // @ts-nocheck: 'any type is not supported in native subset'), so their test262 pass rate is 0% by construction, not by a runner bug. They are typed-TypeScript-subset compilers.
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

