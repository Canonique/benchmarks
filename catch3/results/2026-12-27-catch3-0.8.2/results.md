<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Catch3 Benchmark Results

- **Date (UTC):** 2026-12-27T12:57:28Z
- **OS / Kernel:** Ubuntu 26.04.1 LTS (`7.0.0-1024-azure`, `x86_64`)
- **CPU / RAM:** Intel(R) Xeon(R) 6973P-C (4 logical cores), 15.61 GiB RAM
- **Compiler / Tools:** `g++ (Ubuntu 15.2.0-16ubuntu1) 15.2.0`, `cmake version 4.5.1`, Ninja `1.13.2`
- **Hardware counters:** perf present but hardware counters unavailable/restricted
- **Workload:** `tus=20`, `tests_per_tu=50`, `runs=7`, `jobs=4`

## Versions

| Framework | Version / Ref |
| --- | --- |
| Catch3 | `0.8.2 (201c864d39)` |
| Catch2 | `v3.16.1 (0809213921)` |
| GoogleTest | `v1.18.0 (063de7e957)` |
| Boost.Test | `1.90` |

## Summary (Median, lower is better)

Relative ratio in parentheses compares each framework against **Catch3** (`> 1.00×` means Catch3 is faster/smaller; `< 1.00×` means the other framework is faster/smaller).

| Scenario | Catch3 | Catch2 | GoogleTest | Boost.Test |
| --- | --- | --- | --- | --- |
| Compile small (1 TU, 50 tests) | 1.699 s | 1.750 s (1.03×) | 2.972 s (1.75×) | 4.241 s (2.50×) |
| Compile medium (20 TUs, 1000 tests) | 13.545 s | 14.371 s (1.06×) | 24.348 s (1.80×) | 36.197 s (2.67×) |
| List all tests (medium) | 1.69 ms | 1.66 ms (0.98×) | 1.90 ms (1.12×) | 7.46 ms (4.41×) |
| Filter & run 1 test (medium) | 1.87 ms | 1.42 ms (0.76×) | 1.74 ms (0.93×) | 2.45 ms (1.31×) |
| Scalar assertions (100,000) | 1.59 ms | 1.96 ms (1.23×) | 1.04 ms (0.65×) | 10.21 ms (6.41×) |
| Matcher assertions (10,000) | 1.72 ms | 1.67 ms (0.97×) | 2.88 ms (1.67×) | 3.81 ms (2.21×) |
| Run medium suite (single-process) | 5.05 ms | 5.00 ms (0.99×) | 3.43 ms (0.68×) | 34.40 ms (6.81×) |
| Run medium suite (parallel, 4 workers) | 5.54 ms | 3.34 ms (0.60×) | 3.45 ms (0.62×) | 16.38 ms (2.96×) |
| Run medium suite + JUnit XML | 5.53 ms | 14.38 ms (2.60×) | 8.83 ms (1.60×) | 44.59 ms (8.06×) |

## Memory & Binary Size (lower is better)

| Scenario | Catch3 | Catch2 | GoogleTest | Boost.Test |
| --- | --- | --- | --- | --- |
| Compile medium Peak RSS | 724.5 MiB | 676.6 MiB (0.93×) | 1157.2 MiB (1.60×) | 1306.4 MiB (1.80×) |
| Stripped binary size (small) | 2156.2 KiB | 1015.4 KiB (0.47×) | 738.3 KiB (0.34×) | 434.3 KiB (0.20×) |
| Stripped binary size (medium) | 5508.2 KiB | 4323.4 KiB (0.78×) | 5490.3 KiB (1.00×) | 8238.3 KiB (1.50×) |

