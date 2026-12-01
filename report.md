# JS/TS AOT compiler benchmark report

Machine: 2 vCPU, ~1 GB RAM, x86_64 Linux, node v22.23.5. Date 2026-12-01. All numbers from one box, best of 3 runs for performance (wall seconds / peak RSS). Outputs checked against the Bun JIT output for each program.

Prebuilt releases were used where they exist. Where a tool needs clang, a shim around `zig cc` (pip ziglang 0.17.1) was used for scriptc, scriptgo and perry (assembler), and g++ stood in for clang++ for geatsc. That can change binary sizes and speeds for those tools. visaljs used system gcc. Oseo downloaded its own zig 0.16.

## Not covered (honest gaps)
- **Quench**: no packaged releases. Source build (Rust, cargo) needs far more than this 1 GB box (geatsc/lodash builds were already OOM-killed here). Not benchmarked. A bigger box (8 GB+) would fix this.
- **Blue** (bluejs.dev / bluejs-team/BlueJS): site returned nothing, repo last pushed 2026-05-15, GUI-focused. Not benchmarked.
- **AssemblyScript**: different language (typed subset to Wasm), not plain JS/TS. Not benchmarked.
- **geatsc feature tests**: only 17 of 68 (every 4th snippet), because each build takes about 17 s.
- Feature tests are my own 68 small snippets (ES2015 to ES2025, TC39 drafts, dynamic features), not test262. Each prints PASS inside try/catch. Node 22 passes most and fails drafts it lacks. Project test262 claims are listed in the notes, not re-measured.
- Libraries (lodash, marked, acorn, dayjs) were bundled to one ESM file with rolldown first, then compiled. Direct node_modules resolution was not tested.

## Performance (wall time / peak RSS)

| tool | hello | fib | mandel | sieve | strings | nbody | poly | app | asyncp | lib_lodash | lib_marked | lib_acorn | lib_dayjs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| node | 0.021s / 42MB | 0.790s / 46MB | 0.239s / 50MB | 0.485s / 114MB | 0.154s / 98MB | 0.520s / 51MB | 0.108s / 50MB | 0.317s / 130MB | 0.088s / 78MB | n/a | n/a | n/a | n/a |
| bun-run | 0.005s / 12MB | 0.559s / 19MB | 0.224s / 21MB | 0.407s / 83MB | 0.143s / 120MB | 0.092s / 24MB | 0.077s / 38MB | 0.168s / 132MB | 0.039s / 42MB | n/a | n/a | n/a | n/a |
| bun-aot (canary 1.4.6) | 0.005s / 15MB | 0.284s / 15MB | 0.234s / 15MB | 0.360s / 71MB | 0.051s / 58MB | 0.051s / 16MB | 0.031s / 16MB | 0.127s / 101MB | 0.015s / 28MB | 0.051s / 61MB | 0.081s / 31MB | 0.056s / 38MB | 0.091s / 32MB |
| porffor | 0.005s / 7MB | 0.742s / 7MB | 0.208s / 7MB | 0.752s / 123MB | 0.107s / 60MB | 1.174s / 7MB | 1.794s / 7MB | 0.554s / 132MB | 0.081s / 39MB | build fail | 0.311s / 9MB | 0.473s / 21MB | build fail |
| scriptc | 0.005s / 6MB | 0.229s / 7MB | 0.153s / 7MB | 0.340s / 11MB | 0.031s / 30MB | 0.046s / 7MB | 0.051s / 7MB | 0.081s / 99MB | 0.031s / 39MB | build fail | build fail | build fail | build fail |
| scriptgo | 0.005s / 7MB | 0.396s / 7MB | 0.207s / 7MB | 1.017s / 65MB | crash rc=-9 | 0.66s WRONG OUT | crash/timeout | crash/timeout | crash rc=-6 | build fail | build fail | build fail | build fail |
| oseo | 0.005s / 7MB | crash rc=-9 | crash rc=-9 | crash/timeout | crash rc=-9 | build fail | build fail | crash/timeout | crash rc=-9 | build fail | build fail | build fail | crash/timeout |
| perry | 0.005s / 6MB | 0.509s / 7MB | 0.208s / 7MB | 0.453s / 56MB | 0.112s / 91MB | 0.183s / 7MB | 0.645s / 16MB | 0.371s / 152MB | 0.249s / 90MB | crash rc=1 | 0.701s / 19MB | 1.453s / 127MB | 0.935s / 21MB |
| visaljs | 0.005s / 7MB | 0.437s / 7MB | 0.214s / 7MB | 0.803s / 57MB | 0.142s / 48MB | 1.262s / 7MB | 2.297s / 7MB | 0.702s / 124MB | 0.077s / 33MB | crash rc=1 | 0.432s / 10MB | 0.528s / 17MB | 0.779s / 8MB |
| js2wasm (wasm in node) | 0.506s / 170MB | 1.117s / 172MB | 0.882s / 170MB | 2.089s / 528MB | 0.80s WRONG OUT | crash/timeout | crash/timeout | crash rc=1 | 0.51s WRONG OUT | build fail | crash rc=1 | crash rc=1 | build fail |
| geatsc (C++ via g++) | 0.005s / 7MB | 0.320s / 7MB | 0.229s / 7MB | 0.458s / 28MB | build fail | 0.087s / 7MB | build fail | 0.620s / 292MB | 0.051s / 28MB | build fail | build fail | build fail | build fail |
| oseo (JS input) | 0.005s / 8MB | crash rc=-9 | crash rc=-9 | crash/timeout | n/a | n/a | n/a | n/a | n/a | build fail | build fail | build fail | crash/timeout |

