<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Tazel 0.8.5 Beside Bazel, Gradle and Cargo, Small Project

- **Run:** [52136716487](https://github.com/Canonique/benchmarks/actions/runs/52136716487), 2026-12-27
- **Commit of this repository:** `3375f55`
- **Commands:** `dotnet run tazel/generate.cs -- <project> 10 10`, `dotnet run tazel/run.cs -- <project> <results> --runs 10`

10 libraries with 10 sources each, GCC, `-std=c++17 -O2`, 4 jobs, 10 runs of each scenario.

Machine: INTEL(R) XEON(R) PLATINUM 8573C, 4 logical processors, 15982 MiB, Ubuntu 26.04.1 LTS, Linux 7.0.0-1024-azure

```text
g++ (Ubuntu 15.2.0-16ubuntu1) 15.2.0
hyperfine 2.0.0
tazel 0.8.5 (.NET 10.0.16, linux-amd64)
bazel 9.4.0
Gradle 9.9.4
cargo 1.100.1 (3acc79c0c 2026-11-05)
```

### Clean build, daemon cold

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| raw | 10855 | 10962 | 10860 ± 93 | 10711 | 10973 |
| tazel | 12875 | 13033 | 12895 ± 84 | 12811 | 13066 |
| cargo | 13462 | 13733 | 13467 ± 174 | 13200 | 13758 |
| bazel | 15937 | 16180 | 15930 ± 174 | 15701 | 16226 |
| gradle | 19465 | 19703 | 19423 ± 224 | 19127 | 19773 |

### One source edited

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| raw | 377 | 383 | 377 ± 5 | 368 | 386 |
| tazel | 397 | 413 | 400 ± 9 | 392 | 422 |
| bazel | 498 | 524 | 501 ± 15 | 482 | 532 |
| gradle | 1295 | 1391 | 1311 ± 48 | 1261 | 1420 |
| cargo | 1449 | 1490 | 1452 ± 23 | 1425 | 1502 |

### Clean build, daemon warm

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 11248 | 11426 | 11254 ± 109 | 11116 | 11458 |
| bazel | 12603 | 12701 | 12591 ± 101 | 12370 | 12704 |
| cargo | 13792 | 13912 | 13643 ± 271 | 13243 | 13926 |
| gradle | 14444 | 14687 | 14466 ± 161 | 14274 | 14723 |

### No-op build

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 8 | 9 | 8 ± 0 | 8 | 9 |
| cargo | 21 | 22 | 22 ± 1 | 20 | 22 |
| bazel | 110 | 134 | 113 ± 14 | 93 | 136 |
| gradle | 754 | 790 | 758 ± 20 | 734 | 807 |

### Comment added to a common header

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 11187 | 11482 | 11231 ± 175 | 10967 | 11528 |
| bazel | 11454 | 11769 | 11516 ± 163 | 11301 | 11783 |
| cargo | 11736 | 11909 | 11732 ± 135 | 11498 | 11955 |
| gradle | 14000 | 14191 | 14007 ± 121 | 13848 | 14287 |

### Macro changed in a common header

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 11383 | 11481 | 11350 ± 111 | 11139 | 11493 |
| cargo | 11519 | 11922 | 11580 ± 238 | 11351 | 11966 |
| bazel | 11847 | 11933 | 11771 ± 162 | 11496 | 11972 |
| gradle | 14661 | 14783 | 14624 ± 153 | 14276 | 14811 |

### No-op build, daemon cold

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 22 | 23 | 22 ± 1 | 21 | 23 |
| tazel | 410 | 456 | 415 ± 23 | 389 | 464 |
| bazel | 4305 | 4484 | 4338 ± 93 | 4234 | 4513 |
| gradle | 5593 | 5815 | 5613 ± 156 | 5347 | 5820 |

### Peak memory of a clean build, daemon cold

| Tool | Largest sum of the resident memory of all processes (MiB) | Peak of the cgroup, with page cache (MiB) |
| --- | ---: | ---: |
| raw | 340 | 226 |
| cargo | 550 | 265 |
| tazel | 879 | 456 |
| bazel | 1044 | 578 |
| gradle | 1115 | 810 |
