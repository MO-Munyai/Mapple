"""Compiler test runner.

Compiles every .mp file in examples/, tests/errors/ and tests/pressure/ and compares the
result (the generated Python, or the error message) with tests/expected.json.

    python tests/run_tests.py                run all tests
    python tests/run_tests.py -k widen       only tests whose path contains "widen"
    python tests/run_tests.py --update       rewrite expected.json from the current output

After --update, read the diff of expected.json before committing it. A recorded result is
only as correct as the compiler was when it was recorded.
"""
import json
import os
import sys

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TESTS_DIR)
EXPECTED_FILE = os.path.join(TESTS_DIR, "expected.json")
SUITES = ["examples", os.path.join("tests", "errors"), os.path.join("tests", "pressure")]

sys.path.insert(0, os.path.join(ROOT, "src"))
from main import compile_file  # noqa: E402


def collect(keyword):
    paths = []
    for suite in SUITES:
        folder = os.path.join(ROOT, suite)
        for name in sorted(os.listdir(folder)):
            if name.endswith(".mp"):
                rel = f"{suite}/{name}".replace("\\", "/")
                if keyword is None or keyword in rel:
                    paths.append(rel)
    return paths


def compile_result(rel):
    try:
        return {"status": "ok", "output": compile_file(os.path.join(ROOT, rel))}
    except Exception as e:
        return {"status": "error", "output": str(e)}


def main():
    args = sys.argv[1:]
    update = "--update" in args
    keyword = args[args.index("-k") + 1] if "-k" in args else None

    paths = collect(keyword)
    results = {rel: compile_result(rel) for rel in paths}

    try:
        with open(EXPECTED_FILE, encoding="utf-8") as f:
            expected = json.load(f)
    except FileNotFoundError:
        expected = {}

    if update:
        expected.update(results)
        if keyword is None:
            expected = {rel: expected[rel] for rel in results}
        with open(EXPECTED_FILE, "w", encoding="utf-8", newline="\n") as f:
            json.dump(dict(sorted(expected.items())), f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(f"Updated {EXPECTED_FILE} ({len(results)} tests recorded).")
        return 0

    failures = []
    for rel, got in results.items():
        want = expected.get(rel)
        if want is None:
            failures.append((rel, "no expected result recorded (run with --update)"))
        elif got != want:
            failures.append((rel, f"expected {want['status']}: {want['output']!r}\n"
                                  f"         got {got['status']}: {got['output']!r}"))
        elif rel.startswith("examples/") and got["status"] != "ok":
            failures.append((rel, f"example must compile, but failed: {got['output']!r}"))
        elif rel.startswith("tests/errors/") and got["status"] != "error":
            failures.append((rel, "error test must fail to compile, but it compiled"))

    if keyword is None:
        for rel in expected:
            if rel not in results:
                failures.append((rel, "expected.json lists this test but the file is gone"))

    for rel, why in failures:
        print(f"FAIL {rel}\n     {why}")
    print(f"\n{len(results) - len([f for f in failures if f[0] in results])} passed, {len(failures)} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