Programs (lib_* = bundled npm library workloads: lodash groupBy/chain/cloneDeep on 200k items, marked 3000 renders, acorn parse 10x, dayjs 50k formats): hello (startup), fib(40), mandelbrot 1600x1200, sieve 5x10M + 2M array loop, strings (concat, split, Map, regex), nbody 1M steps (classes), poly (class hierarchy raytrace 1800x1200), app (150k records, Map grouping, sort, JSON round trip, closures), asyncp (300k awaits).

## Binary size and build time

| tool | hello size | app size | build time hello | build time app |
|---|---|---|---|---|
| bun-aot (canary 1.4.6) | 68.94 MB | 69.67 MB | 0.2s | 0.2s |
| porffor | 0.15 MB | 0.46 MB | 2.6s | 7.5s |
| scriptc | 0.08 MB | 0.70 MB | 0.4s | 0.4s |
| scriptgo | 7.58 MB | 7.75 MB | 0.3s | 0.3s |
| oseo | 4.39 MB | 4.63 MB | 0.9s | 1.0s |
| perry | 0.01 MB | 7.50 MB | 0.2s | 2.3s |
| visaljs | 0.29 MB | 1.91 MB | 1.3s | 16.8s |
| js2wasm (wasm in node) | 0.00 MB | 0.03 MB | 1.4s | 1.8s |
| geatsc (C++ via g++) | 0.46 MB | 0.69 MB | 16.8s | 24.9s |
| oseo (JS input) | 4.39 MB | n/a | 0.2s | n/a |

Notes: scriptc and oseo build times look low because they cache precompiled runtimes after the first build. Perry hello is tiny (14 KB) because it links no runtime for console.log only; real programs are about 7 MB.

## Feature / spec coverage (68 snippets)

P = compiled and printed PASS, C = compile failed, F = compiled but wrong/crash at run time.

| tool | tested | PASS | compile fail | run fail |
|---|---|---|---|---|
| bun-aot (canary 1.4.6) | 68/68 | 64 | 1 | 3 |
| porffor | 68/68 | 63 | 1 | 4 |
| perry | 68/68 | 59 | 1 | 8 |
| scriptc | 68/68 | 37 | 27 | 4 |
| scriptgo | 68/68 | 14 | 47 | 7 |
| visaljs | 68/68 | 50 | 4 | 14 |
| oseo | 68/68 | 55 | 5 | 8 |
| js2wasm (wasm in node) | 68/68 | 37 | 2 | 29 |
| geatsc (C++ via g++) | 17/68 | 6 | 9 | 2 |

### Per-feature matrix

