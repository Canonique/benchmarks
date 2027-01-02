// SPDX-FileCopyrightText: 2026 Progmasoft <support@progmasoft.com>
// SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co>
// SPDX-License-Identifier: MIT

// Runs the benchmarks on a workload made by generate.cs: for each tool the wall time of seven scenarios with hyperfine,
// from the start of the command to its end, and the memory of a clean build with the daemon cold. raw is the compiler,
// ar and the linker called by a shell script, the least any tool can take.
//
// Usage: dotnet run tazel/run.cs -- <workload directory> <results directory> [--runs <n>] [--jobs <n>] [--tools a,b] [--quick true]
// --quick leaves out what compiles the whole project: clean builds, changes of the common header, and memory.
// Needs hyperfine 2, perl, the compiler (GCC on Linux, Clang elsewhere) and each tool on PATH; TAZEL names the tazel to
// measure. Memory is measured on Linux alone and needs systemd's user manager (cgroup v2). On Windows the shell is the bash
// of Git, and a tazel that is a program in C there starts as it does for a user of cmd.exe.

using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

if (args.Length < 2)
{
    Console.Error.WriteLine("usage: dotnet run tazel/run.cs -- <workload directory> <results directory> [--runs <n>] [--jobs <n>] [--tools raw,tazel,bazel,bazel-local,gradle,cargo] [--quick true]");
    return 2;
}

var workload = Path.GetFullPath(args[0]);
var results = Path.GetFullPath(args[1]);
var runs = 10;
var quick = false;
var jobs = Environment.ProcessorCount;
string[] chosen = ["raw", "tazel", "bazel", "bazel-local", "gradle", "cargo"];
for (var i = 2; i + 1 < args.Length; i += 2)
{
    switch (args[i])
    {
        case "--runs":
            runs = int.Parse(args[i + 1], CultureInfo.InvariantCulture);
            break;
        case "--jobs":
            jobs = int.Parse(args[i + 1], CultureInfo.InvariantCulture);
            break;
        case "--quick":
            quick = bool.Parse(args[i + 1]);
            break;
        case "--tools":
            chosen = args[i + 1].Split(',');
            break;
        default:
            Console.Error.WriteLine($"unknown option {args[i]}");
            return 2;
    }
}

Directory.CreateDirectory(results);
var isLinux = OperatingSystem.IsLinux();
var cxx = isLinux ? "g++" : "clang++";
// The bash of Windows itself would be found first, and that is one of the Subsystem for Linux.
var bash = OperatingSystem.IsWindows() ? "C:/PROGRA~1/Git/usr/bin/bash.exe" : "bash";
// It would make a path out of //app:app otherwise.
Environment.SetEnvironmentVariable("MSYS_NO_PATHCONV", "1");
var tazel = Environment.GetEnvironmentVariable("TAZEL") is { Length: > 0 } path ? path : "tazel";
// Tazel keeps caches and its daemon below its home. One of the workload's own is emptied without touching the user's.
Environment.SetEnvironmentVariable("TAZEL_HOME", Path.Combine(workload, "tazel-home"));
Environment.SetEnvironmentVariable("TAZEL_DAEMON", "start");
Environment.SetEnvironmentVariable("JOBS", jobs.ToString(CultureInfo.InvariantCulture));
// The same compiler for all: Gradle takes GCC on Linux and Clang on macOS, Tazel's workload registers GCC and Tazel takes
// Clang by itself, Bazel and cc read CC and CXX.
Environment.SetEnvironmentVariable("CC", isLinux ? "gcc" : "clang");
Environment.SetEnvironmentVariable("CXX", cxx);
var libraries = Directory.GetDirectories(Path.Combine(workload, "tazel", "libs")).Length;
var files = Directory.GetFiles(Path.Combine(workload, "tazel", "libs", "lib0", "src")).Length;

