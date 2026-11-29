from tokens import TokenType
from ast_nodes import *

# Python's // and % round toward negative infinity. Mapple follows Java: integer division truncates
# toward zero and the remainder takes the sign of the left operand. These helpers are only added to
# the generated program when it uses the matching operator.
_HELPERS = {
    "_mp_idiv": '''def _mp_idiv(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q''',
    "_mp_imod": '''def _mp_imod(a, b):
    return a - b * _mp_idiv(a, b)''',
    "_mp_fmod": '''def _mp_fmod(a, b):
    if b == 0:
        raise ZeroDivisionError("float modulo by zero")
    return math.fmod(a, b)''',
}
_HELPERS["_mp_to_bool"] = '''def _mp_to_bool(s):
    if s == "true":
        return True
    if s == "false":
        return False
    raise ValueError("cannot convert " + repr(s) + " to bool (expected true or false)")'''
_HELPER_ORDER = ["_mp_idiv", "_mp_imod", "_mp_fmod", "_mp_to_bool"]
_HELPER_DEPENDENCIES = {"_mp_imod": ["_mp_idiv"], "_mp_fmod": ["_math"]}


class CodeGenerator:
    def __init__(self):
        self.output = []
        self.helpers = set()

    def generate(self, ast):
        """Main entry point to turn the AST into Python code string."""
        for node in ast:
            line = self.visit(node)
            if line:
                self.output.append(line)
        return "\n".join(self._prelude() + self.output)

    def _prelude(self):
        needed = set(self.helpers)
        for name in self.helpers:
            needed.update(_HELPER_DEPENDENCIES.get(name, []))
        lines = []
        if "_math" in needed:
            lines.append("import math")
        lines.extend(_HELPERS[name] for name in _HELPER_ORDER if name in needed)
        return lines

    def visit(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        # Placeholder strings returned by the parser for unimplemented constructs (class, func)
        # are intentionally skipped until those AST nodes are fully implemented.
        if isinstance(node, str):
            return ""
        raise Exception(
            f"Code Generation Error: No generator implemented for node type "
            f"'{type(node).__name__}'. This is an internal compiler error."
        )

    # --- Generation Methods ---

    def visit_VarDeclNode(self, node):
        # Mapple: let int x = 5; -> Python: x = 5
        val = self.visit(node.initializer) if node.initializer else "None"
        return f"{node.name} = {val}"

    def visit_AssignmentNode(self, node):
        value = self.visit(node.value)
        return f"{node.name} = {value}"

    def visit_LiteralNode(self, node):
        # Emit source-shaped Python literals based on the original token type.
        if node.token.type == TokenType.STR_LIT:
            return f'"{node.value}"'
        if node.token.type == TokenType.CHAR_LIT:
            return f"'{node.value}'"
        if node.token.type == TokenType.BOOL_LIT:
            return "True" if node.value == "true" else "False"
        return str(node.value)

    def visit_VarAccessNode(self, node):
        return node.name

    def visit_BinaryOpNode(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        op = node.op.value
        if node.op.type == TokenType.AND:
            op = "and"
        elif node.op.type == TokenType.OR:
            op = "or"
        if node.op.type == TokenType.DIV and node.result_type == "int":
            self.helpers.add("_mp_idiv")
            return f"_mp_idiv({left}, {right})"
        if node.op.type == TokenType.MOD:
            helper = "_mp_imod" if node.result_type == "int" else "_mp_fmod"
            self.helpers.add(helper)
            return f"{helper}({left}, {right})"
        return f"({left} {op} {right})"

    def visit_UnaryOpNode(self, node):
        if node.op.type == TokenType.NOT:
            return f"(not {self.visit(node.operand)})"
        return f"({node.op.value}{self.visit(node.operand)})"

    def visit_PrintNode(self, node):
        expr = self.visit(node.expression)
        if node.expr_type == "bool":
            expr = self._bool_text(expr)
        return f"print({expr})"

    def visit_CallNode(self, node):
        # For v0.1: handle input()
        if isinstance(node.callee, VarAccessNode) and node.callee.name == "input":
            prompt = self.visit(node.arguments[0]) if node.arguments else '""'
            return f"input({prompt})"
        return f"{self.visit(node.callee)}()"

    def _bool_text(self, code):
        # Mapple writes booleans as true/false, Python as True/False.
        return f'("true" if {code} else "false")'

    def visit_MemberAccessNode(self, node):
        """Crucial: Turns Mapple .int/.num/.str into Python wrappers."""
        obj_code = self.visit(node.obj)
        method = node.member

        if method == node.obj_type:
            return obj_code  # converting a type to itself does nothing
        if method == "str" and node.obj_type == "bool":
            return self._bool_text(obj_code)
        if method == "bool":
            self.helpers.add("_mp_to_bool")
            return f"_mp_to_bool({obj_code})"
        if method == "int":
            return f"int({obj_code})"
        if method == "num":
            return f"float({obj_code})"
        if method == "str":
            return f"str({obj_code})"

        return obj_code
