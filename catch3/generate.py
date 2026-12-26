#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co>
# SPDX-License-Identifier: MIT
"""Generate identical C++17 benchmark workloads for Catch3, Catch2, GoogleTest, and Boost.Test."""
from __future__ import annotations

import argparse
from pathlib import Path

COMMON_WORK_HPP = """// SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co>
// SPDX-License-Identifier: MIT
#pragma once

#include <cstdint>
#include <string>
#include <vector>

namespace bench_work {

#if defined(__GNUC__) || defined(__clang__)
#define BENCH_NOINLINE __attribute__((noinline))
#else
#define BENCH_NOINLINE
#endif

BENCH_NOINLINE inline std::uint64_t mix(std::uint64_t x) noexcept {
    x ^= x >> 33;
    x *= 0xff51afd7ed558ccdULL;
    x ^= x >> 33;
    x *= 0xc4ceb9fe1a85ec53ULL;
    x ^= x >> 33;
    return x;
}

BENCH_NOINLINE inline std::uint64_t compute(std::uint64_t seed, int rounds) noexcept {
    std::uint64_t acc = seed ^ 0x9e3779b97f4a7c15ULL;
    for (int i = 0; i < rounds; ++i) {
        acc = mix(acc + static_cast<std::uint64_t>(i));
    }
    return acc;
}

BENCH_NOINLINE inline std::string make_token(std::uint64_t idx) {
    return "canonique-item-" + std::to_string(idx) + "-verified";
}

BENCH_NOINLINE inline std::vector<int> make_seq(int base) {
    return {base, base + 1, base + 2, base + 3, base + 4, base + 5};
}

} // namespace bench_work
"""


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def gen_suite_tu(framework: str, tu_idx: int, tests_per_tu: int, work_rounds: int) -> str:
    suite = f"suite_{tu_idx:03d}"
    lines = [
        "// SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co>",
        "// SPDX-License-Identifier: MIT",
        '#include "common/work.hpp"',
    ]
    if framework == "catch3":
        lines.append("#include <Progmasoft/Catch3/TestMacros.hpp>")
    elif framework == "catch2":
        lines.append("#include <catch2/catch_test_macros.hpp>")
    elif framework == "gtest":
        lines.append("#include <gtest/gtest.h>")
    elif framework == "boost":
        lines.append("#define BOOST_TEST_DYN_LINK")
        lines.append("#include <boost/test/unit_test.hpp>")
        lines.append(f"BOOST_AUTO_TEST_SUITE({suite})")
    lines.append("")

    for t in range(tests_per_tu):
        tname = f"test_{tu_idx:03d}_{t:03d}"
        seed_base = (tu_idx * 1000 + t + 1) * 17
        if framework in ("catch3", "catch2"):
            lines.append(f'TEST_CASE("{suite}/{tname}", "[{suite}]") {{')
        elif framework == "gtest":
            lines.append(f"TEST({suite}, {tname}) {{")
        elif framework == "boost":
            lines.append(f"BOOST_AUTO_TEST_CASE({tname}) {{")

        lines.append(f"    const std::uint64_t base = {seed_base}ULL;")
        lines.append(f"    const std::uint64_t r0 = bench_work::compute(base, {work_rounds});")
        lines.append(f"    const std::uint64_t r1 = bench_work::compute(base, {work_rounds});")
        for a in range(10):
            lhs = f"bench_work::mix(r0 + {a}ULL)"
            rhs = f"bench_work::mix(r1 + {a}ULL)"
            if framework in ("catch3", "catch2"):
                lines.append(f"    REQUIRE({lhs} == {rhs});")
            elif framework == "gtest":
                lines.append(f"    EXPECT_EQ({lhs}, {rhs});")
            elif framework == "boost":
                lines.append(f"    BOOST_TEST({lhs} == {rhs});")
        lines.append("}")
        lines.append("")

    if framework == "boost":
        lines.append("BOOST_AUTO_TEST_SUITE_END()")
        lines.append("")
    return "\n".join(lines)


def gen_boost_main(module_name: str) -> str:
    return (
        "// SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co>\n"
        "// SPDX-License-Identifier: MIT\n"
        "#define BOOST_TEST_DYN_LINK\n"
        f"#define BOOST_TEST_MODULE {module_name}\n"
        "#include <boost/test/unit_test.hpp>\n"
    )