| feature | bun-aot (canary 1.4.6) | porffor | perry | scriptc | scriptgo | visaljs | oseo | js2wasm (wasm in node) | geatsc (C++ via g++) |
|---|---|---|---|---|---|---|---|---|---|
| draft_array_zip_pattern_matching_pipeline | C | C | C | C | C | C | C | F | C |
| draft_arraybuffer_immutable_upsert | P | P | F | C | C | P | P | P | - |
| draft_async_context_iter_sequencing | F | F | F | F | F | F | F | F | - |
| draft_await_dictionary_iter_concat | P | P | P | C | C | F | P | P | - |
| draft_decorators | P | P | F | C | C | C | C | F | C |
| draft_error_isError | P | P | P | P | C | F | P | P | - |
| draft_json_parse_source | P | P | P | C | C | P | P | F | - |
| draft_math_sumPrecise | P | P | F | C | C | F | P | F | - |
| draft_shadowrealm | F | F | F | C | C | F | F | F | F |
| draft_temporal | P | P | P | F | C | F | F | P | - |
| draft_using_declarations | P | P | P | P | C | C | P | F | - |
| dyn_arguments_callee_getter | F | F | P | C | C | F | P | F | - |
| dyn_date_intl | P | P | P | C | F | F | F | P | C |
| dyn_error_stack_and_throw_types | P | P | P | C | C | P | F | P | - |
| dyn_eval | P | P | P | F | C | F | F | P | - |
| dyn_json_roundtrip | P | P | P | P | P | P | P | F | - |
| dyn_label_getter_setter_inherit | P | P | P | P | C | P | P | P | P |
| dyn_new_function | P | P | P | C | C | F | C | P | - |
| dyn_prototype_mutation_defineProperty | P | P | P | C | C | P | P | F | - |
| dyn_regex_backtracking_sticky | P | P | P | P | P | P | P | P | - |
| dyn_timers_microtask_order | P | P | P | P | C | P | F | C | P |
| dyn_with_statement | P | P | P | C | C | C | P | P | - |
| es2015_classes_getters_static | P | P | P | C | C | P | P | P | - |
| es2015_destructuring_spread | P | P | P | C | C | P | P | F | - |
| es2015_generators | P | P | P | P | C | P | P | F | C |
| es2015_labeled_loops_switch | P | P | P | P | P | P | P | P | - |
| es2015_map_set_weak | P | P | P | P | C | P | P | P | - |
| es2015_proxy_reflect | P | P | P | C | C | P | P | F | - |
| es2015_symbol_iterator_custom | P | P | P | P | C | P | P | F | P |
| es2015_tagged_template | P | P | P | P | C | P | P | F | - |
| es2015_typedarrays | P | P | P | P | C | P | P | P | - |
| es2016_exponent | P | P | P | P | P | P | P | P | - |
| es2017_async_await | P | P | P | P | C | P | P | P | P |
| es2017_object_entries_values | P | P | P | P | P | P | P | F | - |
| es2017_sharedarraybuffer_atomics | P | P | P | P | P | F | P | P | - |
| es2018_async_generators_forawait | P | P | P | P | C | P | P | P | - |
| es2018_object_rest_spread | P | P | P | P | P | P | P | F | P |
| es2018_regex_named_lookbehind | P | P | P | P | F | P | P | P | - |
| es2019_array_sort_stable | P | P | P | P | C | P | P | P | - |
| es2019_flat_fromEntries | P | P | P | C | F | P | P | F | - |
| es2019_optional_catch_binding | P | P | P | P | P | P | P | P | P |
| es2020_bigint | P | P | F | P | P | P | P | P | - |
| es2020_dynamic_import | P | P | F | C | C | P | C | P | - |
| es2020_matchAll_replaceAll | P | P | P | P | P | P | P | P | - |
| es2020_optional_chaining_nullish | P | P | P | C | C | P | P | P | C |
| es2020_promise_allSettled_globalThis | P | P | P | P | C | P | P | P | - |
| es2021_logical_assign_numsep | P | P | P | P | C | P | P | P | - |
| es2021_promise_any_aggregate | P | P | P | C | C | P | P | P | - |
| es2021_weakref_finalization | P | P | P | P | C | P | P | F | C |
| es2022_class_fields_private_static_block | P | P | P | C | C | P | P | P | - |
| es2022_regex_d_flag | P | P | P | C | C | P | P | P | - |
| es2022_toplevel_await_at_error_cause | P | P | P | P | C | P | P | F | - |
| es2023_array_copy_methods | P | P | P | P | P | P | P | P | C |
| es2023_hashbang_symbols_weakmap | P | P | P | F | P | P | P | P | - |
| es2024_array_buffer_resize_transfer | P | P | P | P | C | P | P | F | - |
| es2024_groupby_withResolvers | P | P | P | C | C | P | P | F | - |
| es2024_regex_v_flag | P | P | P | P | F | P | P | P | C |
| es2024_string_wellformed_atomics_waitasync | P | P | P | P | P | P | P | P | - |
| es2025_array_fromAsync | P | P | P | C | C | F | P | P | - |
| es2025_float16_math_f16round | P | F | P | P | C | P | P | F | - |
| es2025_iterator_helpers | P | P | P | C | F | F | P | F | C |
| es2025_json_modules_import_attributes | P | P | F | C | C | P | C | F | - |
| es2025_promise_try | P | P | P | P | C | P | P | F | - |
| es2025_regexp_escape | P | P | P | P | C | P | P | F | - |
| es2025_regexp_modifiers_duplicate_named | P | P | P | P | F | P | P | C | F |
| es2025_set_methods | P | P | P | P | P | P | P | P | - |
| es2025_uint8array_base64 | P | P | P | C | C | F | P | F | - |
| node_process_argv_env_fs | P | P | P | P | C | P | F | F | - |

### Failure reasons (first line)