// For each tool: how to build, how to make the next build a clean one, and how to stop its daemon or server.
var tools = new Dictionary<string, (string Build, string Clean, string Stop)>
{
    ["raw"] = ("sh all.sh", "rm -rf out", "true"),
    ["tazel"] = ($"{tazel} --color never build //app:app --mode release --jobs {jobs}",
        $"{tazel} clean --expunge && {tazel} trash empty", $"{tazel} dotnet daemon terminate"),
    ["bazel"] = ($"bazelisk build -c opt --jobs={jobs} //app", "bazelisk clean", "bazelisk shutdown"),
    // By default Bazel runs each action in a sandbox, which no other tool here does.
    ["bazel-local"] = ($"bazelisk build -c opt --jobs={jobs} --spawn_strategy=local //app", "bazelisk clean", "bazelisk shutdown"),
    ["gradle"] = ($"gradle --console=plain -q --max-workers={jobs} assembleRelease", "gradle --console=plain -q clean", "gradle --stop -q"),
    ["cargo"] = ($"cargo build --release -q -j {jobs}", "cargo clean -q", "true"),
};

const string Header = "common/include/common/config.hpp";
// Every edit differs from the last: Tazel and Bazel judge files by their content, not their time.
// perl does it the same way everywhere; date and sed -i differ between GNU and BSD.
const string Number = "$(perl -MTime::HiRes=time -e 'print int(time() * 1000) % 900000000 + 100000000')";
var newComment = $"echo \"// {Number}\" >> {Header}";
var newValue = $"perl -pi -e \"s/BENCH_VERSION .*/BENCH_VERSION {Number}/\" {Header}";
// A text the function uses, so that the object file changes and the archive and the program have to be made again.
string NewCode(string tool) => $"perl -pi -e 's/\"-0-0[^\"]*\"/\"-0-0-'{Number}'\"/' {(tool == "cargo" ? "crates" : "libs")}/lib0/src/f0.cpp";

// Where each tool leaves the program. LLD writes its name into it and gold a note of its own; GNU ld writes nothing.
var programs = new Dictionary<string, string>
{
    ["raw"] = "out", ["tazel"] = ".tazel/out", ["bazel"] = "\"$(readlink -f bazel-bin)/app\"",
    ["bazel-local"] = "\"$(readlink -f bazel-bin)/app\"", ["gradle"] = "app/build", ["cargo"] = "target/release",
};
string DirectoryOf(string tool) => Path.Combine(workload, tool == "bazel-local" ? "bazel" : tool);
string LinkerOf(string tool) => !isLinux ? "of the system" : Shell(DirectoryOf(tool), $"program=$(find {programs[tool]} -name app -type f -perm -u+x -size +8k | head -1); " +
    "if [ -z \"$program\" ]; then echo unknown; elif readelf -p .comment \"$program\" | grep -q LLD; then echo LLD; " +
    "elif readelf -SW \"$program\" | grep -q gold-version; then echo gold; else echo 'GNU ld'; fi").Trim();

