# Spec vs. Implementation (v0.1.8)

`MPPL_Spec.docx` is the design document (v0.1 identity spec plus the v0.4 formal spec and compiler-theory notes). It describes the language the project is aiming for. This file lists where the compiler currently differs, so the two can be read together. The `.docx` itself has not been edited.

## Implemented as specified

- `let <type> name [= value];` with a mandatory type and mandatory `;`
- Declaration before use; strict typing
- `print(...)` and `input(...)` with a `.<type>` suffix to convert the result
- `//` single-line comments
- Dot-style conversions (`.str`, `.int`, `.num`)
- No implicit conversion: `int + num` and `let num x = 5;` are errors; convert explicitly (`a.num + b`)
- Arithmetic `+ - * / %` on matching types, with `str + int` rejected
- Operator precedence, left associativity and parentheses in expressions
- `let bool x = true;`, `true` / `false` literals and comparison operators
- Negative numbers, through unary minus
- Greedy `;` / `;;` and `:` / `::` scanning

## Differs from the spec

| Topic | Spec | Compiler |
|---|---|---|
| Execution model | Compiled, with machine code or bytecode still undecided | Transpiles to Python 3 and runs it with the same interpreter |
| Types | `int`, `num`, `str`, `char`, `bool` | `int`, `num`, `str`, `bool` can be declared. `char` literals exist but `let char c = 'a';` is rejected |
| Operators | `+ - * / % ++ --` and `< > == <= >=` | `+ - * / %` and all five comparisons work, plus `!=` from the control-flow preview. `++` lexes but does not parse and `--` is not supported. Ordering (`< > <= >=`) is limited to `int` and `num` |
| Logical operators | Not defined in the spec | Added: `&&` / `and`, `\|\|` / `or`, `!` / `not`. Symbols and words are interchangeable. Java precedence, short-circuit, `bool` operands only |
| `bool` text | Shown as `true` / `false` in the examples | Printed and converted with `.str` as `true` / `false`. `.bool` on text accepts only `"true"` and `"false"` |
| `int / int`, `%` | Not specified | Java semantics: `int / int` truncates toward zero (`-7 / 2` is `-3`) and `%` takes the sign of the left operand (`-7 % 3` is `-1`) |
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
