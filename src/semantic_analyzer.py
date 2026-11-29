from tokens import TokenType
from ast_nodes import *

_COMPARISON_OPS = (
    TokenType.EQ, TokenType.NEQ, TokenType.LT, TokenType.GT, TokenType.LTE, TokenType.GTE
)


def _article(type_name):
    return "an" if type_name[0] in "aeiou" else "a"

class SymbolTable:
    def __init__(self):
        self.symbols = {}  # name -> (type, is_initialized)

    def define(self, name, symbol_type, initialized=True):
        self.symbols[name] = (symbol_type, initialized)

    def lookup(self, name):
        entry = self.symbols.get(name)
        return entry[0] if entry else None

    def is_initialized(self, name):
        entry = self.symbols.get(name)
        return entry[1] if entry else False

    def mark_initialized(self, name):
        entry = self.symbols.get(name)
        if entry:
            self.symbols[name] = (entry[0], True)

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = SymbolTable()
        # Define valid method conversions for UOM [cite: 74, 75, 84]
        self.valid_methods = {
            "int": ["str", "num"],
            "num": ["str", "int"],
            "str": ["int", "num", "char", "bool"],
            "bool": ["str"]
        }

    def analyze(self, ast):
        for node in ast:
            self.visit(node)

    def visit(self, node):
        """Dispatcher that returns the data type of the visited node."""
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        # The parser returns strings as placeholders for func/class blocks, which are not implemented yet.
        if isinstance(node, str):
            if node.startswith("FuncNode("):
                raise Exception("Not Implemented: Functions ('func') are not supported yet.")
            if node.startswith("ClassNode("):
                raise Exception("Not Implemented: Classes ('class') are not supported yet.")
            raise Exception("Not Implemented: This construct is not supported yet.")
        raise Exception(f"Semantic Error: No visit_{type(node).__name__} method defined.")

    # --- Visit Methods ---

    def visit_VarDeclNode(self, node):
        # 1. Prevent duplicate declarations
        if self.symbol_table.lookup(node.name):
            raise Exception(f"Semantic Error: Variable '{node.name}' is already declared.")
        
        # 2. If there is an initializer (= value), check type consistency [cite: 28, 51]
        if node.initializer:
            init_type = self.visit(node.initializer)
            if init_type != node.var_type:
                raise Exception(
                    f"Type Mismatch: Cannot assign {init_type} to {node.var_type} variable '{node.name}'."
                    + self._conversion_hint(init_type, node.var_type)
                )

        self.symbol_table.define(node.name, node.var_type, initialized=node.initializer is not None)
        return node.var_type

    def visit_LiteralNode(self, node):
        mapping = {
            TokenType.INT_LIT: "int",
            TokenType.STR_LIT: "str",
            TokenType.NUM_LIT: "num",
            TokenType.CHAR_LIT: "char",
            TokenType.BOOL_LIT: "bool"
        }
        result = mapping.get(node.token.type)
        if result is None:
            raise Exception(
                f"Semantic Error: Unrecognized literal token type '{node.token.type}' "
                f"with value '{node.value}'."
            )
        return result

    def visit_VarAccessNode(self, node):
        var_type = self.symbol_table.lookup(node.name)
        if not var_type:
            raise Exception(f"Semantic Error: Variable '{node.name}' used before declaration.")
        if not self.symbol_table.is_initialized(node.name):
            raise Exception(
                f"Semantic Error: Variable '{node.name}' is declared but has no value. "
                f"Assign a value before using it."
            )
        return var_type

    def visit_AssignmentNode(self, node):
        target_type = self.symbol_table.lookup(node.name)
        if not target_type:
            raise Exception(
                f"Semantic Error: Variable '{node.name}' assigned before declaration. "
                f"Declare it first with 'let {'{type}'} {node.name} = ...;'."
            )

        value_type = self.visit(node.value)
        if value_type is None:
            raise Exception(
                f"Semantic Error: The expression assigned to '{node.name}' "
                "has no resolvable type. Check the right-hand side expression."
            )
        if value_type != target_type:
            raise Exception(
                f"Type Mismatch: Cannot assign {value_type} to {target_type} "
                f"variable '{node.name}'." + self._conversion_hint(value_type, target_type)
            )

        self.symbol_table.mark_initialized(node.name)
        return target_type

    def _conversion_hint(self, from_type, to_type):
        hint = f" Use {_article(to_type)} {to_type} expression"
        if to_type in self.valid_methods.get(from_type, []):
            return hint + f", or convert with .{to_type}."
        return hint + "."

    def visit_BinaryOpNode(self, node):
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)
        op = node.op.type
        symbol = node.op.value

        if left_type is None or right_type is None:
            raise Exception(
                f"Semantic Error: Cannot apply operator '{symbol}' — "
                f"one or both operands have no resolvable type "
                f"(left: {left_type}, right: {right_type})."
            )

        if op in (TokenType.AND, TokenType.OR):
            if left_type != "bool" or right_type != "bool":
                raise Exception(
                    f"Semantic Error: Operator '{symbol}' requires two bool operands, "
                    f"got {left_type} and {right_type}."
                )
            node.result_type = "bool"
            return "bool"

        if op in _COMPARISON_OPS:
            return self._check_comparison(node, left_type, right_type)

        # No implicit conversion: both operands must have exactly the same type.
        if op == TokenType.PLUS and left_type == right_type and left_type in ("str", "int", "num"):
            node.result_type = left_type
            return left_type

        if op in (TokenType.MINUS, TokenType.MUL, TokenType.DIV, TokenType.MOD) \
                and left_type == right_type and left_type in ("int", "num"):
            node.result_type = left_type
            return left_type

        if {left_type, right_type} == {"int", "num"}:
            raise Exception(
                f"Semantic Error: Cannot apply '{symbol}' to {left_type} and {right_type}. "
                "Mapple does not convert numbers implicitly. Convert one side first, "
                "for example with .num or .int."
            )

        if op == TokenType.PLUS:
            raise Exception(
                f"Semantic Error: Cannot add {left_type} and {right_type}. "
                "Both sides must be the same type. Use .str to convert first."
            )

        raise Exception(
            f"Semantic Error: Operator '{symbol}' requires matching numeric types "
            f"(int or num), got {left_type} and {right_type}."
        )

    def _check_comparison(self, node, left_type, right_type):
        symbol = node.op.value
        if {left_type, right_type} == {"int", "num"}:
            raise Exception(
                f"Semantic Error: Cannot apply '{symbol}' to {left_type} and {right_type}. "
                "Mapple does not convert numbers implicitly. Convert one side first, "
                "for example with .num or .int."
            )
        if node.op.type in (TokenType.EQ, TokenType.NEQ):
            if left_type != right_type:
                raise Exception(
                    f"Semantic Error: Cannot compare {left_type} with {right_type} using '{symbol}'. "
                    "Both sides must have the same type."
                )
        elif left_type != right_type or left_type not in ("int", "num"):
            raise Exception(
                f"Semantic Error: Operator '{symbol}' requires two int or two num operands, "
                f"got {left_type} and {right_type}."
            )
        node.result_type = "bool"
        return "bool"

    def visit_UnaryOpNode(self, node):
        operand_type = self.visit(node.operand)
        if node.op.type == TokenType.NOT:
            if operand_type != "bool":
                raise Exception(
                    f"Semantic Error: Operator '{node.op.value}' requires a bool operand, "
                    f"got {operand_type}."
                )
            return "bool"
        if operand_type not in ("int", "num"):
            raise Exception(
                f"Semantic Error: Operator '{node.op.value}' requires an int or num operand, "
                f"got {operand_type}."
            )
        return operand_type

    def visit_MemberAccessNode(self, node):
        """Handles UOM calls: age.str or input().int[cite: 74, 75]."""
        obj_type = self.visit(node.obj)
        method = node.member # e.g., 'str', 'int'
        node.obj_type = obj_type  # the code generator needs it to pick the right conversion

        # Rule: Any type can call its own name as a method (no-op) or a valid conversion
        if method == obj_type:
            return obj_type
        
        # Check if the conversion is allowed in our UOM rules [cite: 84]
        if obj_type in self.valid_methods and method in self.valid_methods[obj_type]:
            return method
            
        raise Exception(f"Semantic Error: Type {obj_type} has no method .{method}")

    _SCALAR_TYPES = {"int", "num", "str", "char", "bool"}
    def visit_CallNode(self, node):
        if isinstance(node.callee, VarAccessNode) and node.callee.name == "input":
            if len(node.arguments) > 1:
                raise Exception(
                    f"Semantic Error: input() takes at most one argument (the prompt), "
                    f"got {len(node.arguments)}."
                )
            for argument in node.arguments:
                self.visit(argument)
            return "str"

        callee_type = self.visit(node.callee)
        if callee_type in self._SCALAR_TYPES:
            callee_name = node.callee.name if isinstance(node.callee, VarAccessNode) else repr(node.callee)
            raise Exception(
                f"Semantic Error: '{callee_name}' is of type '{callee_type}' and is not callable. "
                "Only functions can be called."
            )
        return callee_type

    def visit_PrintNode(self, node):
        # print() can take any valid expression [cite: 26, 46]
        node.expr_type = self.visit(node.expression)  # the code generator prints bool as true/false
        return None
