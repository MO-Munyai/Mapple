# Mapple (MPPL) v0.1.8

Mapple is a small, beginner-oriented compiled language that currently transpiles `.mp` source files into Python and then executes the generated Python with the same interpreter that launched the compiler.

The implementation is intentionally strict: variables must be declared before use, declared types are checked during semantic analysis, and mixed-type operations require explicit conversion through Mapple's dot-style conversion syntax such as `.str`, `.int`, and `.num`.

This repository is an early compiler implementation, not a production language runtime. The core pipeline exists and works for the supported subset, but several language constructs are still placeholders or partially implemented.

## Current Version

The active compiler version is `0.1.8`.

The version is defined in [`src/main.py`](src/main.py):

```python
VERSION = "0.1.8"
```

You can verify it with:

```powershell
python src\main.py --version
```

Or, after installing the launcher on your PATH:

```powershell
mppl --version
```

Expected output:

```text
Mapple Compiler v0.1.8
```

## Requirements

- Python 3.10 or newer.
- A terminal that can run either the Windows batch launcher or the Unix-style shell launcher.
- No third-party Python packages are required.

The compiler uses only the Python standard library:

- `sys`
- `os`
- `subprocess`
- `enum`
- `json`, `hashlib`, `signal`, `time` and `ctypes` (process control)

## Repository Layout

```text
Mapple/
  README.md
  install.bat
  mppl.bat
  mppl
  setup_mac.sh
  examples/
    hello_world.mp
    hello_mapple.mp
    test_file.mp
    arithmetic.mp
    booleans.mp
    logic.mp
    assignment_basic.mp
    assignment_expr_rhs.mp
    assignment_str_reassign.mp
    assignment_num_reassign.mp
    assignment_multiple.mp
    assignment_uom_rhs.mp
    assignment_uninit.mp
  tests/
    run_tests.py   compile-and-compare test runner
    expected.json  recorded result for every test program
    errors/        programs that are expected to fail (lexer, parser, semantic errors)
    pressure/      pressure-test suite (E, G, L, N, P, R, S, T series)
  docs/
    MPPL_Spec.docx
    Roadmap.md
    SPEC_STATUS.md
    TODO.md
    archive/       early syntax sketches kept for reference
  src/
    ast_nodes.py
    code_generator.py
    lexer.py
    main.py
    parser.py
    process_control.py
    semantic_analyzer.py
    tokens.py
```

Important paths:

- [`src/main.py`](src/main.py) is the CLI entry point and compiler pipeline coordinator.
- [`src/process_control.py`](src/process_control.py) tracks running programs and implements pause, resume and stop.
- [`src/lexer.py`](src/lexer.py) converts raw source text into tokens.
- [`src/tokens.py`](src/tokens.py) defines token types and token metadata.
- [`src/parser.py`](src/parser.py) builds the current AST representation.
- [`src/ast_nodes.py`](src/ast_nodes.py) defines concrete AST node classes.
- [`src/semantic_analyzer.py`](src/semantic_analyzer.py) performs declaration and type checks.
- [`src/code_generator.py`](src/code_generator.py) emits Python code.
- [`examples/`](examples) contains runnable sample `.mp` programs.
- [`tests/`](tests) contains error-case programs (`tests/errors/`) and the pressure-test suite (`tests/pressure/`).
- [`docs/Roadmap.md`](docs/Roadmap.md) tracks pipeline status, open bugs and upcoming features.
- [`docs/SPEC_STATUS.md`](docs/SPEC_STATUS.md) lists where the compiler differs from the design spec.

## How To Run

### Run Without Installing

From the project directory:

```powershell
python src\main.py run examples\hello_world.mp
```

On macOS or Linux:

```bash
python3 src/main.py run examples/hello_world.mp
```

When run normally, the compiler:

1. Reads the `.mp` file.
2. Lexes the source into tokens.
3. Parses the tokens into AST nodes.
4. Runs semantic validation.
5. Generates Python code.
6. Starts a child process that compiles the file again and runs the generated Python in memory.

