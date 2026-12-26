#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co>
# SPDX-License-Identifier: MIT
"""Build frameworks fairly and run interleaved benchmarks comparing Catch3, Catch2, GoogleTest, and Boost.Test."""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

FRAMEWORKS_ALL = ("catch3", "catch2", "gtest", "boost")
FW_LABELS = {
    "catch3": "Catch3",
    "catch2": "Catch2",
    "gtest": "GoogleTest",
    "boost": "Boost.Test",
}


def run_cmd(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None, capture: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        check=True,
        text=True,
        stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
        stderr=subprocess.PIPE if capture else subprocess.STDOUT,
    )


def proc_tree_rss_kb(root_pid: int) -> int:
    """Sum VmRSS (KiB) of root_pid and all its descendants from /proc."""
    children: dict[int, list[int]] = {}
    rss_by_pid: dict[int, int] = {}
    try:
        entries = os.listdir("/proc")
    except OSError:
        return 0
    for name in entries:
        if not name.isdigit():
            continue
        pid = int(name)
        try:
            status = Path(f"/proc/{pid}/status").read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        ppid = -1
        rss = 0
        for line in status.splitlines():
            if line.startswith("PPid:"):
                ppid = int(line.split()[1])
            elif line.startswith("VmRSS:"):
                rss = int(line.split()[1])
        children.setdefault(ppid, []).append(pid)
        rss_by_pid[pid] = rss

    total = 0
    stack = [root_pid]
    seen: set[int] = set()
    while stack:
        p = stack.pop()
        if p in seen:
            continue
        seen.add(p)
        total += rss_by_pid.get(p, 0)
        stack.extend(children.get(p, []))
    return total


def measure_command(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None, sample_rss: bool = False) -> tuple[float, int]:
    """Run cmd, returning (wall_seconds, peak_rss_kib)."""
    peak_rss = 0
    stop_evt = threading.Event()
    t0 = time.perf_counter()
    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )

    def sampler() -> None:
        nonlocal peak_rss
        while not stop_evt.is_set():
            rss = proc_tree_rss_kb(proc.pid)
            if rss > peak_rss:
                peak_rss = rss
            stop_evt.wait(0.01)

    thread: threading.Thread | None = None
    if sample_rss:
        thread = threading.Thread(target=sampler, daemon=True)
        thread.start()

    _, stderr_bytes = proc.communicate()
    elapsed = time.perf_counter() - t0
    if thread is not None:
        stop_evt.set()
        thread.join(timeout=1.0)
    if proc.returncode != 0:
        err_txt = stderr_bytes.decode("utf-8", errors="replace")
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{err_txt}")
    return elapsed, peak_rss