var linkers = new List<string>();
var report = new List<Row>();
var memory = new List<Memory>();
foreach (var name in chosen)
{
    var (build, clean, stop) = tools[name];
    var directory = DirectoryOf(name);
    // Fetches what the build needs (rules_cc, the cc crate, Gradle's plugins) once, before anything is measured.
    Shell(directory, build);

    List<(string Scenario, string Command, string Prepare, int Warmup)> scenarios = name == "raw"
        ? [("clean build, daemon cold", build, clean, 1), ("one source edited", "sh one.sh", NewCode(name), 1)]
        :
        [
            // Cleaning starts Tazel's daemon, Bazel's server and Gradle's daemon, so they are stopped after it.
            ("clean build, daemon cold", build, $"{clean}; {stop}", 0),
            ("clean build, daemon warm", build, $"{clean}; {build}; {clean}", 0),
            ("no-op build", build, "true", 1),
            ("one source edited", build, NewCode(name), 1),
            ("comment added to a common header", build, newComment, 1),
            ("macro changed in a common header", build, newValue, 1),
            ("no-op build, daemon cold", build, stop, 0),
        ];
    if (quick)
    {
        scenarios.RemoveAll(entry => !entry.Scenario.StartsWith("no-op", StringComparison.Ordinal) && entry.Scenario != "one source edited");
    }

    foreach (var (scenario, command, prepare, warmup) in scenarios)
    {
        var json = Path.Combine(results, $"{name}-{Slug(scenario)}.json");
        Shell(directory, $"hyperfine --shell {bash} --style basic --runs {runs} --warmup {warmup} " +
            $"--prepare {Quote(prepare)} --export-json {Quote(json)} {Quote(command)}");
        using var document = JsonDocument.Parse(File.ReadAllText(json));
        var times = document.RootElement.GetProperty("results")[0].GetProperty("measurements").EnumerateArray()
            .Select(run => run.GetProperty("time_wall_clock").GetProperty("value").GetDouble() * 1000).Order().ToArray();
        var mean = times.Average();
        var row = new Row(name, scenario, times.Length, Percentile(times, 0.5), Percentile(times, 0.95), mean,
            Math.Sqrt(times.Sum(time => (time - mean) * (time - mean)) / Math.Max(1, times.Length - 1)), times[0], times[^1]);
        report.Add(row);
        Console.WriteLine($"{name}, {scenario}: {row.Median:F0} ms");
    }

    linkers.Add($"{name}: {LinkerOf(name)}");
    if (!quick && isLinux)
    {
        Shell(directory, $"{clean}; {stop}");
        memory.Add(MemoryOf(name, directory, build));
    }

    Shell(directory, stop);
}

var machine = OperatingSystem.IsMacOS()
    ? Shell(workload, "echo \"$(sysctl -n machdep.cpu.brand_string), $(sysctl -n hw.logicalcpu) logical processors, $(( $(sysctl -n hw.memsize) / 1048576 )) MiB, macOS $(sw_vers -productVersion)\"").Trim()
    : !isLinux ? $"{Environment.GetEnvironmentVariable("PROCESSOR_IDENTIFIER")}, {Environment.ProcessorCount} logical processors, {GC.GetGCMemoryInfo().TotalAvailableMemoryBytes >> 20} MiB, {System.Runtime.InteropServices.RuntimeInformation.OSDescription}"
    : Shell(workload, "export LC_ALL=C; echo \"$(lscpu | sed -n 's/^Model name: *//p' | head -1), $(nproc) logical processors, " +
    "$(free -m | awk '/^Mem:/ {print $2}') MiB, $(. /etc/os-release; echo $PRETTY_NAME), Linux $(uname -r)\"").Trim();
var versions = string.Join('\n', new[]
{
    $"{cxx} --version | head -1", "hyperfine --version",
    chosen.Contains("tazel") ? $"{tazel} version" : "", chosen.Any(name => name.StartsWith("bazel", StringComparison.Ordinal)) ? "cd ../bazel && bazelisk --version" : "",
    chosen.Contains("gradle") ? "gradle --version | grep '^Gradle'" : "", chosen.Contains("cargo") ? "cargo --version" : "",
}.Where(command => command.Length > 0).Select(command => Shell(Path.Combine(workload, "raw"), command).Trim()));

var text = new StringBuilder();
text.AppendLine(CultureInfo.InvariantCulture, $"{libraries} libraries with {files} sources each, {(isLinux ? "GCC" : "Clang")}, `-std=c++17 -O2`, {jobs} jobs, {runs} runs of each scenario.").AppendLine()
    .AppendLine($"Machine: {machine}").AppendLine()
    .AppendLine($"Linkers: {string.Join(", ", linkers)}").AppendLine().AppendLine("```text").AppendLine(versions).AppendLine("```").AppendLine();
