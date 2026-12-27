<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Tazel 0.8.3 Beside Bazel, Gradle and Cargo, Small Project

- **Run:** [51949195995](https://github.com/Canonique/benchmarks/actions/runs/51949195995), 2026-12-26
- **Commit of this repository:** `fa6ea07`
- **Commands:** `dotnet run tazel/generate.cs -- <project> 10 10`, `dotnet run tazel/run.cs -- <project> <results> --runs 10`

10 libraries with 10 sources each, GCC, `-std=c++17 -O2`, 4 jobs, 10 runs of each scenario.

Machine: AMD EPYC 9V74 80-Core Processor, 4 logical processors, 15983 MiB, Ubuntu 26.04.1 LTS, Linux 7.0.0-1024-azure

```text
g++ (Ubuntu 15.2.0-16ubuntu1) 15.2.0
hyperfine 2.0.0
tazel 0.8.3 (.NET 10.0.16, linux-amd64)
bazel 9.4.0
Gradle 9.9.4
cargo 1.100.1 (3acc79c0c 2026-11-05)
```

### Clean build, daemon cold

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| raw | 10951 | 11247 | 11011 ± 143 | 10885 | 11360 |
| tazel | 12288 | 12442 | 12291 ± 97 | 12147 | 12490 |
| cargo | 13439 | 13663 | 13393 ± 241 | 12921 | 13665 |
| bazel | 15824 | 16113 | 15810 ± 234 | 15306 | 16226 |
| gradle | 19145 | 19579 | 19142 ± 368 | 18657 | 19605 |

### One source edited

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| raw | 374 | 383 | 375 ± 7 | 366 | 384 |
| bazel | 520 | 549 | 524 ± 15 | 510 | 563 |
| tazel | 768 | 820 | 778 ± 23 | 760 | 834 |
| gradle | 1340 | 1368 | 1336 ± 25 | 1289 | 1377 |
| cargo | 1449 | 1478 | 1452 ± 17 | 1431 | 1491 |

### Clean build, daemon warm

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 12478 | 12788 | 12489 ± 194 | 12146 | 12817 |
| bazel | 12520 | 12730 | 12496 ± 167 | 12268 | 12769 |
| cargo | 13203 | 13477 | 13226 ± 188 | 12982 | 13526 |
| gradle | 14325 | 14464 | 14318 ± 108 | 14125 | 14496 |

### No-op build

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 25 | 28 | 25 ± 2 | 24 | 30 |
| bazel | 114 | 146 | 118 ± 17 | 102 | 152 |
| tazel | 341 | 366 | 345 ± 13 | 336 | 381 |
| gradle | 791 | 869 | 804 ± 39 | 766 | 881 |

### Comment added to a common header

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| bazel | 10909 | 11465 | 10979 ± 272 | 10694 | 11513 |
| cargo | 11250 | 11285 | 11239 ± 49 | 11127 | 11288 |
| tazel | 11763 | 11876 | 11754 ± 94 | 11574 | 11896 |
| gradle | 13801 | 14105 | 13857 ± 165 | 13689 | 14163 |

### Macro changed in a common header

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 11089 | 11269 | 11119 ± 98 | 11001 | 11298 |
| bazel | 11129 | 11312 | 11154 ± 104 | 11014 | 11392 |
| tazel | 11901 | 12284 | 11962 ± 178 | 11756 | 12343 |
| gradle | 14121 | 14243 | 14097 ± 123 | 13896 | 14247 |

### No-op build, daemon cold

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 26 | 29 | 26 ± 2 | 24 | 31 |
| tazel | 349 | 361 | 350 ± 7 | 342 | 365 |
| bazel | 4023 | 4065 | 4016 ± 39 | 3959 | 4071 |
| gradle | 5465 | 5628 | 5478 ± 102 | 5355 | 5699 |

### Peak memory of a clean build, daemon cold

| Tool | Largest sum of the resident memory of all processes (MiB) | Peak of the cgroup, with page cache (MiB) |
| --- | ---: | ---: |
| raw | 326 | 220 |
| cargo | 548 | 266 |
| tazel | 677 | 404 |
| bazel | 1080 | 598 |
| gradle | 1122 | 801 |
