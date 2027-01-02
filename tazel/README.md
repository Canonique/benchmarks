<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Tazel Beside Bazel, Gradle and Cargo

What a user waits for when building the same C++ project with each tool.

## The Workload

`generate.cs` writes one project in the layout of each tool: static libraries of which each depends on the two before it,
and a program that uses the last. All tools compile the same sources with GCC, `-std=c++17 -O2`, and the same number of
jobs. On macOS and Windows they compile with Clang instead. Bazel takes it on Windows as `clang-cl` with `/std:c++17 /O2`.
Gradle is left out there, as it takes MSVC. Cargo builds the C++ with the `cc` crate from `build.rs`, the usual way for a Rust project that has some.

`raw` is no tool: a shell script that calls `g++`, `ar` and the linker, and nothing else. What a tool takes beyond it is
the tool's own time.

## The Scenarios

| Scenario | What changes before each run |
| --- | --- |
| Clean build, daemon cold | all outputs are gone, and the daemon or server is stopped |
| Clean build, daemon warm | all outputs are gone; the daemon has built the project before |
| No-op build | nothing |
| One source edited | a text that one function of the first library uses, so the archive and the program change too |
| Comment added to a common header | a comment in a header that every source includes |
| Macro changed in a common header | the value of a macro in that header |
| No-op build, daemon cold | the daemon or server is stopped |

Local and remote caches that would answer a clean build are off or emptied. Times go from the start of the command to its
end, measured with hyperfine. Memory is read from a scope of its own during a clean build, in two ways that must not be
compared with each other: the largest sum of the resident memory of all processes, sampled every 10 ms, and the peak of
the cgroup, which counts the page cache too. Memory is measured on Linux only.

## Results

Medians. Each table is one run on one machine; do not compare numbers of different tables.

### Tazel 0.8.4, 1,000 Sources ([2026-12-27](results/2026-12-27-tazel-0.8.4-medium/results.md))

| Scenario | Tazel | Bazel | Gradle | Cargo |
| --- | ---: | ---: | ---: | ---: |
| Clean build, daemon cold | **110.8 s** | 116.8 s | 138.5 s | 112.3 s |
| Clean build, daemon warm | **109.2 s** | 116.3 s | 131.9 s | 112.4 s |
| One source edited | **658 ms** | 782 ms | 2,441 ms | 3,230 ms |
| No-op build | **115 ms** | 166 ms | 1,229 ms | 127 ms |
| No-op build, daemon cold | 952 ms | 5,053 ms | 7,795 ms | **129 ms** |
| Comment added to a common header | 108.7 s | 110.2 s | 129.1 s | **108.7 s** |
| Macro changed in a common header | 109.5 s | 110.9 s | 131.5 s | **109.2 s** |

### Tazel 0.8.5, 100 Sources ([2026-12-27](results/2026-12-27-tazel-0.8.5-small/results.md))

| Scenario | Tazel | Bazel | Gradle | Cargo |
| --- | ---: | ---: | ---: | ---: |
| Clean build, daemon cold | **12.9 s** | 15.9 s | 19.5 s | 13.5 s |
| Clean build, daemon warm | **11.2 s** | 12.6 s | 14.4 s | 13.8 s |
| One source edited | **397 ms** | 498 ms | 1,295 ms | 1,449 ms |
| No-op build | **8 ms** | 110 ms | 754 ms | 21 ms |
| No-op build, daemon cold | 410 ms | 4,305 ms | 5,593 ms | **22 ms** |
| Comment added to a common header | **11.2 s** | 11.5 s | 14.0 s | 11.7 s |
| Macro changed in a common header | **11.4 s** | 11.8 s | 14.7 s | 11.5 s |

Cargo has no daemon, so its times with a cold and a warm one are the same work.

Earlier: [0.8.3, small](results/2026-12-26-tazel-0.8.3-small/results.md), [0.8.3, medium](results/2026-12-26-tazel-0.8.3-medium/results.md), [0.8.4, small](results/2026-12-27-tazel-0.8.4-small/results.md).

## What to Know About Each Tool

- **Tazel** up to 0.8.3 has a daemon that runs no commands yet
  ([tazel#220](https://github.com/Canonique/tazel/issues/220)), so its cold and warm times are the same thing measured twice.
- **Bazel** and **Gradle** do their work in a server or daemon, which stays after a build and keeps its memory.
- **Bazel's sandbox:** by default Bazel runs each action in a sandbox, which finds dependencies that nobody declared. No other
  tool here does that, so `bazel-local` is the same build with `--spawn_strategy=local`. Results before 2026-12-28 have
  only the default.
- **The linker** is not the same for all: Bazel takes LLD or gold by itself where it finds one. Tazel up to 0.8.5, Gradle and
  Cargo leave it to GCC, which takes GNU ld. Each result since 2026-12-28 names the linker of each program;
  the earlier ones do not record it. The input `lld` of the workflow installs LLD, which GitHub's machines may lack.
- **Cargo** has none. It also compiles the `cc` crate and every `build.rs` in a clean build, which the others have no
  counterpart for. The crate compiles in parallel (its feature `parallel`), but the build script of a library compiles all
  of its sources again when one of them changes.
- After a comment in a common header all tools compile everything again, unless they look at more than the bytes of a file.

## Running It

On GitHub: **Actions**, **Tazel**, **Run workflow**. On a machine of your own, with .NET 10, GCC, hyperfine 2, bazelisk, Gradle, Cargo and Tazel:

```sh
dotnet run tazel/generate.cs -- work/medium 50 20
dotnet run tazel/run.cs -- work/medium work/results --runs 10
```

`--quick true` leaves out everything that compiles the whole project, for looking at one change of Tazel. On GitHub, the version
may also be a full commit of Tazel. Neither kind of result is published here: a published one has every scenario and a
released version.

The usual sizes are small (10 libraries with 10 sources), medium (50 with 20) and large (200 with 25). Build nothing else
meanwhile.
