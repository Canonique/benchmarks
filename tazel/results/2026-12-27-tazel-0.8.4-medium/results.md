<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Tazel 0.8.4 Beside Bazel, Gradle and Cargo, Medium Project

- **Run:** [52112769195](https://github.com/Canonique/benchmarks/actions/runs/52112769195), 2026-12-27
- **Commit of this repository:** `97c94f1`
- **Commands:** `dotnet run tazel/generate.cs -- <project> 50 20`, `dotnet run tazel/run.cs -- <project> <results> --runs 3`

50 libraries with 20 sources each, GCC, `-std=c++17 -O2`, 4 jobs, 3 runs of each scenario.

Machine: AMD EPYC 9V74 80-Core Processor, 4 logical processors, 15983 MiB, Ubuntu 26.04.1 LTS, Linux 7.0.0-1024-azure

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
| raw | 106879 | 106968 | 106816 ± 201 | 106591 | 106978 |
| tazel | 110792 | 111537 | 110991 ± 557 | 110561 | 111620 |
| cargo | 112306 | 112369 | 112292 ± 92 | 112194 | 112376 |
| bazel | 116829 | 117046 | 116905 ± 143 | 116817 | 117070 |
| gradle | 138529 | 138795 | 138485 ± 364 | 138100 | 138825 |

### One source edited

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| raw | 520 | 522 | 520 ± 2 | 518 | 522 |
| tazel | 658 | 662 | 659 ± 4 | 656 | 663 |
| bazel | 782 | 877 | 795 ± 86 | 717 | 887 |
| gradle | 2441 | 2503 | 2448 ± 58 | 2394 | 2510 |
| cargo | 3230 | 3232 | 3202 ± 50 | 3145 | 3232 |

### Clean build, daemon warm

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 109211 | 109851 | 109394 ± 464 | 109049 | 109922 |
| cargo | 112383 | 113380 | 112737 ± 653 | 112337 | 113491 |
| bazel | 116261 | 116732 | 115369 ± 2015 | 113062 | 116785 |
| gradle | 131908 | 132259 | 131950 ± 329 | 131644 | 132298 |

### No-op build

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| tazel | 115 | 117 | 116 ± 1 | 115 | 117 |
| cargo | 127 | 132 | 129 ± 3 | 126 | 132 |
| bazel | 166 | 233 | 180 ± 54 | 135 | 240 |
| gradle | 1229 | 1250 | 1233 ± 18 | 1218 | 1253 |

### Comment added to a common header

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 108675 | 109401 | 108896 ± 512 | 108530 | 109481 |
| tazel | 108747 | 108988 | 108596 ± 511 | 108026 | 109015 |
| bazel | 110220 | 110231 | 110075 ± 262 | 109773 | 110232 |
| gradle | 129138 | 129537 | 129243 ± 300 | 129010 | 129581 |

### Macro changed in a common header

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 109250 | 109648 | 109382 ± 270 | 109204 | 109693 |
| tazel | 109471 | 110063 | 109674 ± 395 | 109421 | 110129 |
| bazel | 110934 | 111296 | 111022 ± 281 | 110797 | 111337 |
| gradle | 131520 | 132529 | 131875 ± 664 | 131465 | 132641 |

### No-op build, daemon cold

| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| cargo | 129 | 131 | 130 ± 1 | 129 | 131 |
| tazel | 952 | 1010 | 967 ± 43 | 933 | 1016 |
| bazel | 5053 | 5058 | 5026 ± 50 | 4969 | 5058 |
| gradle | 7795 | 7865 | 7806 ± 62 | 7751 | 7873 |

### Peak memory of a clean build, daemon cold

| Tool | Largest sum of the resident memory of all processes (MiB) | Peak of the cgroup, with page cache (MiB) |
| --- | ---: | ---: |
| raw | 335 | 231 |
| cargo | 546 | 406 |
| tazel | 940 | 481 |
| bazel | 1089 | 648 |
| gradle | 1335 | 1280 |