- bun-aot (canary 1.4.6) / draft_array_zip_pattern_matching_pipeline: compile:     at /tmp/bench/featts/draft_array_zip_pattern_matching_pipeline.ts:2:22
- bun-aot (canary 1.4.6) / draft_async_context_iter_sequencing: FAIL no AsyncContext
- bun-aot (canary 1.4.6) / draft_shadowrealm: FAIL ShadowRealm is not defined
- bun-aot (canary 1.4.6) / dyn_arguments_callee_getter: FAIL mapped
- porffor / draft_array_zip_pattern_matching_pipeline: compile: Node.js v26.12.0
- porffor / draft_async_context_iter_sequencing: FAIL no AsyncContext
- porffor / draft_shadowrealm: FAIL ShadowRealm is not defined
- porffor / dyn_arguments_callee_getter: FAIL mapped
- porffor / es2025_float16_math_f16round: FAIL no f16
- perry / draft_array_zip_pattern_matching_pipeline: compile: Collecting modules...
- perry / draft_arraybuffer_immutable_upsert: FAIL value is not a function
- perry / draft_async_context_iter_sequencing: FAIL no AsyncContext
- perry / draft_decorators: FAIL bad
- perry / draft_math_sumPrecise: FAIL value is not a function
- perry / draft_shadowrealm: FAIL ShadowRealm is not defined
- perry / es2020_bigint: FAIL bad
- perry / es2020_dynamic_import: avascript,export default 1': loading JavaScript modules at runtime is not available in this native build (including runtime plugins, custom 
- perry / es2025_json_modules_import_attributes: a:application/json,{"a":1}': loading JavaScript modules at runtime is not available in this native build (including runtime plugins, custom 
- scriptc / draft_array_zip_pattern_matching_pipeline: compile: 1 error.
- scriptc / draft_arraybuffer_immutable_upsert: compile: 1 error.
- scriptc / draft_async_context_iter_sequencing: FAIL no AsyncContext
- scriptc / draft_await_dictionary_iter_concat: compile: 1 error.
- scriptc / draft_decorators: compile: 2 errors.
- scriptc / draft_json_parse_source: compile: 2 errors.
- scriptc / draft_math_sumPrecise: compile: 1 error.
- scriptc / draft_shadowrealm: compile: 2 errors.
- scriptc / draft_temporal: FAIL Temporal is not defined
- scriptc / dyn_arguments_callee_getter: compile: 2 errors.
- scriptc / dyn_date_intl: compile: 1 error.
- scriptc / dyn_error_stack_and_throw_types: compile: 1 error.
- scriptc / dyn_eval: FAIL Code generation from strings disallowed for this context
- scriptc / dyn_new_function: compile: 1 error.
- scriptc / dyn_prototype_mutation_defineProperty: compile: 1 error.
- scriptc / dyn_with_statement: compile: 1 error.
- scriptc / es2015_classes_getters_static: compile: 1 error.
- scriptc / es2015_destructuring_spread: compile: 2 errors.
- scriptc / es2015_proxy_reflect: compile: 1 error.
- scriptc / es2019_flat_fromEntries: compile: 1 error.
- scriptc / es2020_dynamic_import: compile: 1 error.
- scriptc / es2020_optional_chaining_nullish: compile: 1 error.
- scriptc / es2021_promise_any_aggregate: compile: 1 error.
- scriptc / es2022_class_fields_private_static_block: compile: 2 errors.
- scriptc / es2022_regex_d_flag: compile: 2 errors.
- scriptc / es2023_hashbang_symbols_weakmap: FAIL Invalid value used as weak map key
- scriptc / es2024_groupby_withResolvers: compile: 1 error.
- scriptc / es2025_array_fromAsync: compile: 1 error.
- scriptc / es2025_iterator_helpers: compile: 1 error.
- scriptc / es2025_json_modules_import_attributes: compile: 1 error.
- scriptc / es2025_uint8array_base64: compile: 2 errors.
- scriptgo / draft_array_zip_pattern_matching_pipeline: compile:                        ~
- scriptgo / draft_arraybuffer_immutable_upsert: compile:             ~~~~~~~~~~~~
- scriptgo / draft_async_context_iter_sequencing: FAIL no AsyncContext
- scriptgo / draft_await_dictionary_iter_concat: compile: scriptgo: lower try: unsupported call target (kind: call, leftKind: property, leftText: toArray, recvKind: call, recvText: , args: 0)
- scriptgo / draft_decorators: compile:       ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
- scriptgo / draft_error_isError: compile: scriptgo: lower try: unknown function "Error.isError"
- scriptgo / draft_json_parse_source: compile:             ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
- scriptgo / draft_math_sumPrecise: compile: scriptgo: lower try: unknown function "Math.sumPrecise"
- scriptgo / draft_shadowrealm: compile:             ~~~~~~~~~~~~~~~~~~~~
- scriptgo / draft_temporal: compile: scriptgo: lower try: unsupported call target (kind: call, leftKind: property, leftText: add, recvKind: call, recvText: , args: 1)
- scriptgo / draft_using_declarations: compile: scriptgo: lower try: unknown identifier "globalThis"
- scriptgo / dyn_arguments_callee_getter: compile: scriptgo: lower try: unknown identifier "arguments"
- scriptgo / dyn_date_intl: FAIL intl
- scriptgo / dyn_error_stack_and_throw_types: compile: scriptgo: lower try: unknown object shape "ptr" for property "x"
- scriptgo / dyn_eval: compile:           ~~~~~~~~~~~
- scriptgo / dyn_label_getter_setter_inherit: compile: scriptgo: lower try: unknown class "B"
- scriptgo / dyn_new_function: compile:           ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
- scriptgo / dyn_prototype_mutation_defineProperty: compile: scriptgo: lower try: unknown identifier "A"
- scriptgo / dyn_timers_microtask_order: compile:             ~~~~~
- scriptgo / dyn_with_statement: compile:                    ~~~~~~~~~~~~~~~
- scriptgo / es2015_classes_getters_static: compile: scriptgo: lower try: unknown function "A.inc"
- scriptgo / es2015_destructuring_spread: compile: scriptgo: lower try: assignment type mismatch for "y": number := void
- scriptgo / es2015_generators: compile:                           ~~~~~~~~~~
- scriptgo / es2015_map_set_weak: compile:                                                                                          ~~~~~
- scriptgo / es2015_proxy_reflect: compile: 	/home/runner/work/scriptgo/scriptgo/cmd/scriptgo/main.go:63 +0x1ea
- scriptgo / es2015_symbol_iterator_custom: compile: scriptgo: lower try: for...of requires iterable array or string, got object:object
- scriptgo / es2015_tagged_template: compile:             ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
- scriptgo / es2015_typedarrays: compile: scriptgo: lower try: unknown function "b.reduce"
- scriptgo / es2017_async_await: compile: scriptgo: lower try: unknown identifier "globalThis"
- scriptgo / es2018_async_generators_forawait: compile: scriptgo: lower try: unsupported call target (kind: call, leftKind: property, leftText: then, recvKind: call, recvText: , args: 2)
- scriptgo / es2018_regex_named_lookbehind: invalid regular expression
- scriptgo / es2019_array_sort_stable: compile:             ~~~~~
- scriptgo / es2019_flat_fromEntries: FAIL bad
- scriptgo / es2020_dynamic_import: compile:       ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
- scriptgo / es2020_optional_chaining_nullish: compile: scriptgo: lower try: unknown object shape "ptr" for property "c"
- scriptgo / es2020_promise_allSettled_globalThis: compile: scriptgo: lower try: unknown identifier "globalThis"
- scriptgo / es2021_logical_assign_numsep: compile:           ~~~~~~~
- scriptgo / es2021_promise_any_aggregate: compile: scriptgo: lower try: unknown identifier "globalThis"
- scriptgo / es2021_weakref_finalization: compile:             ~~~~~
- scriptgo / es2022_class_fields_private_static_block: compile:                     ~~~~~~~~~~
- scriptgo / es2022_regex_d_flag: compile: scriptgo: lower try: operator "!==" does not support object:RegExpIndicesArray and number
- scriptgo / es2022_toplevel_await_at_error_cause: compile: scriptgo: lower try: operator "!==" does not support string and number
- scriptgo / es2024_array_buffer_resize_transfer: compile: scriptgo: lower try: unknown function "b.resize"
- scriptgo / es2024_groupby_withResolvers: compile: scriptgo: lower try: unknown object shape "Promise_unknown" for property "then"
- scriptgo / es2024_regex_v_flag: invalid regular expression
- scriptgo / es2025_array_fromAsync: compile: scriptgo: lower try: unknown identifier "globalThis"
- scriptgo / es2025_float16_math_f16round: compile: scriptgo: lower try: unknown function "Math.f16round"
- scriptgo / es2025_iterator_helpers: scriptgo array access failed
- scriptgo / es2025_json_modules_import_attributes: compile:       ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
- scriptgo / es2025_promise_try: compile: scriptgo: lower try: unsupported call target (kind: call, leftKind: property, leftText: then, recvKind: call, recvText: , args: 2)
- scriptgo / es2025_regexp_escape: compile: scriptgo: lower try: unknown function "RegExp.escape"
- scriptgo / es2025_regexp_modifiers_duplicate_named: invalid regular expression
- scriptgo / es2025_uint8array_base64: compile: scriptgo: lower try: unsupported call target (kind: call, leftKind: property, leftText: toBase64, recvKind: new, recvText: , args: 0)
- scriptgo / node_process_argv_env_fs: compile: scriptgo: lower try: unknown function "require"
- visaljs / draft_array_zip_pattern_matching_pipeline: compile: /tmp/bench/feat/draft_array_zip_pattern_matching_pipeline.js:2:22: SyntaxError: Unexpected token
- visaljs / draft_async_context_iter_sequencing: FAIL no AsyncContext
- visaljs / draft_await_dictionary_iter_concat: FAIL Iterator is not defined
- visaljs / draft_decorators: compile: feat/draft_decorators.js:2:82: not supported yet: decorators
- visaljs / draft_error_isError: FAIL Error.isError is not a function
- visaljs / draft_math_sumPrecise: FAIL Math.sumPrecise is not a function
- visaljs / draft_shadowrealm: FAIL ShadowRealm is not defined
- visaljs / draft_temporal: FAIL Temporal is not defined
- visaljs / draft_using_declarations: compile: feat/draft_using_declarations.js:2:8: not supported yet: `using` declarations
- visaljs / dyn_arguments_callee_getter: FAIL mapped
- visaljs / dyn_date_intl: FAIL intl
- visaljs / dyn_eval: FAIL eval() isn't supported: code can't be compiled at run time
- visaljs / dyn_new_function: FAIL Function() constructor needs eval, which isn't supported
- visaljs / dyn_with_statement: compile: /tmp/bench/feat/dyn_with_statement.js:2:19: SyntaxError: 'with' statements are not allowed
- visaljs / es2017_sharedarraybuffer_atomics: FAIL SharedArrayBuffer is not defined
- visaljs / es2025_array_fromAsync: FAIL TypeError: undefined is not a function
- visaljs / es2025_iterator_helpers: FAIL (intermediate value).values(...).filter is not a function
- visaljs / es2025_uint8array_base64: FAIL (intermediate value).toBase64 is not a function
- oseo / draft_array_zip_pattern_matching_pipeline: compile: /tmp/bench/featts/draft_array_zip_pattern_matching_pipeline.ts:2:21: error[OSEO0001]: Source could not be parsed.
- oseo / draft_async_context_iter_sequencing: FAIL no AsyncContext
- oseo / draft_decorators: compile: /tmp/bench/featts/draft_decorators.ts:2:82: error[OSEO0001]: Source could not be parsed.
- oseo / draft_shadowrealm: FAIL ShadowRealm is not defined.
- oseo / draft_temporal: FAIL Temporal is not defined.
- oseo / dyn_date_intl: FAIL intl
- oseo / dyn_error_stack_and_throw_types: FAIL stack
- oseo / dyn_eval: /tmp/bench/featts/dyn_eval.ts:2:9: error[OSEO1001]: eval compiles source text at run time, which is outside the admitted profile.
- oseo / dyn_new_function: compile: /tmp/bench/featts/dyn_new_function.ts:2:9: error[OSEO1001]: The Function constructor requires dynamic source and is unsupported in M5.
- oseo / dyn_timers_microtask_order: FAIL queueMicrotask is not defined. FAIL m,t
- oseo / es2020_dynamic_import: compile: file:///tmp/bench/featts/es2020_dynamic_import.ts:2:13: error[OSEO3001]: Unsupported module specifier 'data:text/javascript,export default 1'.
- oseo / es2025_json_modules_import_attributes: compile: /tmp/bench/featts/es2025_json_modules_import_attributes.ts:2:6: error[OSEO1001]: ImportExpression is outside the M1 profile.
- oseo / node_process_argv_env_fs: FAIL require is not defined.
- js2wasm (wasm in node) / draft_array_zip_pattern_matching_pipeline: FAIL  is not defined t/feat/js2wasm/draft_array_zip_pattern_matching_pipeline/draft_array_zip_pattern_matching_pipeline.imports.js is not sp
- js2wasm (wasm in node) / draft_async_context_iter_sequencing: FAIL no AsyncContext //tmp/b/j2out/feat/js2wasm/draft_async_context_iter_sequencing/draft_async_context_iter_sequencing.imports.js is not sp
- js2wasm (wasm in node) / draft_decorators: FAIL bad E_JSON] Warning: Module type of file:///tmp/b/j2out/feat/js2wasm/draft_decorators/draft_decorators.imports.js is not specified and 
- js2wasm (wasm in node) / draft_json_parse_source: FAIL bad g: Module type of file:///tmp/b/j2out/feat/js2wasm/draft_json_parse_source/draft_json_parse_source.imports.js is not specified and 
- js2wasm (wasm in node) / draft_math_sumPrecise: FAIL sumPrecise is not a function rning: Module type of file:///tmp/b/j2out/feat/js2wasm/draft_math_sumPrecise/draft_math_sumPrecise.imports
- js2wasm (wasm in node) / draft_shadowrealm: FAIL ShadowRealm is not defined JSON] Warning: Module type of file:///tmp/b/j2out/feat/js2wasm/draft_shadowrealm/draft_shadowrealm.imports.j
- js2wasm (wasm in node) / draft_using_declarations: FAIL not disposed  Module type of file:///tmp/b/j2out/feat/js2wasm/draft_using_declarations/draft_using_declarations.imports.js is not speci
- js2wasm (wasm in node) / dyn_arguments_callee_getter: FAIL bad e type of file:///tmp/b/j2out/feat/js2wasm/dyn_arguments_callee_getter/dyn_arguments_callee_getter.imports.js is not specified and 
- js2wasm (wasm in node) / dyn_json_roundtrip: FAIL "undefined" is not valid JSON ON] Warning: Module type of file:///tmp/b/j2out/feat/js2wasm/dyn_json_roundtrip/dyn_json_roundtrip.import
- js2wasm (wasm in node) / dyn_prototype_mutation_defineProperty: FAIL bad p/b/j2out/feat/js2wasm/dyn_prototype_mutation_defineProperty/dyn_prototype_mutation_defineProperty.imports.js is not specified and 
- js2wasm (wasm in node) / dyn_timers_microtask_order: compile: /tmp/bench/featts/dyn_timers_microtask_order.ts:3:39 - warning: Property 'message' does not exist on type '{}'.
- js2wasm (wasm in node) / es2015_destructuring_spread: FAIL bad e type of file:///tmp/b/j2out/feat/js2wasm/es2015_destructuring_spread/es2015_destructuring_spread.imports.js is not specified and 
- js2wasm (wasm in node) / es2015_generators: FAIL value is not iterable JSON] Warning: Module type of file:///tmp/b/j2out/feat/js2wasm/es2015_generators/es2015_generators.imports.js is 
- js2wasm (wasm in node) / es2015_proxy_reflect: FAIL bad Warning: Module type of file:///tmp/b/j2out/feat/js2wasm/es2015_proxy_reflect/es2015_proxy_reflect.imports.js is not specified and 
- js2wasm (wasm in node) / es2015_symbol_iterator_custom: FAIL [object Object] is not iterable pe of file:///tmp/b/j2out/feat/js2wasm/es2015_symbol_iterator_custom/es2015_symbol_iterator_custom.impo
- js2wasm (wasm in node) / es2015_tagged_template: FAIL Array method called on null or undefined ing: Module type of file:///tmp/b/j2out/feat/js2wasm/es2015_tagged_template/es2015_tagged_temp
- js2wasm (wasm in node) / es2017_object_entries_values: FAIL bad type of file:///tmp/b/j2out/feat/js2wasm/es2017_object_entries_values/es2017_object_entries_values.imports.js is not specified and 
- js2wasm (wasm in node) / es2018_object_rest_spread: FAIL bad odule type of file:///tmp/b/j2out/feat/js2wasm/es2018_object_rest_spread/es2018_object_rest_spread.imports.js is not specified and 
- js2wasm (wasm in node) / es2019_flat_fromEntries: FAIL jsArr.flat is not a function g: Module type of file:///tmp/b/j2out/feat/js2wasm/es2019_flat_fromEntries/es2019_flat_fromEntries.imports
- js2wasm (wasm in node) / es2021_weakref_finalization: FAIL No dependency provided for extern class "FinalizationRegistry" e type of file:///tmp/b/j2out/feat/js2wasm/es2021_weakref_finalization/e
- js2wasm (wasm in node) / es2022_toplevel_await_at_error_cause: FAIL cause tmp/b/j2out/feat/js2wasm/es2022_toplevel_await_at_error_cause/es2022_toplevel_await_at_error_cause.imports.js is not specified an
- js2wasm (wasm in node) / es2024_array_buffer_resize_transfer: FAIL resize is not a function //tmp/b/j2out/feat/js2wasm/es2024_array_buffer_resize_transfer/es2024_array_buffer_resize_transfer.imports.js 
- js2wasm (wasm in node) / es2024_groupby_withResolvers: FAIL object is not iterable (cannot read property Symbol(Symbol.iterator)) type of file:///tmp/b/j2out/feat/js2wasm/es2024_groupby_withResol
- js2wasm (wasm in node) / es2025_float16_math_f16round: FAIL no f16 type of file:///tmp/b/j2out/feat/js2wasm/es2025_float16_math_f16round/es2025_float16_math_f16round.imports.js is not specified a
- js2wasm (wasm in node) / es2025_iterator_helpers: FAIL filter is not a function g: Module type of file:///tmp/b/j2out/feat/js2wasm/es2025_iterator_helpers/es2025_iterator_helpers.imports.js 
- js2wasm (wasm in node) / es2025_json_modules_import_attributes: FAIL Module "data:application/json,{"a":1}" needs an import attribute of "type: json" p/b/j2out/feat/js2wasm/es2025_json_modules_import_attr
- js2wasm (wasm in node) / es2025_promise_try: FAIL try is not a function ON] Warning: Module type of file:///tmp/b/j2out/feat/js2wasm/es2025_promise_try/es2025_promise_try.imports.js is 
- js2wasm (wasm in node) / es2025_regexp_escape: FAIL escape is not a function Warning: Module type of file:///tmp/b/j2out/feat/js2wasm/es2025_regexp_escape/es2025_regexp_escape.imports.js 
- js2wasm (wasm in node) / es2025_regexp_modifiers_duplicate_named: compile: /tmp/bench/featts/es2025_regexp_modifiers_duplicate_named.ts:2:64 - error: Invalid regular expression: /(?<y>a)|(?<y>b)/
- js2wasm (wasm in node) / es2025_uint8array_base64: FAIL toBase64 is not a function  Module type of file:///tmp/b/j2out/feat/js2wasm/es2025_uint8array_base64/es2025_uint8array_base64.imports.j
- js2wasm (wasm in node) / node_process_argv_env_fs: FAIL require is not defined  Module type of file:///tmp/b/j2out/feat/js2wasm/node_process_argv_env_fs/node_process_argv_env_fs.imports.js is
- geatsc (C++ via g++) / draft_array_zip_pattern_matching_pipeline: compile:   refusal  {"stage":"census","key":"census:return:return-depends-on-unresolved-binding","reason":"return-depends-on-unresolved-binding","owner":"<anonymous> @in
- geatsc (C++ via g++) / draft_decorators: compile:   refusal  {"stage":"lower","key":"lower:blocked","reason":"a call range-copies a spread argument into a convention that declares no rest slot; a spread contrib
- geatsc (C++ via g++) / draft_shadowrealm: FAIL a referenced name is not defined
- geatsc (C++ via g++) / dyn_date_intl: compile:   refusal  {"stage":"census","key":"census:parameter:function-escapes","reason":"function-escapes:uncounted-member-reference","owner":"<MethodSignature>(chunk) 
- geatsc (C++ via g++) / es2015_generators: compile:   refusal  {"stage":"print","key":"abrupt-edge:suspend","reason":"cpp emission refuses to lower \"abrupt-edge:suspend\": a yield whose own value is read needs t
- geatsc (C++ via g++) / es2020_optional_chaining_nullish: compile:            reason ends: no runtime conversion is installed from undefined to null
- geatsc (C++ via g++) / es2021_weakref_finalization: compile:   refusal  {"stage":"census","key":"census:bag:no-uses","reason":"bag:no-uses","owner":"index.ts:2"}
- geatsc (C++ via g++) / es2023_array_copy_methods: compile:   refusal  {"stage":"print","key":"property-access:array-object:get:false","reason":"cpp emission refuses to lower \"property-access:array-object:get:false\": \
- geatsc (C++ via g++) / es2024_regex_v_flag: compile:   refusal  {"stage":"census","key":"census:parameter:function-escapes","reason":"function-escapes:uncounted-member-reference","owner":"<MethodSignature>(chunk) 
- geatsc (C++ via g++) / es2025_iterator_helpers: compile:   refusal  {"stage":"census","key":"census:local:write-unresolved","reason":"write-unresolved","owner":"r (/tmp/bench/out/feat/geatsc/es2025_iterator_helpers_pr
- geatsc (C++ via g++) / es2025_regexp_modifiers_duplicate_named: FAIL Invalid regular expression: /(?i:a)b/

## Per-tool notes

- **bun-aot (canary 1.4.6)**: oven-sh/bun. `bun compile`; docs call AOT experimental. Only in canary 1.4.6; stable 1.4.5 has no AOT (flag ignored). Output embeds the Bun runtime without JIT. Docs caveats: untyped code can be slower, type errors stop the build, built-ins read-only, no cross-compile.
- **bun --compile (stable 1.4.5, JIT, not AOT)**: Reference only: bundles source plus the full Bun runtime and JIT.
- **porffor**: porffor.dev, alpha 27 (2026-11-28). Claims 76.8% of 1,295 npm packages compile. JS to C to native. Own engine semantics, no JIT.
- **perry**: PerryTS/perry, 5.1k stars, MIT, Rust+LLVM, v0.5.1665, pushed 2026-11-30. TS/JS to native via SWC and LLVM.
- **scriptc**: vercel-labs/scriptc, 6.7k stars, Apache-2.0, v0.4.17, pushed 2026-11-30. Experimental, statically typed TS subset to native (LLVM).
- **scriptgo**: pilotworks/scriptgo, 7 stars, MIT, v0.1.0-alpha.7, pushed 2026-10-25. Go + LLVM IR, TS only. README: 4,154 test262 passes (23.6% of attempted) on a 25k subset.
- **oseo**: dahlia/oseo, 27 stars, GPL-3.0, v0.1.0, pushed 2026-11-30. Compiles every function to native via C and zig, types as guarded hints, no JIT.
- **visaljs**: invisal/visaljs, 13 stars, MIT, v0.0.11, last push 2026-10-25. JS to C to native binary, strong node:http/Express/Next.js focus, node module compat claims.
- **js2wasm (wasm in node)**: loopdive/js2, 70 stars, Apache-2.0, v0.71.0, pushed 2026-11-30. Self-described early research prototype. JS/TS to WasmGC; README claims 88.1% standalone test262 (48,232 tests). Runtime numbers here include node startup.
- **geatsc (C++ via g++)**: geastack/compiler, 61 stars, Apache-2.0, npm @geastack/compiler 1.0.73, pushed 2026-11-30. TS to C++ for GeaStack targets (embedded to servers). Needs typed TS.

Star counts and dates are from the GitHub API on 2026-12-01 (see roundup links). Project claims (test262 percentages, npm compatibility) are the projects own, not re-measured here.

## Caveats observed
- scriptgo: wrong output on nbody and killed (out of memory, about 1.7 GB) on strings; poly hit the 25 s limit. Built with zig clang shim and without zlib/brotli linking, which may matter.
- oseo: v0.1.0 rejects TS parameter properties (nbody, poly). fib, mandel, sieve, strings, asyncp built but were killed or hit the time limit after runaway memory (about 1.7 GB peak); only hello ran. Programs were given as TS with annotations; Retried with plain JS input (row oseo (JS input) in the raw JSON): same result, memory still runs to about 1.7 GB, so this is a real memory problem on this box (fib(30) alone runs in 1.3 s but fib(40) is killed).
- js2wasm: wrong output or timeouts on strings, nbody, poly, app. Wall times include loading node and the JS host imports (hello takes 0.5 s).
- geatsc: strings and poly failed to build (unsupported/undeclared constructs in generated C++). Each build takes about 17 s because of g++ -flto.
- Libraries: bun AOT passes all 4. perry passes marked, acorn, dayjs but lodash fails at run time (unsupported with statement). porffor builds marked and acorn only (lodash and dayjs fail to build). visaljs passes marked, acorn, dayjs; lodash fails at run time (Function constructor unsupported). scriptc, scriptgo and oseo reject lodash, marked, acorn at build (untyped/dynamic code). js2wasm fails lodash, marked and acorn. geatsc fails all (lodash build killed by memory).
- bun AOT: output is a copy of the Bun runtime without JIT, so size is 69 MB vs 109 MB for a normal bun --compile. It was fast on these typed programs.