foreach (var scenario in report.Select(row => row.Scenario).Distinct())
{
    text.AppendLine($"### {char.ToUpperInvariant(scenario[0])}{scenario[1..]}").AppendLine()
        .AppendLine("| Tool | Median (ms) | p95 | Mean ± σ | Min | Max |").AppendLine("| --- | ---: | ---: | ---: | ---: | ---: |");
    foreach (var row in report.Where(row => row.Scenario == scenario).OrderBy(row => row.Median))
    {
        text.AppendLine(CultureInfo.InvariantCulture, $"| {row.Tool} | {row.Median:F0} | {row.P95:F0} | {row.Mean:F0} ± {row.Deviation:F0} | {row.Min:F0} | {row.Max:F0} |");
    }

    text.AppendLine();
}

if (memory.Count > 0)
{
    text.AppendLine("### Peak memory of a clean build, daemon cold").AppendLine()
        .AppendLine("| Tool | Largest sum of the resident memory of all processes (MiB) | Peak of the cgroup, with page cache (MiB) |").AppendLine("| --- | ---: | ---: |");
}

foreach (var row in memory.OrderBy(row => row.AggregateRss))
{
    text.AppendLine(CultureInfo.InvariantCulture, $"| {row.Tool} | {row.AggregateRss >> 20} | {row.CgroupPeak >> 20} |");
}

File.WriteAllText(Path.Combine(results, "results.md"), text.ToString().ReplaceLineEndings("\n"));
Console.WriteLine(text);
return 0;

// A scope of its own holds every process the build starts, a daemon that detached too.
Memory MemoryOf(string tool, string directory, string build)
{
    var where = Path.GetTempFileName();
    var peak = Path.GetTempFileName();
    using var done = new CancellationTokenSource();
    var sampler = Task.Run(() =>
    {
        long largest = 0;
        while (!done.IsCancellationRequested)
        {
            if (File.ReadAllText(where).Trim() is { Length: > 0 } group)
            {
                largest = Math.Max(largest, ResidentBytes($"/sys/fs/cgroup{group}/cgroup.procs"));
            }

            Thread.Sleep(10);
        }

        return largest;
    });
    Shell(directory, $"systemd-run --user --scope --quiet --collect bash -c {Quote($"g=$(cut -d: -f3 /proc/self/cgroup); echo $g > {where}; {build} >/dev/null; s=$?; cat /sys/fs/cgroup$g/memory.peak > {peak}; exit $s")}");
    done.Cancel();
    var result = new Memory(tool, sampler.Result, long.Parse(File.ReadAllText(peak), CultureInfo.InvariantCulture));
    File.Delete(where);
    File.Delete(peak);
    return result;
}

static long ResidentBytes(string processes)
{
    try
    {
        return File.ReadLines(processes).ToList().Sum(process =>
        {
            try
            {
                return long.Parse(File.ReadAllText($"/proc/{process}/statm").Split(' ')[1], CultureInfo.InvariantCulture) * Environment.SystemPageSize;
            }
            catch (IOException)
            {
                return 0; // It ended meanwhile.
            }
        });
    }
    catch (IOException)
    {
        return 0;
    }
}

static double Percentile(double[] sorted, double share)
{
    var at = share * (sorted.Length - 1);
    var below = (int)at;
    return below + 1 < sorted.Length ? sorted[below] + ((at - below) * (sorted[below + 1] - sorted[below])) : sorted[below];
}

static string Slug(string text) => string.Concat(text.Replace(", ", "-", StringComparison.Ordinal).Select(c => char.IsAsciiLetterOrDigit(c) ? c : '-'));

static string Quote(string text) => "'" + text.Replace("'", "'\\''", StringComparison.Ordinal) + "'";

string Shell(string directory, string command)
{
    var start = new ProcessStartInfo(bash, ["-c", command]) { WorkingDirectory = directory, RedirectStandardOutput = true };
    using var process = Process.Start(start)!;
    var output = process.StandardOutput.ReadToEnd();
    process.WaitForExit();
    return process.ExitCode == 0 ? output : throw new InvalidOperationException($"'{command}' in {directory} exited with {process.ExitCode}:\n{output}");
}

internal sealed record Row(string Tool, string Scenario, int Runs, double Median, double P95, double Mean, double Deviation, double Min, double Max);

internal sealed record Memory(string Tool, long AggregateRss, long CgroupPeak);
