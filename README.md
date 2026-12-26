<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Canonique Benchmarks

How fast Canonique's projects are beside other tools that do the same work, how that changes from release to release, and
everything needed to measure it again.

| Project | Compared with | State |
| --- | --- | --- |
| [Tazel](https://github.com/Canonique/tazel) | Bazel, Gradle, Cargo | being moved here |
| [Catch3](https://github.com/Canonique/catch3) | GoogleTest, Catch2, Boost.Test | active |
| [fyamloxide](https://github.com/Canonique/fyamloxide) | saphyr, noyalib | planned |

## What Belongs Here

- Comparisons with other tools, on work a user would recognize.
- The history of a project's speed over its releases.
- The raw numbers of every published result, with the machine they come from.

Small benchmarks of a function, and checks that stop a pull request, stay in the repository of the project: they change
together with its code.

## Rules

1. **A result can be repeated.** It names the machine, the versions of all tools, the exact commands and the commit of
   this repository, and comes with its raw data.
2. **Results we lose are published too**, in the same table as those we win.
3. **Every tool gets a fair setup.** It runs as its own documentation recommends, with the same compiler, the same flags
   and the same number of parallel jobs. Caches that would turn a clean build into something else are off for all.
   Whoever knows a better setup for a tool is welcome to open a pull request.
4. **Only results of one run on one machine are compared.** GitHub's machines differ from each other and from day to day.
   They show which tool is faster and by about how much, not how many milliseconds it takes on yours.
5. **A published result is never changed.** A mistake is noted beside it, and a new result follows.

## Running Them

The benchmarks run with GitHub Actions, started by hand under **Actions**. The page of each project says how to run them
on a machine of your own.

## License

Code is under the [MIT License](LICENSES/MIT.txt); results and texts are under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See
[PATENTS.md](PATENTS.md) for the patent grant. The names of other tools belong to their owners, who have no part in this
repository.
