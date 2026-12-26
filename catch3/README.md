<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Catch3 Beside GoogleTest, Catch2 and Boost.Test

What a C++ developer waits for when compiling, discovering, running, and reporting the same test suite with each framework.

## The Workload

`generate.py` writes the same C++17 workloads for all four frameworks (`catch3`, `catch2`, `gtest`, `boost`), sharing one
common header (`common/work.hpp`) whose `noinline` functions prevent the compiler from constant-folding assertions away:

- **`suite_small`:** 1 translation unit, 50 test cases, 500 scalar assertions.
- **`suite_medium`:** `N` translation units (default 20), 50 test cases per TU (1,000 tests, 10,000 assertions).
- **`bench_assertions`:** 100,000 scalar equality assertions (`REQUIRE` / `EXPECT_EQ` / `BOOST_TEST`) and 10,000 string
  and vector matcher assertions (`REQUIRE_THAT` / `EXPECT_THAT` / `BOOST_TEST(..., per_element())`).

All four frameworks compile with the same compiler (`g++` by default), `-std=c++17 -O2 -DNDEBUG`, Ninja, and the same
`--jobs` worker count. Each framework links its recommended precompiled main library (`Catch3::Catch3WithMain`,
`Catch2::Catch2WithMain`, `GTest::gmock_main`, `Boost::unit_test_framework` via `BOOST_TEST_DYN_LINK`).

## The Scenarios

| Scenario | What is measured |
| --- | --- |
| `compile_small` | Clean Ninja build wall time of `suite_small` |
| `compile_medium` | Clean Ninja build wall time and peak aggregate RSS (`/proc`, 10 ms sampling) of `suite_medium` |
| `binary_size_small`, `binary_size_medium` | Stripped Release binary size in bytes |
| `list_tests` | Test discovery (`--list=names`, `--list-tests`, `--gtest_list_tests`, `--list_content`) on `suite_medium` |
| `filter_single` | Filter and run 1 test out of 1,000 (`suite_000/test_000_000`) |
| `assert_scalar` | Runtime of 100,000 scalar equality assertions |
| `assert_matchers` | Runtime of 10,000 string + vector matcher assertions |
| `run_suite_1t` | Full `suite_medium` execution in a single process |
| `run_suite_mt` | Full `suite_medium` execution across `J` parallel workers |
| `junit_xml` | Full `suite_medium` execution writing JUnit XML output to disk |

All frameworks are benchmarked interleaved inside one job on the same machine, rotating execution order each round so
thermal or runner drift affects every candidate equally.

## What to Know About Each Framework

- **Catch3** defaults to a multi-process runner (`--jobs=0`, one worker per hardware thread) and persists `.catch3` run
  history. For clean single-process comparisons (`list_tests`, `filter_single`, `assert_*`, `run_suite_1t`, `junit_xml`),
  Catch3 runs with `--in-process --no-history --no-config`; for `run_suite_mt`, Catch3 uses its native `--jobs=J --no-history --no-config`.
- **Catch2**, **GoogleTest**, and **Boost.Test** run in-process by default. For `run_suite_mt`, each uses its documented
  sharding mechanism across `J` concurrent worker processes (`--shard-count`/`--shard-index` for Catch2,
  `GTEST_TOTAL_SHARDS`/`GTEST_SHARD_INDEX` for GoogleTest, and suite-partitioned `--run_test` for Boost.Test).
- **Binary size note:** Catch3, Catch2, and GoogleTest link their precompiled libraries statically by default, whereas
  Boost.Test links dynamically (`BOOST_TEST_DYN_LINK` against `libboost_unit_test_framework.so`), so Boost.Test's
  executable size excludes its shared library.
- Features unique to Catch3 (property testing, mutation testing, per-test coverage) are excluded from this table so every
  row compares identical work.

## Running It

On GitHub: **Actions**, **Catch3**, **Run workflow**. Locally, with Python 3, CMake, Ninja, `g++`, and `Boost.Test` installed:

```sh
python3 catch3/generate.py work/medium --tus 20
python3 catch3/run.py work/medium work/results \
  --catch3-src /path/to/catch3 \
  --catch2-src /path/to/Catch2 \
  --gtest-src /path/to/googletest \
  --runs 7
```
