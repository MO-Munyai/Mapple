# Mapple (MPPL) Compiler Roadmap

Current version: **v0.2.0**. The compiler pipeline is complete for a small subset of the language (see the README for exactly what works). This file tracks what has been built and what comes next.

## Pipeline Status

| Stage | File | Status |
|---|---|---|
| Lexer | `src/lexer.py` | Done for the current subset. Greedy `::` / `;;`, line and column tracking, dedicated errors for unterminated strings, bad chars and malformed numbers. |
| Parser | `src/parser.py` | Done for declarations, assignment, print, `+`, calls and conversions. `func` / `class` are placeholders. |
| Semantic analysis | `src/semantic_analyzer.py` | Done for the current subset. Declaration before use, initialization tracking, type matching, `int` to `num` widening, conversion table, callability. |
| Code generation | `src/code_generator.py` | Done for the current subset. Transpiles to Python 3. |
| CLI | `src/main.py`, `src/process_control.py`, `mppl`, `mppl.bat` | Done. `run`, `pause`, `resume`, `stop`, `--show-python`, `--version`, `--doctor`. Programs run in memory with no output file. Installers for Windows and macOS. |

## Language Phases

| # | Phase | Status |
|---|---|---|
| 1 | Assignment | Complete |
| 2 | Control flow (`if`, `else`, `while`, comparisons, `bool`) | Planned |
| 3 | Arrays | Planned |
| 4 | Functions | Planned |
| 5 | Modules | Planned |
| 6 | Classes | Planned |

The README has the detailed scope and completion criteria for each phase.

## What Works Today (v0.2.0)

- `let <int|num|str> name = expr;` and `let <type> name;`
- Reassignment, with declaration-before-use and type checking
- `print(expr);`
- `input()` / `input("prompt")`
- Conversions: `.int`, `.num`, `.str`, `.bool` (from `str`), `.char` (from `str`, emitted unchanged)
- `+` on matching `str`, `int`, `num`, and mixed `int` / `num` (widens to `num`)
- Literals: `int`, `num`, `str`, `char` (print only)
- `//` comments
- CLI: `mppl run|pause|resume|stop <file>.mp`; programs run as a child process with no generated file on disk

## Hardening Backlog (Phase 5.1)

Round 1 is complete. It fixed the parser arithmetic and assignment interaction (BUG-01), scalar callability (BUG-03), uninitialized variable detection (BUG-04), conversion lookup direction (BUG-07), `.bool` codegen (BUG-08), mandatory semicolons (BUG-15) and `int` to `num` widening (BUG-16).

Round 2 has fixed char literal parsing (NEW-06) and widening inside arithmetic (NEW-02). Still open:

| ID | Area | Problem |
|---|---|---|
| NEW-01 | Codegen | `let num x = 5;` stores a Python int, so `x.str` gives `"5"` instead of `"5.0"`. |
| NEW-03 | Semantic | `input(n)` with a non-string argument passes semantic analysis. |
| NEW-04 | Parser | `print();` gives a cryptic "unexpected token" error. |
| NEW-05 | Semantic | An uninitialized variable used as a callee reports the uninitialized error before the "not callable" error. |

## Known Gaps Worth Fixing Early

These are not part of the numbered bug list but affect day-to-day use:

- `func` and `class` compile to nothing without any error. They should fail loudly until implemented.
- `-`, `*`, `%` are not lexed, and `/` and `++` are lexed but not parsed. The semantic rules for the arithmetic operators already exist.
- `,` is not lexed, so calls cannot take more than one argument.
- `+` is right-associative and there is no precedence or parenthesized grouping. This needs to be fixed before `-` is added, or `10 - 3 - 2` will evaluate wrongly.
- Parser errors carry no line or column.
- `--doctor` crashes on Windows consoles that use `cp1252` because of the emoji in its output.
- Pause / resume / stop track the program by process id. A force-killed `run` terminal can leave a stale record, and pid reuse could make `stop` hit an unrelated process. A creation-time check would close this.
- There is no automated test runner. The suites in `tests/errors/` and `tests/pressure/` are checked by hand.
- `install.bat` writes the full expanded PATH back with `setx`, which can duplicate entries or truncate at 1024 characters.

## Upcoming Language Features

### Arithmetic

- Lex `-`, `*`, `%`; parse `/` and `++`.
- Replace the single right-recursive `+` rule with precedence levels and left associativity.
- Add parenthesized expressions.

### Control Flow

- `if` / `else` / `while` with the block syntax from the spec (`if (cond): ... ;`).
- Comparison and logical operators.
- `true` / `false` literals and a declarable `bool`.

### Functions

- Real `FuncDeclNode`, parameters with types, `return`, scoped symbol tables.
- Argument count and type checking, Python `def` output.

### Classes

- Fields, methods, constructors, Python class output. Depends on functions.

### Runtime and Standard Library

- v0.1 / v0.2 rely on Python's `print()` and `input()`.
- Later: file I/O and more string methods.
