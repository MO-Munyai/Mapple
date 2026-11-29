# Spec vs. Implementation (v0.1.8)

`MPPL_Spec.docx` is the design document (v0.1 identity spec plus the v0.4 formal spec and compiler-theory notes). It describes the language the project is aiming for. This file lists where the compiler currently differs, so the two can be read together. The `.docx` itself has not been edited.

## Implemented as specified

- `let <type> name [= value];` with a mandatory type and mandatory `;`
- Declaration before use; strict typing
- `print(...)` and `input(...)` with a `.<type>` suffix to convert the result
- `//` single-line comments
- Dot-style conversions (`.str`, `.int`, `.num`)
- Arithmetic `+ - * / %` on matching types, with `str + int` rejected and `int + num` rejected
- Operator precedence, left associativity and parentheses in expressions
- Negative numbers, through unary minus
- Greedy `;` / `;;` and `:` / `::` scanning

## Differs from the spec

| Topic | Spec | Compiler |
|---|---|---|
| Execution model | Compiled, with machine code or bytecode still undecided | Transpiles to Python 3 and runs it with the same interpreter |
| Implicit conversion | None in v0.1 (`int + num` is an error unless cast, e.g. `a.num + b`) | Matches inside expressions. Declarations and assignments still widen `int` into `num` (`let num x = 5;`) |
| Types | `int`, `num`, `str`, `char`, `bool` | Only `int`, `num`, `str` can be declared. `char` literals exist; `bool` exists only as the result of `.bool` |
| Literals | `true`, `false` | Not available (no boolean literals) |
| Operators | `+ - * / % ++ --` and `< > == <= >=` | `+ - * / %` work. `++` lexes but does not parse. `--` and all comparisons are not supported |
| `int / int` | Not specified | Integer division (`7 / 2` is `3`), emitted as Python `//` (rounds down) |
| Comments | `/* ... */` block comments | Not implemented |
| Functions | `func name([let type param]):` ... `;`, inside classes or global | Parsed, then rejected with a `Not Implemented` error |
| Classes | `class Name:: ... ;;` | Parsed, then rejected with a `Not Implemented` error |
| `return` | Part of the keyword list | Tokenized only |
| Control flow | `if`, `else`, `while` (v0.2 preview) | Not implemented |
| Conversions on input | Built-in error handling for wrong input types | None. Python raises `ValueError` at runtime |
| `print("Score: " + 100)` | Error | Error (matches) |
| Block-terminating `;` on its own line | Required | Not enforced |
| Garbage collection | Deferred | Handled by Python |

## Extras not in the spec

- `.bool` and `.char` conversions from `str`
- Uninitialized-variable detection (`let int x; print(x);` is an error)
- `--show-python`, `--doctor`, `--version` CLI flags