def measure_parallel_commands(cmds: list[tuple[list[str], dict[str, str] | None]], cwd: Path | None = None) -> float:
    """Spawn all shard commands concurrently and return wall time until all finish."""
    t0 = time.perf_counter()
    procs = [
        subprocess.Popen(
            cmd,
            cwd=str(cwd) if cwd else None,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        for cmd, env in cmds
    ]
    errors: list[str] = []
    for p, (cmd, _) in zip(procs, cmds):
        _, err = p.communicate()
        if p.returncode != 0:
            errors.append(f"rc={p.returncode} {' '.join(cmd)}: {err.decode('utf-8', errors='replace')}")
    elapsed = time.perf_counter() - t0
    if errors:
        raise RuntimeError("\n".join(errors))
    return elapsed


def probe_machine(compiler: str) -> dict[str, object]:
    cpu_model = "unknown"
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("model name"):
                cpu_model = line.split(":", 1)[1].strip()
                break
    except OSError:
        pass

    mem_gib = 0.0
    try:
        for line in Path("/proc/meminfo").read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("MemTotal:"):
                mem_gib = round(int(line.split()[1]) / (1024 * 1024), 2)
                break
    except OSError:
        pass

    comp_ver = subprocess.run([compiler, "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0]
    cmake_ver = subprocess.run(["cmake", "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0]
    ninja_ver = subprocess.run(["ninja", "--version"], capture_output=True, text=True, check=True).stdout.strip()

    perf_ok = False
    perf_note = "perf not installed"
    if shutil.which("perf"):
        probe = subprocess.run(["perf", "stat", "-e", "instructions", "--", "true"], capture_output=True, text=True)
        if probe.returncode == 0 and "<not supported>" not in probe.stderr and "<not counted>" not in probe.stderr:
            perf_ok = True
            perf_note = "hardware instructions counter available"
        else:
            perf_note = "perf present but hardware counters unavailable/restricted"

    boost_ver = "unknown"
    v_hpp = Path("/usr/include/boost/version.hpp")
    if v_hpp.exists():
        m = re.search(r'#define\s+BOOST_LIB_VERSION\s+"([^"]+)"', v_hpp.read_text(encoding="utf-8", errors="ignore"))
        if m:
            boost_ver = m.group(1).replace("_", ".")

    os_pretty = platform.platform()
    if Path("/etc/os-release").exists():
        for ln in Path("/etc/os-release").read_text(encoding="utf-8", errors="ignore").splitlines():
            if ln.startswith("PRETTY_NAME="):
                os_pretty = ln.split("=", 1)[1].strip().strip('"')
                break

    return {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "os": os_pretty,
        "kernel": platform.release(),
        "arch": platform.machine(),
        "cpu_model": cpu_model,
        "cpu_logical": os.cpu_count() or 1,
        "ram_gib": mem_gib,
        "compiler": comp_ver,
        "cmake": cmake_ver,
        "ninja": ninja_ver,
        "boost_version": boost_ver,
        "perf_available": perf_ok,
        "perf_note": perf_note,
    }


def git_rev(repo: Path) -> str:
    if (repo / ".git").exists():
        res = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True)
        if res.returncode == 0:
            return res.stdout.strip()
    return "unknown"


def build_framework_install(fw: str, src_dir: Path, install_prefix: Path, build_root: Path, compiler: str, jobs: int) -> float:
    bdir = build_root / f"fw_{fw}"
    if bdir.exists():
        shutil.rmtree(bdir)
    if install_prefix.exists():
        shutil.rmtree(install_prefix)

    cmake_args = [
        "cmake",
        "-G",
        "Ninja",
        "-S",
        str(src_dir),
        "-B",
        str(bdir),
        f"-DCMAKE_CXX_COMPILER={compiler}",
        "-DCMAKE_BUILD_TYPE=Release",
        "-DCMAKE_CXX_STANDARD=17",
        "-DCMAKE_CXX_FLAGS_RELEASE=-O2 -DNDEBUG",
        f"-DCMAKE_INSTALL_PREFIX={install_prefix}",
    ]
    if fw == "catch3":
        cmake_args.extend(["-DCATCH_BUILD_TESTING=OFF", "-DCATCH_INSTALL_DOCS=OFF", "-DCATCH_INSTALL_EXTRAS=OFF"])
    elif fw == "catch2":
        cmake_args.extend(["-DBUILD_TESTING=OFF", "-DCATCH_INSTALL_DOCS=OFF", "-DCATCH_INSTALL_EXTRAS=OFF"])
    elif fw == "gtest":
        cmake_args.extend(["-DBUILD_GMOCK=ON", "-DINSTALL_GTEST=ON"])

    t0 = time.perf_counter()
    run_cmd(cmake_args)
    run_cmd(["cmake", "--build", str(bdir), "--parallel", str(jobs)])
    run_cmd(["cmake", "--install", str(bdir)])
    return time.perf_counter() - t0


def configure_workload(fw: str, work_dir: Path, prefix: Path | None, bdir: Path, compiler: str) -> None:
    if bdir.exists():
        shutil.rmtree(bdir)
    cmd = [
        "cmake",
        "-G",
        "Ninja",
        "-S",
        str(work_dir / fw),
        "-B",
        str(bdir),
        f"-DCMAKE_CXX_COMPILER={compiler}",
        "-DCMAKE_BUILD_TYPE=Release",
        "-DCMAKE_CXX_STANDARD=17",
        "-DCMAKE_CXX_FLAGS_RELEASE=-O2 -DNDEBUG",
    ]
    if prefix is not None:
        cmd.append(f"-DCMAKE_PREFIX_PATH={prefix}")
    run_cmd(cmd)


def stripped_size(binary: Path) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / binary.name
        shutil.copy2(binary, copy)
        if shutil.which("strip"):
            subprocess.run(["strip", str(copy)], check=True)
        return copy.stat().st_size


def summarize(samples: list[float]) -> dict[str, object]:
    med = statistics.median(samples)
    mean = statistics.mean(samples)
    stdev = statistics.stdev(samples) if len(samples) > 1 else 0.0
    return {
        "median": round(med, 6),
        "mean": round(mean, 6),
        "min": round(min(samples), 6),
        "max": round(max(samples), 6),
        "stdev": round(stdev, 6),
        "samples": [round(x, 6) for x in samples],
    }


def fmt_time(sec: float) -> str:
    if sec < 1.0:
        return f"{sec * 1000.0:.2f} ms"
    return f"{sec:.3f} s"


def fmt_ratio(val: float, base: float) -> str:
    if base <= 0:
        return "-"
    return f"{val / base:.2f}×"


def render_markdown(data: dict[str, object]) -> str:
    machine: dict[str, object] = data["machine"]  # type: ignore[assignment]
    versions: dict[str, str] = data["versions"]  # type: ignore[assignment]
    tools: list[str] = data["tools"]  # type: ignore[assignment]
    metrics: dict[str, dict[str, dict[str, object]]] = data["metrics"]  # type: ignore[assignment]
    config: dict[str, object] = data["config"]  # type: ignore[assignment]

    lines = [
        "<!-- SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co> -->",
        "<!-- SPDX-License-Identifier: CC-BY-4.0 -->",
        "",
        "# Catch3 Benchmark Results",
        "",
        f"- **Date (UTC):** {machine['timestamp_utc']}",
        f"- **OS / Kernel:** {machine['os']} (`{machine['kernel']}`, `{machine['arch']}`)",
        f"- **CPU / RAM:** {machine['cpu_model']} ({machine['cpu_logical']} logical cores), {machine['ram_gib']} GiB RAM",
        f"- **Compiler / Tools:** `{machine['compiler']}`, `{machine['cmake']}`, Ninja `{machine['ninja']}`",
        f"- **Hardware counters:** {machine['perf_note']}",
        f"- **Workload:** `tus={config['tus']}`, `tests_per_tu={config['tests_per_tu']}`, `runs={config['runs']}`, `jobs={config['jobs']}`",
        "",
        "## Versions",
        "",
        "| Framework | Version / Ref |",
        "| --- | --- |",
    ]
    for fw in tools:
        lines.append(f"| {FW_LABELS[fw]} | `{versions.get(fw, 'unknown')}` |")

    lines.extend([
        "",
        "## Summary (Median, lower is better)",
        "",
        "Relative ratio in parentheses compares each framework against **Catch3** (`> 1.00×` means Catch3 is faster/smaller; `< 1.00×` means the other framework is faster/smaller).",
        "",
    ])
    header = "| Scenario | " + " | ".join(FW_LABELS[fw] for fw in tools) + " |"
    sep = "| --- | " + " | ".join("---" for _ in tools) + " |"
    lines.extend([header, sep])

    time_scenarios = [
        ("compile_small", "Compile small (1 TU, 50 tests)"),
        ("compile_medium", f"Compile medium ({config['tus']} TUs, {int(config['tus']) * int(config['tests_per_tu'])} tests)"),
        ("list_tests", "List all tests (medium)"),
        ("filter_single", "Filter & run 1 test (medium)"),
        ("assert_scalar", f"Scalar assertions ({config['scalar_assertions']:,})"),
        ("assert_matchers", f"Matcher assertions ({config['matcher_assertions']:,})"),
        ("run_suite_1t", "Run medium suite (single-process)"),
        ("run_suite_mt", f"Run medium suite (parallel, {config['jobs']} workers)"),
        ("junit_xml", "Run medium suite + JUnit XML"),
    ]
    for key, label in time_scenarios:
        if key not in metrics:
            continue
        base_med = float(metrics[key]["catch3"]["median"]) if "catch3" in metrics[key] else 0.0
        cells = []
        for fw in tools:
            if fw not in metrics[key]:
                cells.append("-")
                continue
            med = float(metrics[key][fw]["median"])
            if fw == "catch3" or base_med <= 0:
                cells.append(fmt_time(med))
            else:
                cells.append(f"{fmt_time(med)} ({fmt_ratio(med, base_med)})")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")

    # Peak RSS & binary size table
    lines.extend([
        "",
        "## Memory & Binary Size (lower is better)",
        "",
        header,
        sep,
    ])
    if "compile_medium_rss_mib" in metrics:
        base_rss = float(metrics["compile_medium_rss_mib"]["catch3"]["median"]) if "catch3" in metrics["compile_medium_rss_mib"] else 0.0
        cells = []
        for fw in tools:
            val = float(metrics["compile_medium_rss_mib"][fw]["median"])
            cells.append(f"{val:.1f} MiB" if fw == "catch3" or base_rss <= 0 else f"{val:.1f} MiB ({fmt_ratio(val, base_rss)})")
        lines.append("| Compile medium Peak RSS | " + " | ".join(cells) + " |")

    for key, label in [("binary_size_small", "Stripped binary size (small)"), ("binary_size_medium", "Stripped binary size (medium)")]:
        if key not in metrics:
            continue
        base_b = float(metrics[key]["catch3"]["bytes"]) if "catch3" in metrics[key] else 0.0
        cells = []
        for fw in tools:
            b = float(metrics[key][fw]["bytes"])
            kib = b / 1024.0
            cells.append(f"{kib:.1f} KiB" if fw == "catch3" or base_b <= 0 else f"{kib:.1f} KiB ({fmt_ratio(b, base_b)})")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")

    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Catch3 comparative benchmarks.")
    parser.add_argument("work_dir", type=Path, help="Generated workload directory from generate.py")
    parser.add_argument("out_dir", type=Path, help="Directory where results.json and results.md are written")
    parser.add_argument("--catch3-src", type=Path, required=True, help="Path to Catch3 checkout")
    parser.add_argument("--catch2-src", type=Path, required=True, help="Path to Catch2 checkout")
    parser.add_argument("--gtest-src", type=Path, required=True, help="Path to GoogleTest checkout")
    parser.add_argument("--catch3-label", default="0.8.0", help="Display version/ref for Catch3")
    parser.add_argument("--catch2-label", default="v3.16.1", help="Display version for Catch2")
    parser.add_argument("--gtest-label", default="v1.18.0", help="Display version for GoogleTest")
    parser.add_argument("--tools", default="catch3,catch2,gtest,boost", help="Comma-separated frameworks")
    parser.add_argument("--runs", type=int, default=7, help="Measured rounds per scenario (default: 7)")
    parser.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 2), help="Parallel build/test workers")
    parser.add_argument("--compiler", default="g++", help="C++ compiler (default: g++)")
    parser.add_argument("--tus", type=int, default=20)
    parser.add_argument("--tests-per-tu", type=int, default=50)
    parser.add_argument("--scalar-assertions", type=int, default=100000)
    parser.add_argument("--matcher-assertions", type=int, default=10000)
    args = parser.parse_args()

    tools = [t.strip() for t in args.tools.split(",") if t.strip()]
    for t in tools:
        if t not in FRAMEWORKS_ALL:
            sys.exit(f"Unknown tool: {t}")

    machine = probe_machine(args.compiler)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    build_root = args.work_dir / "_build"
    install_root = args.work_dir / "_install"
    build_root.mkdir(parents=True, exist_ok=True)
    install_root.mkdir(parents=True, exist_ok=True)

    versions = {
        "catch3": f"{args.catch3_label} ({git_rev(args.catch3_src)[:10]})",
        "catch2": f"{args.catch2_label} ({git_rev(args.catch2_src)[:10]})",
        "gtest": f"{args.gtest_label} ({git_rev(args.gtest_src)[:10]})",
        "boost": str(machine["boost_version"]),
    }

    prefixes: dict[str, Path | None] = {"boost": None}
    fw_build_times: dict[str, float] = {}
    src_map = {"catch3": args.catch3_src, "catch2": args.catch2_src, "gtest": args.gtest_src}
    for fw in tools:
        if fw in src_map:
            print(f"[setup] Building & installing {FW_LABELS[fw]}...", flush=True)
            prefix = install_root / fw
            fw_build_times[fw] = round(build_framework_install(fw, src_map[fw], prefix, build_root, args.compiler, args.jobs), 3)
            prefixes[fw] = prefix

    # Configure each workload once, then run interleaved clean builds for small & medium
    work_bdirs: dict[str, Path] = {}
    for fw in tools:
        bdir = build_root / f"work_{fw}"
        configure_workload(fw, args.work_dir, prefixes[fw], bdir, args.compiler)
        work_bdirs[fw] = bdir

    metrics: dict[str, dict[str, dict[str, object]]] = {}

    def record_time_samples(scenario: str, per_fw: dict[str, list[float]]) -> None:
        metrics[scenario] = {fw: summarize(vals) for fw, vals in per_fw.items()}

    # 1. Interleaved compile_small & compile_medium (clean build each round)
    compile_runs = max(3, min(args.runs, 5))
    small_times: dict[str, list[float]] = {fw: [] for fw in tools}
    med_times: dict[str, list[float]] = {fw: [] for fw in tools}
    med_rss_mib: dict[str, list[float]] = {fw: [] for fw in tools}

    for r in range(compile_runs):
        order = tools[r % len(tools) :] + tools[: r % len(tools)]
        for fw in order:
            bdir = work_bdirs[fw]
            run_cmd(["cmake", "--build", str(bdir), "--target", "clean"])
            dt_s, _ = measure_command(["cmake", "--build", str(bdir), "--target", "suite_small", "--parallel", str(args.jobs)])
            small_times[fw].append(dt_s)

            run_cmd(["cmake", "--build", str(bdir), "--target", "clean"])
            dt_m, peak_kb = measure_command(
                ["cmake", "--build", str(bdir), "--target", "suite_medium", "--parallel", str(args.jobs)],
                sample_rss=True,
            )
            med_times[fw].append(dt_m)
            med_rss_mib[fw].append(peak_kb / 1024.0)
        print(f"[compile] Round {r + 1}/{compile_runs} complete", flush=True)

    record_time_samples("compile_small", small_times)
    record_time_samples("compile_medium", med_times)
    record_time_samples("compile_medium_rss_mib", med_rss_mib)

    # Ensure all three binaries are built cleanly for runtime & binary-size benchmarks
    for fw in tools:
        run_cmd(["cmake", "--build", str(work_bdirs[fw]), "--parallel", str(args.jobs)])

    # 2. Stripped binary sizes
    metrics["binary_size_small"] = {fw: {"bytes": stripped_size(work_bdirs[fw] / "suite_small")} for fw in tools}
    metrics["binary_size_medium"] = {fw: {"bytes": stripped_size(work_bdirs[fw] / "suite_medium")} for fw in tools}

    # Build commands per runtime scenario
    def list_cmd(fw: str) -> list[str]:
        exe = str(work_bdirs[fw] / "suite_medium")
        if fw == "catch3":
            return [exe, "--no-history", "--no-config", "--list=names"]
        if fw == "catch2":
            return [exe, "--list-tests"]
        if fw == "gtest":
            return [exe, "--gtest_list_tests"]
        return [exe, "--list_content"]

    def filter_cmd(fw: str) -> list[str]:
        exe = str(work_bdirs[fw] / "suite_medium")
        if fw == "catch3":
            return [exe, "--in-process", "--no-history", "--no-config", "suite_000/test_000_000"]
        if fw == "catch2":
            return [exe, "suite_000/test_000_000"]
        if fw == "gtest":
            return [exe, "--gtest_filter=suite_000.test_000_000"]
        return [exe, "--run_test=suite_000/test_000_000"]

    def assert_cmd(fw: str, which: str) -> list[str]:
        exe = str(work_bdirs[fw] / "bench_assertions")
        if fw == "catch3":
            return [exe, "--in-process", "--no-history", "--no-config", f"assertions/{which}"]
        if fw == "catch2":
            return [exe, f"assertions/{which}"]
        if fw == "gtest":
            return [exe, f"--gtest_filter=assertions.{which}"]
        return [exe, f"--run_test=assertions/{which}"]

    def suite_1t_cmd(fw: str) -> list[str]:
        exe = str(work_bdirs[fw] / "suite_medium")
        if fw == "catch3":
            return [exe, "--in-process", "--no-history", "--no-config"]
        return [exe]

    def junit_cmd(fw: str, xml_path: Path) -> list[str]:
        exe = str(work_bdirs[fw] / "suite_medium")
        if fw == "catch3":
            return [exe, "--in-process", "--no-history", "--no-config", f"--junit={xml_path}"]
        if fw == "catch2":
            return [exe, "-r", "junit", "-o", str(xml_path)]
        if fw == "gtest":
            return [exe, f"--gtest_output=xml:{xml_path}"]
        return [exe, f"--logger=JUNIT,all,{xml_path}"]

    def suite_mt_runner(fw: str) -> float:
        exe = str(work_bdirs[fw] / "suite_medium")
        jobs = args.jobs
        if fw == "catch3":
            dt, _ = measure_command([exe, f"--jobs={jobs}", "--no-history", "--no-config"])
            return dt
        if fw == "catch2":
            cmds = [([exe, "--shard-count", str(jobs), "--shard-index", str(i)], None) for i in range(jobs)]
            return measure_parallel_commands(cmds)
        if fw == "gtest":
            cmds = []
            for i in range(jobs):
                env = os.environ.copy()
                env["GTEST_TOTAL_SHARDS"] = str(jobs)
                env["GTEST_SHARD_INDEX"] = str(i)
                cmds.append(([exe], env))
            return measure_parallel_commands(cmds)
        # Boost.Test: partition suites across J workers via --run_test=s0:s1:...
        buckets: list[list[str]] = [[] for _ in range(jobs)]
        for idx in range(args.tus):
            buckets[idx % jobs].append(f"suite_{idx:03d}")
        cmds = [([exe, f"--run_test={':'.join(b)}"], None) for b in buckets if b]
        return measure_parallel_commands(cmds)

    # Warm-up (1 unmeasured round across all runtime scenarios & tools)
    with tempfile.TemporaryDirectory() as tmp_xml_str:
        tmp_xml = Path(tmp_xml_str)
        for fw in tools:
            measure_command(list_cmd(fw))
            measure_command(filter_cmd(fw))
            measure_command(assert_cmd(fw, "scalar"))
            measure_command(assert_cmd(fw, "matchers"))
            measure_command(suite_1t_cmd(fw))
            suite_mt_runner(fw)
            xml_p = tmp_xml / f"{fw}.xml"
            measure_command(junit_cmd(fw, xml_p))
            if not xml_p.exists() or xml_p.stat().st_size == 0:
                raise RuntimeError(f"JUnit XML missing or empty for {fw}: {xml_p}")
    print("[warmup] All runtime scenarios verified for all frameworks.", flush=True)

    # Measured interleaved runtime rounds
    rt_scenarios = ["list_tests", "filter_single", "assert_scalar", "assert_matchers", "run_suite_1t", "run_suite_mt", "junit_xml"]
    rt_samples: dict[str, dict[str, list[float]]] = {sc: {fw: [] for fw in tools} for sc in rt_scenarios}

    with tempfile.TemporaryDirectory() as tmp_xml_str:
        tmp_xml = Path(tmp_xml_str)
        for r in range(args.runs):
            order = tools[r % len(tools) :] + tools[: r % len(tools)]
            for fw in order:
                rt_samples["list_tests"][fw].append(measure_command(list_cmd(fw))[0])
                rt_samples["filter_single"][fw].append(measure_command(filter_cmd(fw))[0])
                rt_samples["assert_scalar"][fw].append(measure_command(assert_cmd(fw, "scalar"))[0])
                rt_samples["assert_matchers"][fw].append(measure_command(assert_cmd(fw, "matchers"))[0])
                rt_samples["run_suite_1t"][fw].append(measure_command(suite_1t_cmd(fw))[0])
                rt_samples["run_suite_mt"][fw].append(suite_mt_runner(fw))
                xml_p = tmp_xml / f"{fw}_{r}.xml"
                rt_samples["junit_xml"][fw].append(measure_command(junit_cmd(fw, xml_p))[0])
            print(f"[runtime] Round {r + 1}/{args.runs} complete", flush=True)

    for sc in rt_scenarios:
        record_time_samples(sc, rt_samples[sc])

    payload = {
        "schema_version": 1,
        "machine": machine,
        "versions": versions,
        "tools": tools,
        "config": {
            "tus": args.tus,
            "tests_per_tu": args.tests_per_tu,
            "runs": args.runs,
            "compile_runs": compile_runs,
            "jobs": args.jobs,
            "compiler": args.compiler,
            "scalar_assertions": args.scalar_assertions,
            "matcher_assertions": args.matcher_assertions,
        },
        "framework_build_seconds": fw_build_times,
        "metrics": metrics,
    }

    (args.out_dir / "results.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (args.out_dir / "results.md").write_text(render_markdown(payload) + "\n", encoding="utf-8")
    print(f"Wrote {args.out_dir / 'results.json'} and {args.out_dir / 'results.md'}")


if __name__ == "__main__":
    main()