def gen_assertions_tu(framework: str, scalar_count: int, matcher_count: int) -> str:
    lines = [
        "// SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co>",
        "// SPDX-License-Identifier: MIT",
        '#include "common/work.hpp"',
        "#include <string>",
        "#include <vector>",
    ]
    if framework == "catch3":
        lines.extend([
            "#include <Progmasoft/Catch3/TestMacros.hpp>",
            "#include <Progmasoft/Catch3/Matchers/String.hpp>",
            "#include <Progmasoft/Catch3/Matchers/Vector.hpp>",
        ])
    elif framework == "catch2":
        lines.extend([
            "#include <catch2/catch_test_macros.hpp>",
            "#include <catch2/matchers/catch_matchers_string.hpp>",
            "#include <catch2/matchers/catch_matchers_vector.hpp>",
        ])
    elif framework == "gtest":
        lines.extend([
            "#include <gtest/gtest.h>",
            "#include <gmock/gmock.h>",
        ])
    elif framework == "boost":
        lines.extend([
            "#define BOOST_TEST_DYN_LINK",
            "#define BOOST_TEST_MODULE bench_assertions",
            "#include <boost/test/unit_test.hpp>",
        ])
    lines.append("")

    # Scalar test
    if framework in ("catch3", "catch2"):
        lines.append('TEST_CASE("assertions/scalar", "[assertions]") {')
    elif framework == "gtest":
        lines.append("TEST(assertions, scalar) {")
    elif framework == "boost":
        lines.append("BOOST_AUTO_TEST_SUITE(assertions)")
        lines.append("BOOST_AUTO_TEST_CASE(scalar) {")

    lines.append("    std::uint64_t x = 1;")
    lines.append(f"    for (int i = 0; i < {scalar_count}; ++i) {{")
    lines.append("        const std::uint64_t a = bench_work::mix(x + static_cast<std::uint64_t>(i));")
    lines.append("        const std::uint64_t b = bench_work::mix(x + static_cast<std::uint64_t>(i));")
    if framework in ("catch3", "catch2"):
        lines.append("        REQUIRE(a == b);")
    elif framework == "gtest":
        lines.append("        EXPECT_EQ(a, b);")
    elif framework == "boost":
        lines.append("        BOOST_TEST(a == b);")
    lines.append("        x = a;")
    lines.append("    }")
    lines.append("}")
    lines.append("")

    # Matcher test
    if framework in ("catch3", "catch2"):
        lines.append('TEST_CASE("assertions/matchers", "[assertions]") {')
        lines.append("    using Catch::Matchers::ContainsSubstring;")
        lines.append("    using Catch::Matchers::Equals;")
        lines.append(f"    for (int i = 0; i < {matcher_count}; ++i) {{")
        lines.append("        const std::string s = bench_work::make_token(static_cast<std::uint64_t>(i));")
        lines.append('        REQUIRE_THAT(s, ContainsSubstring("canonique-item-"));')
        lines.append("        const std::vector<int> v = bench_work::make_seq(i);")
        lines.append("        const std::vector<int> expected = bench_work::make_seq(i);")
        lines.append("        REQUIRE_THAT(v, Equals(expected));")
        lines.append("    }")
        lines.append("}")
    elif framework == "gtest":
        lines.append("TEST(assertions, matchers) {")
        lines.append("    using ::testing::ContainerEq;")
        lines.append("    using ::testing::HasSubstr;")
        lines.append(f"    for (int i = 0; i < {matcher_count}; ++i) {{")
        lines.append("        const std::string s = bench_work::make_token(static_cast<std::uint64_t>(i));")
        lines.append('        EXPECT_THAT(s, HasSubstr("canonique-item-"));')
        lines.append("        const std::vector<int> v = bench_work::make_seq(i);")
        lines.append("        const std::vector<int> expected = bench_work::make_seq(i);")
        lines.append("        EXPECT_THAT(v, ContainerEq(expected));")
        lines.append("    }")
        lines.append("}")
    elif framework == "boost":
        lines.append("BOOST_AUTO_TEST_CASE(matchers) {")
        lines.append(f"    for (int i = 0; i < {matcher_count}; ++i) {{")
        lines.append("        const std::string s = bench_work::make_token(static_cast<std::uint64_t>(i));")
        lines.append('        BOOST_TEST(s.find("canonique-item-") != std::string::npos);')
        lines.append("        const std::vector<int> v = bench_work::make_seq(i);")
        lines.append("        const std::vector<int> expected = bench_work::make_seq(i);")
        lines.append("        BOOST_TEST(v == expected, boost::test_tools::per_element());")
        lines.append("    }")
        lines.append("}")
        lines.append("BOOST_AUTO_TEST_SUITE_END()")
    lines.append("")
    return "\n".join(lines)


