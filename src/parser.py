from tokens import TokenType
from ast_nodes import *

_VALID_TYPE_TOKENS = {TokenType.INT_TYPE, TokenType.NUM_TYPE, TokenType.STR_TYPE, TokenType.BOOL_TYPE}
_COMPARISON_TOKENS = (TokenType.EQ, TokenType.NEQ, TokenType.LT, TokenType.GT, TokenType.LTE, TokenType.GTE)

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos]

    def advance(self):
        token = self.peek()
        self.pos += 1
        return token

    def eat(self, expected_type):
        token = self.peek()
        if token.type == expected_type:
            return self.advance()
        raise Exception(f"Syntax Error: Expected {expected_type}, got {token.type} at token '{token.value}'")

    def parse(self):
        """Entry point for parsing the file."""
        statements = []
        while self.peek().type != TokenType.EOF:
            statements.append(self.parse_statement())
        return statements

    def parse_statement(self):
        """Dispatches to specific parsing rules based on keywords."""
        token = self.peek()
        if token.type == TokenType.CLASS:
            return self.parse_class()
        elif token.type == TokenType.FUNC:
            return self.parse_function()
        elif token.type == TokenType.LET:
            return self.parse_declaration()
        elif token.type == TokenType.PRINT:
            return self.parse_print()
        else:
            # Handle plain assignments like 'age = 20;' or expressions [cite: 59, 60]
            expr = self.parse_expression()
            self.eat(TokenType.STMT_END)
            return expr

    def parse_class(self):
        """Parses 'class Name:: ... ;;'[cite: 10, 13, 53]."""
        self.eat(TokenType.CLASS)
        name = self.eat(TokenType.ID).value
        self.eat(TokenType.D_COLON)
        
        body = []
        while self.peek().type != TokenType.CLASS_END and self.peek().type != TokenType.EOF:
            body.append(self.parse_statement())
            
        self.eat(TokenType.CLASS_END)
        return f"ClassNode({name}, Body: {body})" # Placeholder for ClassNode

    def parse_function(self):
        """Parses 'func Name(params): ... ;'."""
        self.eat(TokenType.FUNC)
        name = self.eat(TokenType.ID).value
        self.eat(TokenType.LPAREN)
        # For v0.1, we skip complex parameter parsing
        self.eat(TokenType.RPAREN)
        self.eat(TokenType.COLON)
        
        body = []
        while self.peek().type != TokenType.STMT_END and self.peek().type != TokenType.EOF:
            body.append(self.parse_statement())
            
        self.eat(TokenType.STMT_END)
        return f"FuncNode({name}, Body: {body})" # Placeholder for FuncNode

    def parse_declaration(self):
        """let <type> <name> = <value>;"""
        self.eat(TokenType.LET)
        type_token = self.peek()
        if type_token.type not in _VALID_TYPE_TOKENS:
            raise Exception(
                f"Syntax Error at line {type_token.line}: "
                f"Expected a type keyword (int, num, str, bool) after 'let', "
                f"got '{type_token.value}'."
            )
        var_type_token = self.advance()
        name = self.eat(TokenType.ID).value
        
        initializer = None
        if self.peek().type == TokenType.ASSIGN:
            self.eat(TokenType.ASSIGN)
            initializer = self.parse_expression()

        self.eat(TokenType.STMT_END)
        return VarDeclNode(var_type_token.value, name, initializer)

    def parse_print(self):
        """print(expr);[cite: 26, 41]."""
        self.eat(TokenType.PRINT)
        self.eat(TokenType.LPAREN)
        expr = self.parse_expression()
        self.eat(TokenType.RPAREN)
        self.eat(TokenType.STMT_END)
        return PrintNode(expr)

    def parse_expression(self):
        """expression := logical_or ('=' expression)?"""
        left = self.parse_logical_or()

        if self.peek().type == TokenType.ASSIGN:
            self.eat(TokenType.ASSIGN)
            right = self.parse_expression()
            if isinstance(left, BinaryOpNode):
                raise Exception(
                    "Syntax Error: Assignment '=' is not allowed inside an arithmetic, comparison or logical expression. "
                    "Move the assignment to its own statement."
                )
            if not isinstance(left, VarAccessNode):
                raise Exception(
                    f"Syntax Error: Invalid assignment target '{left}'. "
                    "The left side of an assignment must be a variable name."
                )
            if isinstance(right, AssignmentNode):
                raise Exception("Syntax Error: Chained assignment is not supported.")
            return AssignmentNode(left.name, right)

        return left

    def parse_logical_or(self):
        """logical_or := logical_and (('||' | 'or') logical_and)*   (left-associative)"""
        left = self.parse_logical_and()
        while self.peek().type == TokenType.OR:
            op = self.advance()
            right = self.parse_logical_and()
            left = BinaryOpNode(left, op, right)
        return left

    def parse_logical_and(self):
        """logical_and := comparison (('&&' | 'and') comparison)*   (left-associative)"""
        left = self.parse_comparison()
        while self.peek().type == TokenType.AND:
            op = self.advance()
            right = self.parse_comparison()
            left = BinaryOpNode(left, op, right)
        return left

    def parse_comparison(self):
        """comparison := additive (('==' | '!=' | '<' | '>' | '<=' | '>=') additive)*   (left-associative)"""
        left = self.parse_additive()
        while self.peek().type in _COMPARISON_TOKENS:
            op = self.advance()
            right = self.parse_additive()
            left = BinaryOpNode(left, op, right)
        return left

    def parse_additive(self):
        """additive := term (('+' | '-') term)*   (left-associative)"""
        left = self.parse_term()
        while self.peek().type in (TokenType.PLUS, TokenType.MINUS):
            op = self.advance()
            right = self.parse_term()
            left = BinaryOpNode(left, op, right)
        return left

    def parse_term(self):
        """term := unary (('*' | '/' | '%') unary)*   (left-associative)"""
        left = self.parse_unary()
        while self.peek().type in (TokenType.MUL, TokenType.DIV, TokenType.MOD):
            op = self.advance()
            right = self.parse_unary()
            left = BinaryOpNode(left, op, right)
        return left

    def parse_unary(self):
        """unary := ('-' | '!' | 'not') unary | postfix"""
        if self.peek().type in (TokenType.MINUS, TokenType.NOT):
            op = self.advance()
            return UnaryOpNode(op, self.parse_unary())
        return self.parse_postfix()

    def parse_postfix(self):
        """postfix := primary ('.' ID)*   -- UOM conversions such as age.str"""
        node = self.parse_primary()
        while self.peek().type == TokenType.DOT:
            self.eat(TokenType.DOT)
            member = self.eat(TokenType.ID).value
            node = MemberAccessNode(node, member)
        return node

    def parse_primary(self):
        """Parses base units: literals, names, calls and parenthesized expressions."""
        token = self.peek()

        if token.type in [TokenType.INT_LIT, TokenType.STR_LIT, TokenType.NUM_LIT, TokenType.CHAR_LIT, TokenType.BOOL_LIT]:
            return LiteralNode(self.advance())

        if token.type == TokenType.LPAREN:
            self.eat(TokenType.LPAREN)
            expr = self.parse_logical_or()
            self.eat(TokenType.RPAREN)
            return expr

        if token.type in [TokenType.ID, TokenType.INPUT, TokenType.INT_TYPE, TokenType.STR_TYPE]:
            name_node = VarAccessNode(self.advance())

            # Function/method call: name(arg, arg, ...)
            if self.peek().type == TokenType.LPAREN:
                self.eat(TokenType.LPAREN)
                args = []
                if self.peek().type != TokenType.RPAREN:
                    args.append(self.parse_expression())
                    while self.peek().type == TokenType.COMMA:
                        self.eat(TokenType.COMMA)
                        args.append(self.parse_expression())
                self.eat(TokenType.RPAREN)
                return CallNode(name_node, args)

            return name_node

        raise Exception(f"Unexpected token in expression: {token}")
