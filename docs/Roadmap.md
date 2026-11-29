# Mapple (MPPL) Compiler Roadmap

Current version: **v0.1.8**. The compiler pipeline is complete for a small subset of the language (see the README for exactly what works). This file tracks what has been built and what comes next.

## Pipeline Status

| Stage | File | Status |
|---|---|---|
| Lexer | `src/lexer.py` | Done for the current subset. Greedy `::` / `;;`, line and column tracking, dedicated errors for unterminated strings, bad chars and malformed numbers. |
| Parser | `src/parser.py` | Done for declarations, assignment, print, `+`, calls and conversions. `func` / `class` are parsed into placeholders that the analyzer rejects as not implemented. |
| Semantic analysis | `src/semantic_analyzer.py` | Done for the current subset. Declaration before use, initialization tracking, exact type matching (no implicit conversion), conversion table, callability. |
| Code generation | `src/code_generator.py` | Done for the current subset. Transpiles to Python 3. |
| CLI | `src/main.py`, `src/process_control.py`, `mppl`, `mppl.bat` | Done. `run`, `pause`, `resume`, `stop`, `--show-python`, `--version`, `--doctor`. Programs run in memory with no output file. Installers for Windows and macOS. |

## Language Phases

| # | Phase | Status |
|---|---|---|
| 1 | Assignment | Complete |
| 2 | Control flow (`bool`, comparisons and logical operators done; `if`, `else`, `while` still to do) | In progress |
| 3 | Arrays | Planned |
| 4 | Functions | Planned |
| 5 | Modules | Planned |
| 6 | Classes | Planned |

The README has the detailed scope and completion criteria for each phase.

## What Works Today (v0.1.8)

- `let <int|num|str|bool> name = expr;` and `let <type> name;`
- Reassignment, with declaration-before-use and type checking
- `print(expr);`
- `input()` / `input("prompt")`
- Conversions: `.int`, `.num`, `.str`, `.bool` (from `str`), `.char` (from `str`, emitted unchanged)
- Arithmetic: `+ - * / %`, unary `-`, parentheses, precedence and left associativity. Both operands must have the same type. `int / int` truncates toward zero and `%` takes the sign of the left operand, as in Java
- No implicit conversion anywhere: `let num x = 5;` and `int + num` are errors
- Literals: `int`, `num`, `str`, `char` (print only), `true` / `false`
- Logical operators `&&` / `and`, `||` / `or`, `!` / `not` (interchangeable, Java precedence, short-circuit, `bool` operands only)
- `bool` variables and comparisons `== != < > <= >=` (equality on same-type operands, ordering on two `int`s or two `num`s). A `bool` prints as `true` / `false`. `.bool` accepts only "true" and "false"
- `//` comments
- CLI: `mppl run|pause|resume|stop <file>.mp`; programs run as a child process with no generated file on disk

## Hardening Backlog (Phase 5.1)

Round 1 is complete. It fixed the parser arithmetic and assignment interaction (BUG-01), scalar callability (BUG-03), uninitialized variable detection (BUG-04), conversion lookup direction (BUG-07), `.bool` codegen (BUG-08), mandatory semicolons (BUG-15) and `int` to `num` widening (BUG-16, since removed; see below).

Round 2 fixed char literal parsing (NEW-06). It also added widening inside arithmetic (NEW-02) and fixed the widened value's Python type (NEW-01). All implicit widening was then removed, because the spec allows no implicit conversion: `let num x = 5;` and `int + num` are errors, and NEW-01 and NEW-02 no longer apply. Still open:

| ID | Area | Problem |
|---|---|---|
| NEW-03 | Semantic | `input(n)` with a non-string argument passes semantic analysis. |
| NEW-04 | Parser | `print();` gives a cryptic "unexpected token" error. |
| NEW-05 | Semantic | An uninitialized variable used as a callee reports the uninitialized error before the "not callable" error. |

## Known Gaps Worth Fixing Early

These are not part of the numbered bug list but affect day-to-day use:

- `++` is lexed but not parsed, and there is no `--`.
- Division by zero is not detected at compile time (it raises `ZeroDivisionError` when the program runs).
- Parser errors carry no line or column.
- Pause / resume / stop track the program by process id. A force-killed `run` terminal can leave a stale record, and pid reuse could make `stop` hit an unrelated process. A creation-time check would close this.
- `tests/run_tests.py` checks compilation only (generated Python or error message). Nothing executes programs, and there are no isolated unit tests for the lexer, parser, analyzer or generator.
- `install.bat` writes the full expanded PATH back with `setx`, which can duplicate entries or truncate at 1024 characters.

## Upcoming Language Features

### Arithmetic

Done: `+ - * / %`, unary `-`, parentheses, precedence, left associativity and call argument lists.
Remaining: `++` / `--` and compound assignment.

### Control Flow

Done: the `bool` type, `true` / `false`, the comparison operators and the logical operators.

Remaining:

- `if` / `else` / `while` with the block syntax from the spec (`if (cond): ... ;`).
- Ordering comparisons on `str` / `char` if wanted.
- A declarable `char` (the spec's example `let char initial = 'C';` is rejected today).

### Functions

- Real `FuncDeclNode`, parameters with types, `return`, scoped symbol tables.
- Argument count and type checking, Python `def` output.

### Classes

- Fields, methods, constructors, Python class output. Depends on functions.

### Runtime and Standard Library

- v0.1 / v0.2 rely on Python's `print()` and `input()`.
- Later: file I/O and more string methods.
