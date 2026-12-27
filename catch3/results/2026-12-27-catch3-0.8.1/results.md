<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Catch3 Benchmark Results

- **Date (UTC):** 2026-12-27T03:10:09Z
- **OS / Kernel:** Ubuntu 26.04.1 LTS (`7.0.0-1024-azure`, `x86_64`)
- **CPU / RAM:** AMD EPYC 7763 64-Core Processor (4 logical cores), 15.61 GiB RAM
- **Compiler / Tools:** `g++ (Ubuntu 15.2.0-16ubuntu1) 15.2.0`, `cmake version 4.5.1`, Ninja `1.13.2`
- **Hardware counters:** perf present but hardware counters unavailable/restricted
- **Workload:** `tus=20`, `tests_per_tu=50`, `runs=7`, `jobs=4`

## Versions

| Framework | Version / Ref |
| --- | --- |
| Catch3 | `0.8.1 (cbaebb43da)` |
| Catch2 | `v3.16.1 (0809213921)` |
| GoogleTest | `v1.18.0 (063de7e957)` |
| Boost.Test | `1.90` |

## Summary (Median, lower is better)

Relative ratio in parentheses compares each framework against **Catch3** (`> 1.00×` means Catch3 is faster/smaller; `< 1.00×` means the other framework is faster/smaller).

| Scenario | Catch3 | Catch2 | GoogleTest | Boost.Test |
| --- | --- | --- | --- | --- |
| Compile small (1 TU, 50 tests) | 2.569 s | 2.530 s (0.98×) | 4.126 s (1.61×) | 6.076 s (2.36×) |
| Compile medium (20 TUs, 1000 tests) | 23.518 s | 23.384 s (0.99×) | 38.474 s (1.64×) | 56.757 s (2.41×) |
| List all tests (medium) | 2.96 ms | 2.36 ms (0.80×) | 2.38 ms (0.80×) | 7.98 ms (2.70×) |
| Filter & run 1 test (medium) | 3.40 ms | 2.00 ms (0.59×) | 2.21 ms (0.65×) | 3.45 ms (1.01×) |
| Scalar assertions (100,000) | 3.08 ms | 2.55 ms (0.83×) | 1.56 ms (0.51×) | 14.81 ms (4.82×) |
| Matcher assertions (10,000) | 2.76 ms | 2.44 ms (0.88×) | 4.09 ms (1.48×) | 5.68 ms (2.06×) |
| Run medium suite (single-process) | 26.00 ms | 8.81 ms (0.34×) | 4.90 ms (0.19×) | 99.12 ms (3.81×) |
| Run medium suite (parallel, 4 workers) | 31.09 ms | 5.56 ms (0.18×) | 4.93 ms (0.16×) | 37.61 ms (1.21×) |
| Run medium suite + JUnit XML | 27.33 ms | 36.80 ms (1.35×) | 12.15 ms (0.44×) | 119.89 ms (4.39×) |

## Memory & Binary Size (lower is better)

| Scenario | Catch3 | Catch2 | GoogleTest | Boost.Test |
| --- | --- | --- | --- | --- |
| Compile medium Peak RSS | 707.3 MiB | 679.7 MiB (0.96×) | 1155.6 MiB (1.63×) | 1307.3 MiB (1.85×) |
| Stripped binary size (small) | 2116.1 KiB | 1015.4 KiB (0.48×) | 738.3 KiB (0.35×) | 434.3 KiB (0.21×) |
| Stripped binary size (medium) | 5428.1 KiB | 4323.4 KiB (0.80×) | 5490.3 KiB (1.01×) | 8238.3 KiB (1.52×) |

