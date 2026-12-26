<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Catch3 Benchmark Results

- **Date (UTC):** 2026-12-26T21:43:24Z
- **OS / Kernel:** Ubuntu 26.04.1 LTS (`7.0.0-1024-azure`, `x86_64`)
- **CPU / RAM:** AMD EPYC 7763 64-Core Processor (4 logical cores), 15.61 GiB RAM
- **Compiler / Tools:** `g++ (Ubuntu 15.2.0-16ubuntu1) 15.2.0`, `cmake version 4.5.1`, Ninja `1.13.2`
- **Hardware counters:** perf present but hardware counters unavailable/restricted
- **Workload:** `tus=20`, `tests_per_tu=50`, `runs=7`, `jobs=4`

## Versions

| Framework | Version / Ref |
| --- | --- |
| Catch3 | `0.8.0 (0879ceaf02)` |
| Catch2 | `v3.16.1 (0809213921)` |
| GoogleTest | `v1.18.0 (063de7e957)` |
| Boost.Test | `1.90` |

## Summary (Median, lower is better)

Relative ratio in parentheses compares each framework against **Catch3** (`> 1.00×` means Catch3 is faster/smaller; `< 1.00×` means the other framework is faster/smaller).

| Scenario | Catch3 | Catch2 | GoogleTest | Boost.Test |
| --- | --- | --- | --- | --- |
| Compile small (1 TU, 50 tests) | 2.595 s | 2.557 s (0.99×) | 4.135 s (1.59×) | 6.101 s (2.35×) |
| Compile medium (20 TUs, 1000 tests) | 23.506 s | 23.609 s (1.00×) | 38.404 s (1.63×) | 57.514 s (2.45×) |
| List all tests (medium) | 3.29 ms | 2.81 ms (0.85×) | 2.46 ms (0.75×) | 7.93 ms (2.41×) |
| Filter & run 1 test (medium) | 3.46 ms | 2.13 ms (0.61×) | 2.20 ms (0.64×) | 3.46 ms (1.00×) |
| Scalar assertions (100,000) | 14.00 ms | 2.58 ms (0.18×) | 1.58 ms (0.11×) | 14.56 ms (1.04×) |
| Matcher assertions (10,000) | 5.12 ms | 2.49 ms (0.49×) | 4.08 ms (0.80×) | 5.71 ms (1.11×) |
| Run medium suite (single-process) | 153.95 ms | 8.85 ms (0.06×) | 5.00 ms (0.03×) | 98.16 ms (0.64×) |
| Run medium suite (parallel, 4 workers) | 115.99 ms | 5.64 ms (0.05×) | 4.99 ms (0.04×) | 38.22 ms (0.33×) |
| Run medium suite + JUnit XML | 155.56 ms | 36.19 ms (0.23×) | 12.14 ms (0.08×) | 119.90 ms (0.77×) |

## Memory & Binary Size (lower is better)

| Scenario | Catch3 | Catch2 | GoogleTest | Boost.Test |
| --- | --- | --- | --- | --- |
| Compile medium Peak RSS | 710.2 MiB | 678.0 MiB (0.95×) | 1154.5 MiB (1.63×) | 1307.4 MiB (1.84×) |
| Stripped binary size (small) | 2104.1 KiB | 1015.4 KiB (0.48×) | 738.3 KiB (0.35×) | 434.3 KiB (0.21×) |
| Stripped binary size (medium) | 5420.1 KiB | 4323.4 KiB (0.80×) | 5490.3 KiB (1.01×) | 8238.3 KiB (1.52×) |

