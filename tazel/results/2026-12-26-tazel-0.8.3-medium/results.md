<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Tazel 0.8.3 Beside Bazel, Gradle and Cargo, Medium Project

- **Run:** [51949220852](https://github.com/Canonique/benchmarks/actions/runs/51949220852), 2026-12-26
- **Commit of this repository:** `fa6ea07`
- **Commands:** `dotnet run tazel/generate.cs -- <project> 50 20`, `dotnet run tazel/run.cs -- <project> <results> --runs 3`

50 libraries with 20 sources each, GCC, `-std=c++17 -O2`, 4 jobs, 3 runs of each scenario.

Machine: AMD EPYC 7763 64-Core Processor, 4 logical processors, 15983 MiB, Ubuntu 26.04.1 LTS, Linux 7.0.0-1024-azure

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
| raw | 148328 | 148874 | 147991 ± 1150 | 146711 | 148935 |
| tazel | 153261 | 153481 | 152967 ± 732 | 152134 | 153505 |
| cargo | 159498 | 159507 | 159266 ± 410 | 158792 | 159508 |
| bazel | 165837 | 167107 | 166086 ± 1060 | 165172 | 167248 |
| gradle | 193341 | 194011 | 193347 ± 735 | 192615 | 194086 |

### One source edited

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| raw | 624 | 628 | 623 ± 5 | 617 | 628 |
| bazel | 968 | 1007 | 972 ± 37 | 937 | 1011 |
| tazel | 2049 | 2071 | 2053 ± 18 | 2037 | 2073 |
| gradle | 3116 | 3118 | 3083 ± 59 | 3015 | 3118 |
| cargo | 4114 | 4282 | 4125 ± 170 | 3961 | 4300 |

### Clean build, daemon warm

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 152554 | 155953 | 153779 ± 2211 | 152451 | 156331 |
| tazel | 155134 | 157154 | 155473 ± 1761 | 153906 | 157378 |
| bazel | 159850 | 162495 | 160507 ± 2035 | 158880 | 162789 |
| gradle | 183361 | 185265 | 183490 ± 1926 | 181632 | 185477 |

### No-op build

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 148 | 151 | 149 ± 2 | 148 | 151 |
| bazel | 211 | 266 | 224 ± 43 | 189 | 272 |
| tazel | 1329 | 1375 | 1343 ± 32 | 1321 | 1380 |
| gradle | 1664 | 1729 | 1669 ± 64 | 1607 | 1736 |

### Comment added to a common header

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 150735 | 154081 | 151441 ± 2728 | 149137 | 154453 |
| bazel | 154357 | 154374 | 154223 ± 248 | 153937 | 154376 |
| tazel | 154359 | 155166 | 153940 ± 1567 | 152206 | 155256 |
| gradle | 180432 | 183545 | 181313 ± 2269 | 179616 | 183891 |

### Macro changed in a common header

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 150556 | 151285 | 150612 ± 727 | 149914 | 151366 |
| bazel | 154307 | 154602 | 154357 ± 256 | 154131 | 154635 |
| tazel | 155601 | 156599 | 155540 ± 1201 | 154309 | 156709 |
| gradle | 181480 | 183006 | 181887 ± 1140 | 181007 | 183175 |

### No-op build, daemon cold

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 154 | 155 | 153 ± 2 | 151 | 155 |
| tazel | 1339 | 1375 | 1352 ± 24 | 1337 | 1379 |
| bazel | 6741 | 6823 | 6731 ± 106 | 6620 | 6832 |
| gradle | 10264 | 10667 | 10413 ± 258 | 10264 | 10712 |

### Peak memory of a clean build, daemon cold

| Tool | Largest sum of the resident memory of all processes (MiB) | Peak of the cgroup, with page cache (MiB) |
| --- | ---: | ---: |
| raw | 350 | 229 |
| cargo | 562 | 392 |
| tazel | 924 | 467 |
| bazel | 1088 | 654 |
| gradle | 1349 | 1256 |