No intermediate file is written. The program runs as a separate process so it can be paused, resumed and stopped from another terminal (see the [CLI Reference](#cli-reference)). For example:

```powershell
python src\main.py run examples\hello_world.mp
```

compiles the program and runs it immediately.

### Show Generated Python Without Running It

Use `--show-python` when you want to inspect the generated Python:

```powershell
python src\main.py run examples\hello_mapple.mp --show-python
```

Example generated output:

```python
name = "Mapple"
version = "v0.1.8"
print(("Current " + (str(name) + (" version is " + str(version)))))
```

This mode returns after printing the generated Python and does not run it.

### Windows Launcher

The Windows launcher is [`mppl.bat`](mppl.bat):

```bat
@echo off
python "%~dp0src\main.py" %*
```

After the project directory is on your PATH, run:

```powershell
mppl run examples\hello_world.mp
mppl --version
mppl --doctor
```

### Windows Install Script

Run:

```powershell
.\install.bat
```

The installer:

1. Checks that `python` is available.
2. Checks for an existing `mppl --version`.
3. Adds the current project directory to the user PATH using `setx`.
4. Asks you to restart the terminal so PATH changes apply.

Important limitation: `setx PATH "%PATH%;%CURRENT_DIR%"` writes the expanded current PATH back to the user PATH. On Windows, this can duplicate entries and may be affected by PATH length limits. Review your PATH if you use the installer repeatedly.

### macOS / Linux Launcher

The Unix-style launcher is [`mppl`](mppl):

```bash
#!/bin/zsh
python3 "$(dirname "$0")/src/main.py" "$@"
```

Make it executable:

```bash
chmod +x ./mppl
```

Then run:

```bash
./mppl run examples/hello_world.mp
```

### macOS Setup Script

Run:

```bash
./setup_mac.sh
```

The script:

1. Checks for `python3`.
2. Marks `./mppl` executable.
3. Adds the current directory to `.zshrc` or `.bash_profile` if it is not already in PATH.

The project notes still list "fix the mac setup and files" as an outstanding item, so treat this script as useful but not heavily validated.

## CLI Reference

```text
mppl run <file>.mp [--show-python]
mppl pause <file>.mp
mppl resume <file>.mp
mppl stop <file>.mp
mppl --version
mppl --doctor
```

Running `mppl` with a bare file name (`mppl hello.mp`) is an error. It prints a hint to use `mppl run hello.mp`.

Commands exit with `0` on success and `1` on any error.

### `mppl run <file>.mp`

Compiles and runs a Mapple source file.

```powershell
mppl run examples\test_file.mp
```

- The file is compiled first. Lexer, parser and semantic problems are reported as `COMPILER ERROR: <message>` and nothing runs.
- The program then runs in a child process, with the same Python interpreter that launched the compiler. No output file is written.
- `input()` reads from the terminal as normal, and output appears in the same terminal.
- If the program fails while running (for example `"abc".int`), it prints `--- [MPPL] Execution failed: <ErrorType>: <message> ---`.
- Ctrl+C prints `--- [MPPL] Interrupted ---`.
- The command returns when the program finishes, fails, or is stopped.
- A file can only run once at a time. Running it again while it is active is an error.

### `mppl pause <file>.mp`

Pauses the running program. Run this from a second terminal while `run` is active in the first. The program freezes where it is, including while it waits at `input()`, and `run` keeps waiting.

### `mppl resume <file>.mp`

Resumes a program that was paused with `pause`. It is an error if the program is not paused.

### `mppl stop <file>.mp`

Kills the running program, whether it is running or paused. The `run` terminal prints `--- [MPPL] Stopped: <file> ---`.

A program also ends on its own when it runs to completion or fails with an error. After that, `pause`, `resume` and `stop` report that the file is not running.

How it works: `run` records the child process id in `~/.mapple/runs/` (one small JSON file per running program, keyed by the file's full path) and removes it when the program ends. `pause` and `resume` suspend and continue that process (`NtSuspendProcess` on Windows, `SIGSTOP` / `SIGCONT` elsewhere), and `stop` terminates it. Files are matched by full path, so `hello.mp` and `.\hello.mp` are the same program.

### `mppl run <file>.mp --show-python`

Prints the generated Python code and exits without running it.

### `mppl --version`

Prints the compiler version.

### `mppl --doctor`

Prints diagnostic information:

- Python executable path.
- Python version.
- Compiler directory.
- Platform string.

The compiler switches stdout to UTF-8 on startup, so the emoji in the output do not crash terminals or pipes that use a legacy encoding such as `cp1252`.

## Language Features Currently Implemented

### Comments

Single-line comments start with `//`:

```mapple
// This is a comment
print("Hello World");
```

Block comments are not implemented.

### Statement Terminators

Every statement requires a `;` terminator:

```mapple
let str name = "Mapple";
print(name);
```

Semicolons are mandatory. A missing `;` is a hard syntax error at the parser stage.

### Variable Declarations

Variables are declared with:

```mapple
let <type> <name> = <expression>;
```

Examples:

```mapple
let str name = "Mapple";
let int age = 21;
let num weight = 72.5;
```

Declarations without initializers are accepted by the parser:

```mapple
let int age;
```

Generated Python:

```python
age = None
```

However, any attempt to read `age` before assigning it a value is a **semantic error**:

```mapple
let int age;
print(age);  // Semantic Error: Variable 'age' is declared but has no value.
```

The first successful assignment marks the variable as initialized and allows it to be read.

A declaration must name a type. `let x = 5;` is a syntax error, and so is `let char c = 'a';` because `char` is not a declaration type (see below).

### Assignment

Declared variables can be reassigned with `<name> = <expression>;`:

```mapple
let int age = 20;
age = 25;
age = age + 1;
```

Rules:

- The target must be a plain variable name that was declared earlier.
- The right-hand side must have exactly the variable's type. There are no implicit conversions; use an explicit one such as `.num`.
- Chained assignment (`a = b = 5`) is a syntax error.
- Assigning to a literal, a member access, or any other expression (`5 = 20;`, `x.str = "a";`) is a syntax error.
- The first assignment to a variable declared without a value marks it as initialized.

Generated Python is a plain assignment: `age = 25`.

### Primitive Types

The current implementation recognizes these type keywords:

- `int`
- `num`
- `str`
- `bool`

`int` is a whole number, `num` is a decimal number, and `bool` is `true` or `false` (see [Booleans And Comparisons](#booleans-and-comparisons)).

The semantic layer also knows one more type that you cannot declare variables of:

- `char`: single-quoted literals (`'x'`) have type `char`. A `char` can be printed, but it cannot be assigned to a `str` variable or added to a `str`. `str.char` is a valid conversion, though the generator currently emits the value unchanged.

### Literals

Implemented literals:

```mapple
42
3.14
"hello"
'x'
```

Important details:

- Integer literals become `INT_LIT`.
- Decimal literals become `NUM_LIT`.
- Double-quoted strings become `STR_LIT`.
- Single-quoted characters become `CHAR_LIT`.
- `true` and `false` become `BOOL_LIT`.
- Mapple has no escape-sequence handling of its own. The text between the quotes is copied into the generated Python literal unchanged, so Python's escapes (such as `\n`) happen to work. A `"` cannot appear inside a string.
- A string with no closing `"` raises a lexer error with the starting line.
- A char literal must hold exactly one character, otherwise the lexer raises an error.
- A number with more than one decimal point (`1.2.3`) raises a lexer error.
- A leading `-` is the unary minus operator, not part of the literal: `-5` is `-` applied to `5`.
- Integers have no size limit, because they become Python ints.

### Print

`print` is implemented as a language keyword:

```mapple
print("Hello World");
```

Generated Python:

```python
print("Hello World")
```

`print` takes exactly one expression in parentheses and requires the trailing `;`. `print();` and `print "x";` are syntax errors. It accepts any expression that passes semantic analysis. A `bool` is printed as `true` or `false`.

### Input

`input` is implemented as a built-in call recognized by semantic analysis and code generation:

```mapple
let str name = input("Enter your name: ").str;
let int age = input("Enter your age: ").int;
let num weight = input("Enter your weight: ").num;
```

Generated Python:

```python
name = str(input("Enter your name: "))
age = int(input("Enter your age: "))
weight = float(input("Enter your weight: "))
```

Current behavior:

- `input(...)` semantically returns `str`.
- `input` takes zero or one argument. More than one is a semantic error.
- The argument expression is checked (an undeclared variable is an error), but its type is not. `input(5)` compiles and Python accepts it as the prompt (NEW-03).
- Conversions are expressed through member access such as `.int`, `.num`, and `.str`.
- Invalid user input is handled by Python at runtime, not by Mapple. For example, entering `abc` for `.int` raises Python's `ValueError`.

### Explicit Type Conversion

Mapple uses dot-style conversion syntax:

```mapple
age.str
input("Age: ").int
input("Weight: ").num
```

The generator maps these conversions to Python wrappers:

```python
str(age)
int(input("Age: "))
float(input("Weight: "))
```

Current generated mappings:

- `.int` -> `int(...)`
- `.num` -> `float(...)`
- `.str` -> `str(...)`, except `bool.str`, which gives `"true"` or `"false"`
- `.bool` -> a helper call `_mp_to_bool(...)` that accepts only `"true"` and `"false"`
- `.char` -> the value unchanged (no Python wrapper is emitted)
- converting a type to itself (`name.str` when `name` is a `str`) -> the value unchanged

Allowed conversions, from the table in the semantic analyzer:

| From | `.int` | `.num` | `.str` | `.char` | `.bool` |
|---|---|---|---|---|---|
| `int` | self | yes | yes | no | no |
| `num` | yes | self | yes | no | no |
| `str` | yes | yes | self | yes | yes |
| `bool` | no | no | yes | no | self |

"self" means converting a type to itself, which is always allowed and emits nothing. `char` has no conversions to other types. Anything not in the table is rejected at semantic analysis with `Type <T> has no method .<name>`.

Conversions can be chained (`s.bool.str`) and can be applied to any expression that has a type, including `input(...)`.

A conversion that the compiler allows can still fail when the program runs. `"abc".int` compiles, and Python raises `ValueError` at runtime. The same goes for `"yes".bool`.

### Arithmetic And String Concatenation

Operators, from tightest to loosest binding:

| Level | Operators | Notes |
|---|---|---|
| 1 | `.int` `.num` `.str` ... | Conversions, applied to the thing on their left: `a + b.str` is `a + (b.str)` |
| 2 | unary `-`, `!`, `not` | `-x`, `-5`, `3 - -2`, `!done` |
| 3 | `*` `/` `%` | Left to right |
| 4 | `+` `-` | Left to right |
| 5 | `==` `!=` `<` `>` `<=` `>=` | Left to right, result is `bool` (see [Booleans And Comparisons](#booleans-and-comparisons)) |
| 6 | `&&` `and` | Left to right, short-circuit, `bool` operands only |
| 7 | `\|\|` `or` | Left to right, short-circuit, `bool` operands only |

Parentheses group: `(1 + 2) * 3`. Parentheses can also be followed by a conversion: `(1 + 2).str`.

```mapple
let int a = 10;
let int b = 3;

print((a + b * 2).str);    // 16
print(((a + b) * 2).str);  // 26
print((a - b - 2).str);    // 5, because it is (a - b) - 2
print((-a + b).str);       // -7
```

Type rules. Both operands must have exactly the same type. There is no implicit conversion:

| Operator | Allowed operand types | Result |
|---|---|---|
| `+` | `str + str`, `int + int`, `num + num` | same type |
| `-` `*` `/` `%` | `int` with `int`, `num` with `num` | same type |
| unary `-` | `int` or `num` | same type |

Mixing `int` and `num` is an error. Convert one side first:

```mapple
let num a = 2.5;
let int b = 4;
// print((a * b).str);        // Semantic Error: Cannot apply '*' to num and int
let num c = a * b.num;        // 10.0
```

Division and modulo follow Java:

- `int / int` is integer division and returns an `int`, truncated toward zero: `7 / 2` is `3`, `-7 / 2` is `-3`, `7 / -2` is `-3`.
- `num / num` is ordinary division (`7.0 / 2.0` is `3.5`).
- `%` takes the sign of the left operand: `-7 % 3` is `-1`, `7 % -3` is `1`, `-7.5 % 2.0` is `-1.5`. The identity `a == (a / b) * b + a % b` holds for `int`s.
- Dividing an `int` or `num` by zero is not detected by the compiler. It fails when the program runs, with `ZeroDivisionError`. (Unlike Java, `num / 0.0` is an error, not infinity.)

Python's own `//` and `%` round toward negative infinity, so the generator does not use them. When a program uses `int / int` or `%`, the generated Python starts with small helper functions (`_mp_idiv`, `_mp_imod`, `_mp_fmod`). They only appear when needed, and `--show-python` shows them.

Converting with `.int` also truncates toward zero: `(-2.7).int` is `-2`.

Other mixed-type combinations are rejected. For example:

```mapple
let int age = 21;
print("Age: " + age);
```

This fails because `str + int` is not allowed. Use:

```mapple
print("Age: " + age.str);
```

`str` supports only `+`. Using `-`, `*`, `/` or `%` on strings or chars is an error.

### Booleans And Comparisons

`bool` is a type with two values, written `true` and `false`:

```mapple
let bool done = false;
let bool adult = 20 >= 18;
let bool flag;      // declared without a value; assign it before reading it
flag = true;
```

`true`, `false` and `bool` are reserved words, so they cannot be used as variable names (nor can `and`, `or` and `not`, see below).

Comparison operators produce a `bool`:

| Operator | Meaning | Operand types |
|---|---|---|
| `==` `!=` | equal, not equal | two values of the same type: `int`, `num`, `str`, `char` or `bool` |
| `<` `>` `<=` `>=` | ordering | two `int`s or two `num`s |

Comparison binds looser than arithmetic and tighter than assignment, so `2 + 3 > 4` is `(2 + 3) > 4`. Comparisons are left-associative, but because the operands must have the same type, `1 < 2 < 3` is rejected (it would compare a `bool` with an `int`). Use parentheses to group: `(1 < 2) == true`.

As with arithmetic, there is no implicit conversion: `1 < 2.5` and `"1" == 1` are errors. Strings, chars and bools cannot be ordered (`"a" < "b"` is an error), only compared with `==` and `!=`.

A `bool` prints as `true` or `false` (not Python's `True` / `False`), both with `print` and with `.str`:

```mapple
let bool adult = 20 >= 18;
print(adult);                      // true
print("adult: " + adult.str);      // adult: true
```

Text can be turned into a `bool` with `.bool`, but only the exact text `"true"` or `"false"` is accepted. Anything else fails when the program runs with `ValueError: cannot convert 'yes' to bool (expected true or false)`. (Python's own `bool("false")` is `True`, so the generator uses a helper, `_mp_to_bool`, instead.)

```mapple
let bool answer = input("true or false? ").bool;
```

Logical operators combine and negate `bool` values. Each one can be written as a symbol or as a word, and the two forms mean exactly the same thing:

| Meaning | Symbol | Word |
|---|---|---|
| and | `&&` | `and` |
| or | `\|\|` | `or` |
| not | `!` | `not` |

You can use either form everywhere and even mix them in one expression:

```mapple
let int age = 20;
let bool hasTicket = true;

let bool a = age >= 18 && hasTicket;
let bool b = age >= 18 and hasTicket;
let bool c = !hasTicket || age < 13;
let bool d = not hasTicket or age < 13 && hasTicket;   // mixing is fine
```

Rules:

- Every operand must be a `bool`. `1 && true`, `!5` and `"a" and "b"` are errors; there is no truthiness.
- `!` / `not` bind tightest (like unary minus), then comparisons, then `&&` / `and`, then `||` / `or`. So `true || false && false` is `true || (false && false)`.
- Because `!` and `not` bind tighter than comparison (as in Java), `not x > 2` means `(not x) > 2` and is a type error for an `int`. Write `!(x > 2)` or `not (x > 2)`. This differs from Python, where `not` binds looser than comparison.
- `&&` / `and` and `||` / `or` are evaluated left to right and short-circuit: the right side is skipped when the left side already decides the result. `false && (1 / 0 == 0)` is `false` and never divides.
- A single `&` or `|` is a lexer error. `!=` is still "not equal" and `!` is only negation when it is not followed by `=`.
- `and`, `or` and `not` are reserved words, like `true`, `false` and `bool`, so they cannot be used as variable names.

`if`, `else` and `while` are not implemented yet, so a `bool` can be stored, printed, compared and combined, but it cannot yet control anything.

### No Implicit Conversions

Mapple never converts a value to another type on its own. A value can only be used where its exact type is expected, in declarations, assignments and expressions alike:

```mapple
let num weight = 5;      // Type Mismatch: Cannot assign int to num variable 'weight'. Use a num expression, or convert with .num.
let num weight = 5.0;    // fine
```

Convert explicitly with a conversion such as `.num`, `.int` or `.str`:

```mapple
let int count = 5;
let num weight = count.num;
```

Converting `num` to `int` with `.int` truncates toward zero (it is Python's `int(...)`).

### Declaration Before Use

Variables must be declared before they are read:

```mapple
print(name); // semantic error
let str name = "Mapple";
```

The semantic analyzer stores declared names in a symbol table and rejects unknown variable access.

### Duplicate Declaration Checks

Declaring the same variable name twice in the same current global symbol table is rejected:

```mapple
let str name = "A";
let str name = "B"; // semantic error
```

There is no lexical scope model yet, so all currently analyzed declarations share one symbol table.

## Compiler Architecture

The compiler is a direct multi-phase pipeline coordinated by `run_compiler()` in [`src/main.py`](src/main.py).

### 1. CLI And File Loading

`main.py` reads command-line arguments from `sys.argv`. The first argument is the command (`run`, `pause`, `resume` or `stop`) and the second is the file.

Special flags:

- `--version`
- `--doctor`

Compilation mode expects the first argument to be a source file path. The source file is read into a single string before compilation.

### 2. Lexical Analysis

Implemented in [`src/lexer.py`](src/lexer.py).

The lexer scans the source character by character and emits `Token` objects. Each token records:

- token type
- token value
- source line
- source column

The lexer handles:

- whitespace skipping
- line tracking
- `//` comments
- string literals
- char literals
- integer and decimal number literals
- identifiers
- keywords
- basic operators and punctuation
- greedy scanning for `::` and `;;`

Keyword mapping:

```python
{
    "let": TokenType.LET,
    "func": TokenType.FUNC,
    "class": TokenType.CLASS,
    "print": TokenType.PRINT,
    "input": TokenType.INPUT,
    "return": TokenType.RETURN,
    "int": TokenType.INT_TYPE,
    "num": TokenType.NUM_TYPE,
    "str": TokenType.STR_TYPE,
    "bool": TokenType.BOOL_TYPE,
    "true": TokenType.BOOL_LIT,
    "false": TokenType.BOOL_LIT,
    "and": TokenType.AND,
    "or": TokenType.OR,
    "not": TokenType.NOT,
}
```

One important implementation detail: when an identifier appears after a dot, it is forced to `ID` rather than being treated as a keyword. This allows conversion syntax like:

```mapple
age.str
```

Without that rule, `str` would become `STR_TYPE` and member access parsing would fail.

### 3. Token Model

Implemented in [`src/tokens.py`](src/tokens.py).

`TokenType` is an `Enum` with categories for:

- keywords and types
- literals
- operators and symbols
- block delimiters
- parentheses
- EOF

The token set is larger than the currently supported parser behavior. `++` (`PLUS_PLUS`) is emitted by the lexer, but the parser has no rule for it, so using it is a syntax error. `RETURN` is tokenized but never parsed, and `FUNC`, `CLASS`, `COLON`, `D_COLON` and `CLASS_END` are only used by the `func` and `class` placeholders.

### 4. Parsing

Implemented in [`src/parser.py`](src/parser.py).

The parser is a recursive descent parser. Its `parse()` method reads statements until EOF and returns a list of AST nodes.

Currently parsed concrete AST nodes:

- `VarDeclNode`
- `AssignmentNode`
- `PrintNode`
- `LiteralNode`
- `VarAccessNode`
- `BinaryOpNode`
- `UnaryOpNode`
- `CallNode`
- `MemberAccessNode`

Expressions use one function per precedence level:

```text
expression  := logical_or ('=' expression)?
logical_or  := logical_and (('||' | 'or') logical_and)*
logical_and := comparison (('&&' | 'and') comparison)*
comparison := additive (('==' | '!=' | '<' | '>' | '<=' | '>=') additive)*
additive   := term (('+' | '-') term)*
term       := unary (('*' | '/' | '%') unary)*
unary      := ('-' | '!' | 'not') unary | postfix
postfix    := primary ('.' ID)*
primary    := literal | name | name '(' [expression (',' expression)*] ')' | '(' logical_or ')'
```

`+ - * / %` are left-associative. An assignment is only accepted when the left side turns out to be a plain variable, which keeps the earlier error messages for `a + b = c`, `5 = 20`, `x.str = "a"` and `a = b = 5`.

Partially parsed placeholders (not real AST nodes):

- classes
- functions

Classes and functions currently return string placeholders like:

```text
ClassNode(Name, Body: ...)
FuncNode(Name, Body: ...)
```

The semantic analyzer rejects these placeholders with `Not Implemented: Functions ('func') are not supported yet.` (or the same for classes), so a program that uses them stops before code generation. The code generator also raises an error if it meets any node without a registered generator, so new node types cannot be accidentally silenced.

### 5. AST Nodes

Implemented in [`src/ast_nodes.py`](src/ast_nodes.py).

The current AST model separates:

- expressions: literals, variable access, binary operations, calls, member access
- statements: variable declarations, assignment, and print calls

The AST is intentionally small. It is enough for the current language subset but not yet expressive enough for full control flow, scoped functions, classes, or return statements.

### 6. Semantic Analysis

Implemented in [`src/semantic_analyzer.py`](src/semantic_analyzer.py).

Semantic analysis walks the AST before code generation and enforces the current static rules:

- variables must be declared before use
- variables must be initialized before they are read
- variable names cannot be redeclared in the same symbol table
- initializer expression type must exactly match the declared variable type (there are no implicit conversions)
- `+` works on two operands of the same type: `str`, `int` or `num`
- `-`, `*`, `/` and `%` work on two `int`s or two `num`s, and unary `-` on an `int` or `num`
- `==` and `!=` work on two operands of the same type; `<`, `>`, `<=` and `>=` on two `int`s or two `num`s. All comparisons produce a `bool`
- `&&` / `and` and `||` / `or` need two `bool` operands, and `!` / `not` needs one. All produce a `bool`
- `int` and `num` never mix, in expressions, declarations or assignments
- `input(...)` takes at most one argument
- member conversion must be valid according to the UOM conversion table
- scalar types (`int`, `num`, `str`, `char`, `bool`) cannot be called as functions
- `input(...)` returns `str`
- `print(...)` accepts any valid expression

The symbol table is currently a single dictionary mapping variable names to `(type, is_initialized)` tuples:

```python
{
    "<variable_name>": ("<type>", True | False)
}
```

There is no nested scope, function scope, class scope, import scope, or module boundary yet.

### 7. Code Generation

Implemented in [`src/code_generator.py`](src/code_generator.py).

The code generator walks the semantically valid AST and emits Python source text.

Current generation examples:

Mapple:

```mapple
let str name = "Mapple";
print("Hello " + name.str);
```

Python:

```python
name = "Mapple"
print(("Hello " + str(name)))
```

Generation is intentionally direct. There is no bytecode, VM, optimizer, linker, package system, or standalone executable output.

### 8. Output And Execution

`mppl run` compiles the file to check it, then starts a child process:

```python
subprocess.Popen([sys.executable, "<path to main.py>", "--child", file_path])
```

`--child` is an internal flag. The child compiles the file again and runs the generated Python in memory:

```python
exec(compile(python_code, "<generated>", "exec"), {"__name__": "__main__"})
```

No file is written. The parent records the child's process id with [`src/process_control.py`](src/process_control.py), waits for it, and removes the record when it exits. `pause`, `resume` and `stop` look that record up by file path.

Runtime failures in the generated code are caught in the child and reported as `--- [MPPL] Execution failed: <ErrorType>: <message> ---`, with no Python traceback. The child exits with `1` in that case.

## Current Examples

### Hello World

[`examples/hello_world.mp`](examples/hello_world.mp):

```mapple
print("Hello World");
```

### Version Example

[`examples/hello_mapple.mp`](examples/hello_mapple.mp):

```mapple
let str name = "Mapple";
let str version = "v0.1.8";

print("Current " + name.str + " version is " + version.str);
```

### Input And Conversion Example

[`examples/test_file.mp`](examples/test_file.mp):

```mapple
let str name = input("Enter your name: ").str;

let str surname = input("Enter your surname: ").str;

let int age = input("Enter your age: ").int;

let num weight = input("Enter your weight: ").num;

print("Hello " + name.str + " " + surname);
print("You are " + age.str + " years old.");
print("You weigh " + weight.str + " kgs");
```

Generated Python in `--show-python` mode:

```python
name = str(input("Enter your name: "))
surname = str(input("Enter your surname: "))
age = int(input("Enter your age: "))
weight = float(input("Enter your weight: "))
print(("Hello " + (str(name) + (" " + surname))))
print(("You are " + (str(age) + " years old.")))
print(("You weigh " + (str(weight) + " kgs")))
```

## Error Handling

Compiler errors are currently caught by a broad exception handler in `main.py`:

```text
COMPILER ERROR: <message>
```

The lexer records line and column metadata, and parser errors include token values in some cases, but diagnostics are not yet consistently source-span based.

Examples of current errors:

- syntax errors from unexpected tokens
- semantic errors for undeclared variables
- semantic errors for duplicate declarations
- type mismatch errors
- unsupported member conversion errors
- Python runtime errors from generated code

Runtime errors from generated Python are not wrapped in a Mapple-specific diagnostic system.

## Limitations And Known Gaps

### Language Surface

- No `if` statements.
- No `else` statements.
- No `while` loops.
- No `for` loops.
- No arrays or lists.
- No dictionaries or maps.
- No imports or modules.
- No package system.
- No user-defined operators.
- No ordering comparisons for strings, chars or bools.
- No unary operators other than `-`.
- No string interpolation.
- No multiline strings.
- No block comments.

### Variables And Assignment

- Declaration with initialization works.
- Assignment parsing produces a real `AssignmentNode` (not a placeholder).
- Declaration-before-assignment is enforced: assigning to an undeclared name is a semantic error.
- Assignment type compatibility is enforced: the right-hand side must match the declared type.
- Assignment code generation emits a Python assignment statement.
- Uninitialized variables (`let int x;`) generate `None` in Python. Reading one before its first assignment is a semantic error. Assigning to it marks it as initialized and allows subsequent reads.
- Chained assignment (`a = b = 5`) is rejected by the parser.
- The left-hand side of an assignment must be a plain variable name; using a literal or expression on the left is a syntax error.
- There is no runtime type enforcement after code generation.

### Functions

- `func` is tokenized and partially parsed.
- Function parameters are not implemented.
- Function calls are only meaningfully implemented for built-in `input`.
- A user-defined function is never registered, so calling it (`f();`) fails with "used before declaration".
- A `func` definition is parsed and then rejected with `Not Implemented: Functions ('func') are not supported yet.` Its body is not checked.
- `return` is tokenized but not parsed or generated (`return 5;` is a syntax error).
- Parsed functions are placeholder strings, not real AST nodes.
- Function bodies are not emitted as Python functions.
- There is no function scope.

### Classes

- `class`, `::`, and `;;` are tokenized.
- Class blocks are partially parsed.
- Parsed classes are placeholder strings, not real AST nodes.
- Class bodies are not semantically modeled.
- Class definitions are not emitted as Python classes. A `class` block is parsed and then rejected with `Not Implemented: Classes ('class') are not supported yet.`
- There is no object construction, field access, method dispatch, inheritance, or visibility model.

### Arithmetic

- `+ - * / %`, unary `-`, parentheses and precedence are implemented end to end.
- `++` is emitted by the lexer but not parsed, and `--` is not lexed as one token.
- Division by zero is only caught when the program runs (and `num / 0.0` is an error rather than infinity, unlike Java).
- `if` / `else` / `while` do not exist yet, so comparisons and logical expressions cannot control anything.
- `,` only separates call arguments. Only `input` can be called, and it takes at most one.

### Type System

- The current type system is intentionally simple and global.
- Only `int`, `num`, `str` and `bool` are usable declaration types.
- `char` literals can be used in expressions such as `print('x');`, but `char` is not a valid declaration type keyword, and a `char` cannot be assigned to a `str` variable or added to a `str`.
- `bool` can be declared and has `true` / `false` literals, but it can be stored, printed, converted with `.str`, compared with `==` / `!=` and combined with `&&` / `||` / `!` (or `and` / `or` / `not`). It cannot be used as a condition yet.
- There are no implicit conversions of any kind, including `int` into `num`.
- There is no inference.
- There are no nullable rules.
- There are no generics.
- There are no user-defined types.
- There is no separate compile-time representation for functions or classes.

### Conversion Model

- `.int`, `.num` and `.str` generate Python casts, `.bool` calls a helper, and `.char` and same-type conversions generate nothing.
- Conversions that are not in the allowed table are caught at semantic analysis with a clear error before code generation.
- Allowed conversions that fail on the actual value (for example `"abc".int`) fail at Python runtime with Python's own error, not a Mapple-specific one.

### Lexer And Parser Robustness

- Strings have no Mapple-level escape handling. The raw text is copied into the Python output, so Python escapes apply, and a `"` cannot be written inside a string.
- Unknown characters (`@`, `#`, a single `&` or `|`, a leading `_`, and so on) raise a lexer error with line and column.
- Identifiers must start with a letter. Underscores are allowed after the first character.
- Lexer errors for unterminated strings, bad char literals and malformed numbers report a line number but not a column. Token columns for string literals are inaccurate.
- Most parser errors name the token type and value but give no line or column.
- Error recovery is not implemented. The compiler stops at the first raised exception.
- Several parser docstrings contain stale citation markers.

### Code Generation

- Code generation targets Python source only.
- There is no standalone binary output.
- There is no source map from generated Python back to Mapple lines.
- Placeholder parser outputs for classes and functions are ignored (they are plain Python strings, not real AST nodes).
- Unknown AST node types cause a `Code Generation Error` rather than being silently ignored.
- Generated Python is never written to disk in normal mode. Use `--show-python` to see it.
- The generated program is a normal Python process with your user's permissions. It is not sandboxed.
- `pause`, `resume` and `stop` find the program through a record of its process id. If the `run` terminal is force-killed, a stale record can be left behind until the next `mppl` command notices the process has gone. Process ids can be reused by the operating system, so a stale record is a small risk of `stop` hitting an unrelated process.

### CLI And Installation

- The CLI catches all exceptions and prints only the exception message.
- `install.bat` modifies user PATH with `setx`, which may duplicate entries or hit Windows PATH length behavior.
- The macOS setup script is noted in project docs as needing fixes.
- The Unix launcher uses `#!/bin/zsh`, so systems without `zsh` should invoke the compiler with `python3 src/main.py` or adjust the shebang.

### Testing

- `python tests/run_tests.py` compiles every `.mp` file in `examples/`, `tests/errors/` and `tests/pressure/` and compares the result (the generated Python, or the error message) with the recorded results in `tests/expected.json`. It exits with 1 if anything differs.
- After an intentional compiler change, run `python tests/run_tests.py --update`, then read the diff of `tests/expected.json` before committing. Use `-k <text>` to run only matching tests.
- The runner checks compilation only. It does not execute programs, so runtime behavior and `input()` are not covered.
- Every file in `examples/` must compile and every file in `tests/errors/` must fail, independent of the recorded results.
- `examples/` holds 13 happy-path programs. `tests/errors/` holds 10 programs that must fail (type errors, lexer errors, parser errors). `tests/pressure/` holds the pressure suite.
- There are no unit tests for lexer, parser, semantic analyzer, code generator, or CLI in isolation.
- There is no CI configuration.

## Development Notes

### Smoke tests (should all compile and run)

```powershell
python src\main.py --version
python src\main.py run examples\hello_world.mp --show-python
python src\main.py run examples\hello_mapple.mp --show-python
python src\main.py run examples\arithmetic.mp --show-python
python src\main.py run examples\booleans.mp --show-python
python src\main.py run examples\logic.mp --show-python
python src\main.py run examples\assignment_basic.mp --show-python
python src\main.py run examples\assignment_expr_rhs.mp --show-python
python src\main.py run examples\assignment_str_reassign.mp --show-python
python src\main.py run examples\assignment_num_reassign.mp --show-python
python src\main.py run examples\assignment_multiple.mp --show-python
python src\main.py run examples\assignment_uom_rhs.mp --show-python
python src\main.py run examples\assignment_uninit.mp --show-python
```

### Error tests (should all produce a COMPILER ERROR)

```powershell
python src\main.py run tests\errors\assignment_type_error.mp
python src\main.py run tests\errors\assignment_type_error_num_to_int.mp
python src\main.py run tests\errors\assignment_type_error_int_to_str.mp
python src\main.py run tests\errors\assignment_undeclared.mp
python src\main.py run tests\errors\assignment_chain_error.mp
python src\main.py run tests\errors\assignment_invalid_target.mp
python src\main.py run tests\errors\parser_error_bad_type.mp
python src\main.py run tests\errors\lexer_error_unterminated_string.mp
python src\main.py run tests\errors\lexer_error_bad_number.mp
python src\main.py run tests\errors\lexer_error_unknown_char.mp
```

Running without `--show-python` compiles and runs the program. No files are created:

```powershell
python src\main.py run examples\hello_world.mp
```

## Development Phases

The next focused work is organized into six implementation phases. This section should be updated whenever a phase is completed so the README continues to reflect the real compiler status.

Status legend:

- `Current` means this is the active focus.
- `Planned` means work has not started or is not complete enough to document as supported.
- `Complete` means the feature works end to end through lexing, parsing, semantic analysis, code generation, examples, and tests or repeatable manual verification.

### Phase 1: Assignment

Status: `Complete`

Goal: make reassignment work as a first-class language feature end-to-end.

Implemented:

- The parser produces real `AssignmentNode` objects (not placeholder strings).
- The semantic analyzer enforces declaration-before-assignment.
- The semantic analyzer enforces assignment type compatibility.
- The code generator emits Python assignment statements.
- The lexer, parser, semantic analyzer, and code generator are all stricter (see [Stricter Validation](#stricter-validation) below).

#### Happy Path Examples

| File | What it tests | Expected output |
|---|---|---|
| [`assignment_basic.mp`](examples/assignment_basic.mp) | Reassign an int variable to a literal | `25` |
| [`assignment_expr_rhs.mp`](examples/assignment_expr_rhs.mp) | RHS uses the variable in an expression | `21` |
| [`assignment_str_reassign.mp`](examples/assignment_str_reassign.mp) | Reassign a str variable | `world` |
| [`assignment_num_reassign.mp`](examples/assignment_num_reassign.mp) | Reassign a num variable | `9.81` |
| [`assignment_multiple.mp`](examples/assignment_multiple.mp) | Multiple variables each reassigned | `10` then `hello` |
| [`assignment_uom_rhs.mp`](examples/assignment_uom_rhs.mp) | UOM type conversion result on RHS | `20` |
| [`assignment_uninit.mp`](examples/assignment_uninit.mp) | Assign to a variable declared without initializer | `99` |

Run a happy-path example:

```powershell
python src\main.py run examples\assignment_basic.mp --show-python
```

Expected generated Python:

```python
age = 20
age = 25
print(str(age))
```

#### Error Examples

Each of these must produce a compiler error — not silently compile or produce wrong output.

**Semantic errors (type and declaration)**

| File | What it tests | Expected error |
|---|---|---|
| [`assignment_type_error.mp`](tests/errors/assignment_type_error.mp) | Assign str to int variable | Type Mismatch |
| [`assignment_type_error_num_to_int.mp`](tests/errors/assignment_type_error_num_to_int.mp) | Assign num literal to int variable | Type Mismatch |
| [`assignment_type_error_int_to_str.mp`](tests/errors/assignment_type_error_int_to_str.mp) | Assign int literal to str variable | Type Mismatch |
| [`assignment_undeclared.mp`](tests/errors/assignment_undeclared.mp) | Assign to a name that was never declared | Semantic Error |

**Syntax errors (parser)**

| File | What it tests | Expected error |
|---|---|---|
| [`assignment_chain_error.mp`](tests/errors/assignment_chain_error.mp) | Chained assignment `a = b = 5` | Syntax Error |
| [`assignment_invalid_target.mp`](tests/errors/assignment_invalid_target.mp) | Literal on left-hand side `5 = 20` | Syntax Error |
| [`parser_error_bad_type.mp`](tests/errors/parser_error_bad_type.mp) | Invalid type keyword `let foo x = 5` | Syntax Error |

**Lexer errors**

| File | What it tests | Expected error |
|---|---|---|
| [`lexer_error_unterminated_string.mp`](tests/errors/lexer_error_unterminated_string.mp) | String missing closing `"` | Lexer Error |
| [`lexer_error_bad_number.mp`](tests/errors/lexer_error_bad_number.mp) | Number with two decimal points `1.2.3` | Lexer Error |
| [`lexer_error_unknown_char.mp`](tests/errors/lexer_error_unknown_char.mp) | Unrecognized character `@` | Lexer Error |

#### Stricter Validation

As part of Phase 1 completion, the compiler now enforces stricter rules at every stage:

**Lexer**

- Unterminated string literals raise a dedicated lexer error with the line number.
- Unterminated or multi-character char literals raise a dedicated lexer error.
- Numeric literals with more than one decimal point (e.g. `1.2.3`) raise a dedicated lexer error.
- Any unrecognized character (e.g. `@`, `#`) raises a lexer error with line and column instead of being silently skipped.

**Parser**

- `let` declarations require an explicit type keyword (`int`, `num`, `str` or `bool`). Any other token after `let` raises a syntax error with the line number.

**Semantic Analyzer**

- When a type-mismatch assignment is rejected, the error message includes the expected type and a hint to use the appropriate UOM conversion (e.g. `.int`).
- Binary operations guard against operands whose type could not be resolved, producing a clear error rather than a confusing `None` comparison.
- Literal nodes with unrecognized token types raise an explicit semantic error instead of returning `None` silently.

**Code Generator**

- AST node types without a registered generator raise a `Code Generation Error` instead of being silently skipped. This makes it impossible for a new AST node to be added without also adding its generator.

### Phase 2: Control Flow

Status: `Current`

Goal: add decision-making and loops.

Expected scope:

- `if`
- `else`
- likely `while` before `for`
- block parsing rules

Already done: the `bool` type, `true` / `false`, the comparison operators `== != < > <= >=`, and the logical operators `&&` / `and`, `||` / `or`, `!` / `not`.
Current state:

- No control-flow keywords are implemented.
- `bool`, `true` / `false`, the six comparison operators and the logical operators work, but nothing consumes a `bool` as a condition yet.

Completion criteria:

- Define exact syntax for control-flow blocks.
- Implement lexer tokens for required keywords and operators.
- Add AST nodes for conditionals and loops.
- Add semantic checks for boolean conditions.
- Generate valid Python control-flow code with correct indentation.
- Add examples and verification coverage.
- Update this README when control flow is supported.

### Phase 3: Arrays

Status: `Planned`

Goal: add ordered collections.

Expected scope:

- array literal syntax
- typed array declarations
- indexing
- assignment to array elements
- length or count access
- possibly append/remove operations later

Current state:

- No array/list tokenization, parsing, semantic model, or code generation exists.
- There is no generic type syntax yet.

Completion criteria:

- Decide array type syntax.
- Implement array literals and index access.
- Enforce element type consistency.
- Generate Python list-backed output.
- Add examples for declaration, read, write, and invalid type usage.
- Update this README when arrays are supported.

### Phase 4: Functions

Status: `Planned`

Goal: implement user-defined functions end to end.

Current state:

- `func` and `return` are tokenized.
- Function syntax is partially parsed.
- Parameters are skipped.
- Function declarations currently become string placeholders instead of real AST nodes.
- Function code is not generated.
- There is no function scope.
- Function calls are only meaningfully implemented for built-in `input`.

Completion criteria:

- Add real function declaration, parameter, call, and return AST nodes.
- Implement parameter parsing with types.
- Add function symbol table entries.
- Add scoped local variables.
- Validate argument count and argument types.
- Validate return type behavior.
- Generate Python `def` functions.
- Add examples and verification coverage.
- Update this README when functions are supported.

### Phase 5: Modules

Status: `Planned`

Goal: split Mapple programs across files.

Expected scope:

- module/import syntax
- source file resolution
- symbol visibility rules
- duplicate module handling
- generated Python organization

Current state:

- The compiler reads exactly one input source file.
- There is no import syntax.
- There is no module namespace model.
- There is no package or dependency resolution system.

Completion criteria:

- Define module syntax and lookup rules.
- Load multiple `.mp` files safely.
- Prevent circular import failures or report them clearly.
- Add module-level symbol tables.
- Generate executable Python for multi-file programs.
- Add examples covering imports and module boundaries.
- Update this README when modules are supported.

### Phase 6: Classes

Status: `Planned`

Goal: implement user-defined classes after functions and modules are stable.

Current state:

- `class`, `::`, and `;;` are tokenized.
- Class blocks are partially parsed.
- Class declarations currently become string placeholders instead of real AST nodes.
- Class bodies are not semantically modeled.
- No Python class output is generated.

Completion criteria:

- Add real class, field, method, constructor, and member access AST nodes.
- Define object construction syntax.
- Add class symbol tables and instance member lookup.
- Validate field and method access.
- Generate Python classes.
- Add examples and verification coverage.
- Update this README when classes are supported.

### Supporting Work Across All Phases

These items support the six focused phases and should be handled when they become necessary for the active phase:

1. Add unit tests for the lexer, parser, semantic analyzer, generator and CLI in isolation. (End-to-end compile tests exist in `tests/run_tests.py`.)
2. Replace placeholder parser outputs with real AST nodes.
3. Add proper source diagnostics with line and column reporting throughout all compiler phases.
4. ~~Fix conversion table direction~~ — done (BUG-07). Add tests for every allowed and rejected conversion.
5. ~~Decide whether semicolons are mandatory~~ — done (BUG-15). Semicolons are now mandatory on every statement.
6. ~~Implement operator precedence~~ — done. Expressions now have precedence, left associativity and parentheses.
7. Harden install scripts to avoid PATH duplication and shell-specific assumptions.

## Project Status

Mapple v0.1.8 is best understood as a working educational compiler prototype for a small strict subset:

- variable declarations and reassignment
- string, integer, decimal and char literals
- print
- input
- explicit conversion (`.int`, `.num`, `.str`, `.bool`) and no implicit conversion
- `bool`, `true` / `false`, comparisons (`== != < > <= >=`) and logical operators (`&&` `||` `!` or `and` `or` `not`)
- arithmetic with `+ - * / %`, unary minus, parentheses and precedence
- declaration-before-use and initialization checking
- basic Python transpilation and execution

It is not yet a complete general-purpose language. The compiler pipeline is in place, which gives the project a solid base for incremental language work, but many syntax forms exposed by the token set and documentation still need real AST, semantic, and code generation support.
