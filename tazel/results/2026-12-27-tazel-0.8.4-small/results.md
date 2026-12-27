<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Tazel 0.8.4 Beside Bazel, Gradle and Cargo, Small Project

- **Run:** [52112750245](https://github.com/Canonique/benchmarks/actions/runs/52112750245), 2026-12-27
- **Commit of this repository:** `97c94f1`
- **Commands:** `dotnet run tazel/generate.cs -- <project> 10 10`, `dotnet run tazel/run.cs -- <project> <results> --runs 10`

10 libraries with 10 sources each, GCC, `-std=c++17 -O2`, 4 jobs, 10 runs of each scenario.

Machine: Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz, 4 logical processors, 15982 MiB, Ubuntu 26.04.1 LTS, Linux 7.0.0-1024-azure

```text
g++ (Ubuntu 15.2.0-16ubuntu1) 15.2.0
hyperfine 2.0.0
tazel 0.8.4 (.NET 10.0.16, linux-amd64)
bazel 9.4.0
Gradle 9.9.4
cargo 1.100.1 (3acc79c0c 2026-11-05)
```

### Clean build, daemon cold

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| raw | 13911 | 14057 | 13910 ± 110 | 13737 | 14073 |
| tazel | 16021 | 16160 | 16021 ± 100 | 15892 | 16175 |
| cargo | 16854 | 16996 | 16808 ± 160 | 16582 | 17008 |
| bazel | 20064 | 20304 | 20025 ± 210 | 19691 | 20387 |
| gradle | 24408 | 24865 | 24495 ± 229 | 24274 | 24961 |

### One source edited

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| raw | 428 | 434 | 429 ± 3 | 424 | 436 |
| tazel | 465 | 474 | 466 ± 6 | 459 | 477 |
| bazel | 581 | 621 | 586 ± 22 | 569 | 643 |
| gradle | 1505 | 1544 | 1508 ± 25 | 1468 | 1559 |
| cargo | 1721 | 1736 | 1724 ± 10 | 1711 | 1736 |

### Clean build, daemon warm

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 13965 | 14218 | 13995 ± 153 | 13784 | 14236 |
| bazel | 15405 | 15787 | 15465 ± 183 | 15269 | 15855 |
| cargo | 16653 | 16891 | 16660 ± 157 | 16483 | 16939 |
| gradle | 17753 | 18112 | 17784 ± 196 | 17489 | 18158 |

### No-op build

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 17 | 21 | 17 ± 2 | 16 | 23 |
| cargo | 25 | 26 | 25 ± 0 | 24 | 26 |
| bazel | 124 | 156 | 128 ± 17 | 112 | 164 |
| gradle | 906 | 991 | 919 ± 41 | 871 | 1019 |

### Comment added to a common header

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 13785 | 13980 | 13783 ± 121 | 13640 | 14012 |
| bazel | 14162 | 14410 | 14163 ± 150 | 13968 | 14457 |
| cargo | 14205 | 14457 | 14221 ± 185 | 13937 | 14475 |
| gradle | 17367 | 17573 | 17359 ± 148 | 17089 | 17629 |

### Macro changed in a common header

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 14080 | 14304 | 14094 ± 136 | 13968 | 14434 |
| cargo | 14291 | 14438 | 14287 ± 112 | 14091 | 14454 |
| bazel | 14322 | 14481 | 14335 ± 103 | 14197 | 14497 |
| gradle | 17696 | 17857 | 17679 ± 124 | 17491 | 17907 |

### No-op build, daemon cold

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 25 | 27 | 25 ± 1 | 25 | 28 |
| tazel | 479 | 536 | 487 ± 27 | 464 | 548 |
| bazel | 5252 | 5327 | 5260 ± 54 | 5183 | 5333 |
| gradle | 6914 | 7075 | 6941 ± 93 | 6827 | 7081 |

### Peak memory of a clean build, daemon cold

| Tool | Largest sum of the resident memory of all processes (MiB) | Peak of the cgroup, with page cache (MiB) |
| --- | ---: | ---: |
| raw | 345 | 226 |
| cargo | 541 | 264 |
| tazel | 789 | 418 |
| bazel | 903 | 573 |
| gradle | 1121 | 789 |
