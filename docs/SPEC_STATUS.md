# Spec vs. Implementation (v0.2.0)

`MPPL_Spec.docx` is the design document (v0.1 identity spec plus the v0.4 formal spec and compiler-theory notes). It describes the language the project is aiming for. This file lists where the compiler currently differs, so the two can be read together. The `.docx` itself has not been edited.

## Implemented as specified

- `let <type> name [= value];` with a mandatory type and mandatory `;`
- Declaration before use; strict typing
- `print(...)` and `input(...)` with a `.<type>` suffix to convert the result
- `//` single-line comments
- Dot-style conversions (`.str`, `.int`, `.num`)
- `+` on matching types, and `str + int` rejected
- Greedy `;` / `;;` and `:` / `::` scanning

## Differs from the spec

| Topic | Spec | Compiler |
|---|---|---|
| Execution model | Compiled, with machine code or bytecode still undecided | Transpiles to Python 3 and runs it with the same interpreter |
| `int + num` | Error unless cast explicitly (`a.num + b`) | Allowed. `int` widens to `num` in declarations, assignments and `+` |
| Types | `int`, `num`, `str`, `char`, `bool` | Only `int`, `num`, `str` can be declared. `char` literals exist; `bool` exists only as the result of `.bool` |
| Literals | `true`, `false`, negative numbers | Not available (`-` is not lexed, no boolean literals) |
| Operators | `+ - * / % ++ --` and `< > == <= >=` | Only `+` works end to end. `/` and `++` lex but do not parse. `-`, `*`, `%`, `--` and all comparisons are not lexed |
| Grouping | Parentheses in expressions | Not parsed (only call and print parentheses) |
| Precedence | Layered grammar (Term / Factor) | None. `+` is right-recursive |
| Comments | `/* ... */` block comments | Not implemented |
| Functions | `func name([let type param]):` ... `;`, inside classes or global | Parsed and discarded. Nothing is generated or checked |
| Classes | `class Name:: ... ;;` | Parsed and discarded. Nothing is generated or checked |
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