def gen_cmake(framework: str, small_tus: int, medium_tus: int) -> str:
    pkg_block = {
        "catch3": "find_package(Catch3 CONFIG REQUIRED)\nset(FW_LIB Catch3::Catch3WithMain)",
        "catch2": "find_package(Catch2 CONFIG REQUIRED)\nset(FW_LIB Catch2::Catch2WithMain)",
        "gtest": "find_package(GTest CONFIG REQUIRED)\nset(FW_LIB GTest::gmock_main)",
        "boost": "find_package(Boost REQUIRED COMPONENTS unit_test_framework)\nset(FW_LIB Boost::unit_test_framework)",
    }[framework]

    small_srcs = [f"small/tu_{i:03d}.cpp" for i in range(small_tus)]
    medium_srcs = [f"medium/tu_{i:03d}.cpp" for i in range(medium_tus)]
    if framework == "boost":
        small_srcs.insert(0, "small/main.cpp")
        medium_srcs.insert(0, "medium/main.cpp")

    small_list = "\n  ".join(small_srcs)
    medium_list = "\n  ".join(medium_srcs)

    return f"""# SPDX-FileCopyrightText: 2026 Canonique <contact@canonique.co>
# SPDX-License-Identifier: MIT
cmake_minimum_required(VERSION 3.20)
project(bench_{framework} LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

{pkg_block}

add_executable(suite_small
  {small_list}
)
target_include_directories(suite_small PRIVATE "${{CMAKE_CURRENT_SOURCE_DIR}}/..")
target_link_libraries(suite_small PRIVATE ${{FW_LIB}})

add_executable(suite_medium
  {medium_list}
)
target_include_directories(suite_medium PRIVATE "${{CMAKE_CURRENT_SOURCE_DIR}}/..")
target_link_libraries(suite_medium PRIVATE ${{FW_LIB}})

add_executable(bench_assertions
  assertions/assertions.cpp
)
target_include_directories(bench_assertions PRIVATE "${{CMAKE_CURRENT_SOURCE_DIR}}/..")
target_link_libraries(bench_assertions PRIVATE ${{FW_LIB}})
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Catch3 comparative benchmark workloads.")
    parser.add_argument("out_dir", type=Path, help="Output directory for generated projects")
    parser.add_argument("--tus", type=int, default=20, help="Number of TUs in medium suite (default: 20)")
    parser.add_argument("--tests-per-tu", type=int, default=50, help="Tests per TU (default: 50)")
    parser.add_argument("--work-rounds", type=int, default=64, help="Deterministic CPU rounds per test (default: 64)")
    parser.add_argument("--scalar-assertions", type=int, default=100000, help="Scalar assertions count (default: 100000)")
    parser.add_argument("--matcher-assertions", type=int, default=10000, help="Matcher assertions count (default: 10000)")
    args = parser.parse_args()

    out: Path = args.out_dir
    write_text(out / "common" / "work.hpp", COMMON_WORK_HPP)

    for fw in ("catch3", "catch2", "gtest", "boost"):
        fw_dir = out / fw
        if fw == "boost":
            write_text(fw_dir / "small" / "main.cpp", gen_boost_main("suite_small"))
            write_text(fw_dir / "medium" / "main.cpp", gen_boost_main("suite_medium"))
        write_text(fw_dir / "small" / "tu_000.cpp", gen_suite_tu(fw, 0, args.tests_per_tu, args.work_rounds))
        for i in range(args.tus):
            write_text(fw_dir / "medium" / f"tu_{i:03d}.cpp", gen_suite_tu(fw, i, args.tests_per_tu, args.work_rounds))
        write_text(
            fw_dir / "assertions" / "assertions.cpp",
            gen_assertions_tu(fw, args.scalar_assertions, args.matcher_assertions),
        )
        write_text(fw_dir / "CMakeLists.txt", gen_cmake(fw, 1, args.tus))

    print(
        f"Generated workloads in {out}: small=1x{args.tests_per_tu} tests, "
        f"medium={args.tus}x{args.tests_per_tu} tests, "
        f"scalar={args.scalar_assertions}, matchers={args.matcher_assertions}"
    )


if __name__ == "__main__":
    main()
