from .Tokenizer import *
class Parser:
    def __init__(self, tokens, text, path):
        self.text, self.path = text, path
        self.tokens = tokens
        self.pos = 0
        self.inslist = []
        self.func = False 
        self.loop = False
    
    def addins(self, ins):
        self.inslist.append(ins)

    def error(self, message):
        token = self.tokens[self.pos]
        raise InterpreterError(message, token[2], token[3], token[4], self.text, self.path)
    
    def peek(self, offset=0):
        if self.pos + offset < len(self.tokens):
            return self.tokens[self.pos + offset]
        return [None, None]

    def eat(self, token_type):
        if self.tokens[self.pos][0] == token_type:
            self.pos += 1
        else:
            self.error(f"Expected {token_type}, found {self.tokens[self.pos][0]}")
    
    def eata(self, token_type):
        if self.tokens[self.pos][0] in token_type:
            self.pos += 1
        else:
            self.error(f"Expected {token_type}, found {self.tokens[self.pos][0]}")
    
    def factor(self):
        token = self.tokens[self.pos]
        if token[0] == T_INT:
            self.eat(T_INT)
            return token[1]
        elif token[0] == T_LBRACKET:
            return self.array()
        elif token[0] == T_STRING:
            self.eat(T_STRING)
            return String(token[1])
        elif (token[0] == T_KEYWORDS) and (token[1] == "not"):
            self.eat(T_KEYWORDS)
            token = [T_LOG_NOT, token[1], token[2], token[3], token[4]]
            return UnaryOp(token, self.factor())
        elif token[0] in (T_BIT_NOT, T_PLUS, T_MINUS):
            self.eat(token[0])
            return UnaryOp(token, self.factor())
        elif token[0] == T_LPAREN:
            self.eat(T_LPAREN)
            node = self.expr()
            if self.tokens[self.pos][0] != T_RPAREN:
                self.error("Mismatched parentheses: Expected ')'")
            self.eat(T_RPAREN)
            return node
        elif token[0] == T_ID:
            node = varcall(self.tokens[self.pos])
            self.eat(T_ID)
            while self.pos < len(self.tokens):
                token = self.tokens[self.pos]

                if token[0] == T_LBRACKET:  # Array indexing: arr[expr][expr]
                    while self.tokens[self.pos][0] == T_LBRACKET:
                        self.eat(T_LBRACKET)
                        index = self.expr()
                        if self.tokens[self.pos][0] != T_RBRACKET:
                            self.error("Mismatched brackets: Expected ']'")
                        self.eat(T_RBRACKET)
                        if self.tokens[self.pos][0] == T_ASSIGN:
                            self.eat(T_ASSIGN)
                            value = self.expr()
                            return ReAssignArrayItem(Index(node, index), value)
                        node = Index(node, index)
                elif token[0] == T_LPAREN:  # Function call: func(param1, param2)
                    while self.tokens[self.pos][0] == T_LPAREN:
                        self.eat(T_LPAREN)
                        args = []
                        if self.tokens[self.pos][0] != T_RPAREN:
                            args.append(self.expr())
                            while self.tokens[self.pos][0] == T_COLON:
                                self.eat(T_COLON)
                                args.append(self.expr())
                        self.eat(T_RPAREN)
                        node = FuncCall(node, args)

                elif token[0] == T_DOTE:  # Member access: obj.member, n().b
                    while self.tokens[self.pos][0] == T_DOTE:
                        self.eat(T_DOTE)
                        if self.tokens[self.pos][0] != T_ID:
                            self.error("Expected identifier after '.'")
                        member = self.tokens[self.pos]
                        self.eat(T_ID)
                        node = MemberAccess(node, member)
                else:
                    break
            return node
        else: 

            self.error(f"bad operand type for unary {token[1]}")
    
    def exponent(self):
        node = self.factor()
        while self.pos < len(self.tokens) and self.tokens[self.pos][0] == T_POW:
            token = self.tokens[self.pos]
            self.eat(T_POW)
            node = BinOp(node, token, self.exponent())
        return node
    
    def term(self):
        node = self.exponent()
        while self.pos < len(self.tokens) and self.tokens[self.pos][0] in (T_MUL, T_DIV, T_FLOORDIV, T_MOD):
            token = self.tokens[self.pos]
            self.eat(token[0])
            node = BinOp(node, token, self.exponent())
        return node
    
    def Addition_subtraction(self):
        node = self.term()
        while self.pos < len(self.tokens) and self.tokens[self.pos][0] in (T_PLUS, T_MINUS):
            token = self.tokens[self.pos]
            self.eat(token[0])
            node = BinOp(node, token, self.term())
        return node
    
    def Bitwise_shift_left_right(self):
        node = self.Addition_subtraction()
        while self.pos < len(self.tokens) and self.tokens[self.pos][0] in (T_SHL, T_SHR):
            token = self.tokens[self.pos]
            self.eat(token[0])
            node = BinOp(node, token, self.Addition_subtraction())
        return node

    def Bitwise_and(self):
        node = self.Bitwise_shift_left_right()
        while self.pos < len(self.tokens) and self.tokens[self.pos][0] == T_BIT_AND:
            token = self.tokens[self.pos]
            self.eat(token[0])
            node = BinOp(node, token, self.Bitwise_shift_left_right())
        return node
        
    def Bitwise_xor(self):
        node = self.Bitwise_and()
        while self.pos < len(self.tokens) and self.tokens[self.pos][0] == T_BIT_XOR:
            token = self.tokens[self.pos]
            self.eat(token[0])
            node = BinOp(node, token, self.Bitwise_and())
        return node
         
    
    def Bitwise_or(self):
        node = self.Bitwise_xor()
        while self.pos < len(self.tokens) and self.tokens[self.pos][0] == T_BIT_OR:
            token = self.tokens[self.pos]
            self.eat(token[0])
            node = BinOp(node, token, self.Bitwise_xor())
        return node

    def comparisons(self):
        node = self.Bitwise_or()
        while self.pos < len(self.tokens) and self.tokens[self.pos][0] in (T_EQ, T_NEQ, T_GT, T_LT, T_GTE, T_LTE):
            token = self.tokens[self.pos]
            self.eat(token[0])
            node = BinOp(node, token, self.Bitwise_or())
        return node
         
    def Logica_and(self):
        node = self.comparisons()
        while self.pos < len(self.tokens) and ((self.tokens[self.pos][0] == T_KEYWORDS) and (self.tokens[self.pos][1] == "and")):
            token = [T_LOG_AND, self.tokens[self.pos][1], self.tokens[self.pos][2], self.tokens[self.pos][3], self.tokens[self.pos][4]]
            self.eat(T_KEYWORDS)
            node = BinOp(node, token, self.comparisons())
        return node

    def expr(self):
        node = self.Logica_and()
        while self.pos < len(self.tokens) and ((self.tokens[self.pos][0] == T_KEYWORDS) and (self.tokens[self.pos][1] == "or")):
            token = [T_LOG_OR, self.tokens[self.pos][1], self.tokens[self.pos][2], self.tokens[self.pos][3], self.tokens[self.pos][4]]
            self.eat(T_KEYWORDS)
            node = BinOp(node, token, self.Logica_and())
        return node
    
    def insSkiper(self):
        self.eat(T_INS_END)
        token = self.tokens[self.pos]
        while token[0] != T_EOF:
            if token[0] == T_INS_END: self.eat(T_INS_END)
            else: break
    
    def array(self):
        array = []
        self.eat(T_LBRACKET)

        while self.tokens[self.pos][0] != T_RBRACKET:
            if self.tokens[self.pos][0] == T_LBRACKET:
                expr = self.array()
            else:
                expr = self.expr()
            array.append(expr)
            if self.tokens[self.pos][0] != T_COLON:
                break
            self.eat(T_COLON)
        self.eat(T_RBRACKET)
        return dec_Array(array)

    def ins(self):
        token = self.tokens[self.pos]
        if token[0] == T_KEYWORDS and token[1] in ("let", "var", "const"):
            ins = self.var_decl() 
        elif (token[0] == T_ID) and (self.peek(1)[0] in (T_COLON, T_ASSIGN)):
            ins = self.ReAssignvar()
        elif token[0] == T_KEYWORDS and token[1] == "while":
            ins = self.WhileLoop()
        elif token[0] == T_KEYWORDS and token[1] == "if":
            ins = self.IfStatement()
        elif token[0] == T_KEYWORDS and token[1] == "fun":
            ins = self.FunctionDecl()
        elif token[0] == T_KEYWORDS and token[1] == "struct":
            ins = self.struct()
        elif (token[0] == T_KEYWORDS and token[1] == "return") and self.func:
            self.eat(T_KEYWORDS)
            if self.tokens[self.pos][0] != T_INS_END:  # If return has an expression
                return_expr = self.expr()
            if self.tokens[self.pos][0] != T_INS_END:
                self.error("Expected ';' after return statement")
            self.eat(T_INS_END)
            ins = return_(return_expr)
        elif (token[0] == T_KEYWORDS and token[1] in ("break", "continue")) and self.loop:
            if token[1] == "break":
                ins = break_(token)
            else: 
                ins = continue_(token)
            self.eat(T_KEYWORDS)
            self.eat(T_INS_END)  # Ensure each statement ends properly
        else: 
            ins = self.expr()
            self.insSkiper()
        return ins

    def pars(self):
        token = self.tokens[self.pos]
        while token[0] != T_EOF:
            if token[0] == T_INS_END: self.insSkiper()
            else: self.addins(self.ins())
            token = self.tokens[self.pos]
    
    def var_decl(self):
        """Handles variable declaration and assignment with let, var, and const."""
        token = self.tokens[self.pos]

        # Check for declaration keywords (let, var, const)
        if token[0] == T_KEYWORDS and token[1] in ("let", "var", "const"):
            decl_type = [token, None]  # Store keyword type (let, var, const)
            self.eat(T_KEYWORDS)
            if decl_type[0][1] == "const":
                decl_type[1] =  self.tokens[self.pos]
        else:
            self.error("Expected 'let', 'var', or 'const' for variable declaration")

        # Variable names
        var_names = []
        if self.tokens[self.pos][0] != T_ID:
            self.error("Expected variable name after declaration keyword")

        var_names.append(self.tokens[self.pos])
        self.eat(T_ID)

        # Handling multiple variable assignments (a, b, c)
        while self.tokens[self.pos][0] == T_COLON:
            self.eat(T_COLON)
            if self.tokens[self.pos][0] != T_ID:
                self.error("Expected variable name after ','")
            var_names.append(self.tokens[self.pos])
            self.eat(T_ID)

        # Check for assignment '='
        if self.tokens[self.pos][0] != T_ASSIGN:
            self.error("Expected '=' in variable assignment")

        self.eat(T_ASSIGN)

        # Handling multiple expressions (a, b, c = expr1, expr2, expr3)
        values = [self.expr()]
        while self.tokens[self.pos][0] == T_COLON:
            self.eat(T_COLON)
            values.append(self.expr())
        
        if len(var_names) < len(values):
                self.error(f"ValueError: too many values to unpack (expected {len(var_names)})")
        self.eat(T_INS_END)
        return VarAssign(decl_type, var_names, values)
    
    def ReAssignvar(self):
        # Variable names
        var_names = []
        if self.tokens[self.pos][0] != T_ID:
            self.error("Expected variable name after declaration keyword")

        var_names.append(self.tokens[self.pos])
        self.eat(T_ID)

        # Handling multiple variable assignments (a, b, c)
        while self.tokens[self.pos][0] == T_COLON:
            self.eat(T_COLON)
            if self.tokens[self.pos][0] != T_ID:
                self.error("Expected variable name after ','")
            var_names.append(self.tokens[self.pos])
            self.eat(T_ID)

        # Check for assignment '='
        if self.tokens[self.pos][0] != T_ASSIGN:
            self.error("Expected '=' in variable assignment")

        self.eat(T_ASSIGN)

        # Handling multiple expressions (a, b, c = expr1, expr2, expr3)
        values = [self.expr()]
        while self.tokens[self.pos][0] == T_COLON:
            self.eat(T_COLON)
            values.append(self.expr())

        if len(var_names) != len(values):
            if len(var_names) < len(values):
                self.error(f"ValueError: too many values to unpack (expected {len(var_names)})")
            else:
                self.error(f"ValueError: not enough values to unpack (expected {len(var_names)}, got {len(values)})")

        self.eat(T_INS_END)
        return ReAssignVar(var_names, values)
    
    def WhileLoop(self):
        """Parses a while loop: while (expr) { break; continue; ins; };"""
        self.eat(T_KEYWORDS)  # while
        if self.tokens[self.pos][0] != T_LPAREN:
            self.error("Expected '(' after 'while'")
        
        self.eat(T_LPAREN)
        condition = self.expr()  # Parse condition expression
        
        if self.tokens[self.pos][0] != T_RPAREN:
            self.error("Expected ')' after while condition")
        self.eat(T_RPAREN)

        if self.tokens[self.pos][0] != T_LCURLY:
            self.error("Expected '{' after while condition")
        
        self.eat(T_LCURLY)
        body = []
        self.loop = True
        while self.tokens[self.pos][0] != T_RCURLY:
            body.append(self.ins())  # Parse instructions inside loop

        self.eat(T_RCURLY)
        self.eat(T_INS_END)  # Ensure the loop ends properly
        self.loop = False
        return WhileNode(condition, body)
    
    def IfStatement(self):
        """Parses an if-elif-else statement"""
        self.eat(T_KEYWORDS)  # 'if'
        if self.tokens[self.pos][0] != T_LPAREN:
            self.error("Expected '(' after 'if'")
        
        self.eat(T_LPAREN)
        condition = self.expr()  # Parse condition
        
        if self.tokens[self.pos][0] != T_RPAREN:
            self.error("Expected ')' after if condition")
        self.eat(T_RPAREN)
        
        if self.tokens[self.pos][0] != T_LCURLY:
            self.error("Expected '{' after if condition")
        
        self.eat(T_LCURLY)
        if_body = []
        while self.tokens[self.pos][0] != T_RCURLY:
            if_body.append(self.ins())  # Parse statements inside if
        self.eat(T_RCURLY)
        
        has_end_semicolon = False
        if self.tokens[self.pos][0] == T_INS_END:  # Check if user ended with ;
            self.eat(T_INS_END)
            has_end_semicolon = True
        
        elif_blocks = []
        while self.tokens[self.pos][0] == T_KEYWORDS and self.tokens[self.pos][1] == "elif":
            self.eat(T_KEYWORDS)  # 'elif'
            if self.tokens[self.pos][0] != T_LPAREN:
                self.error("Expected '(' after 'elif'")
            
            self.eat(T_LPAREN)
            elif_condition = self.expr()
            
            if self.tokens[self.pos][0] != T_RPAREN:
                self.error("Expected ')' after elif condition")
            self.eat(T_RPAREN)
            
            if self.tokens[self.pos][0] != T_LCURLY:
                self.error("Expected '{' after elif condition")
            
            self.eat(T_LCURLY)
            elif_body = []
            while self.tokens[self.pos][0] != T_RCURLY:
                elif_body.append(self.ins())
            self.eat(T_RCURLY)
            
            if self.tokens[self.pos][0] == T_INS_END:  # Check for end ;
                self.eat(T_INS_END)
                has_end_semicolon = True
            else:
                has_end_semicolon = False
            
            elif_blocks.append((elif_condition, elif_body))
        
        else_body = []
        if self.tokens[self.pos][0] == T_KEYWORDS and self.tokens[self.pos][1] == "else":
            self.eat(T_KEYWORDS)  # 'else'
            
            if self.tokens[self.pos][0] != T_LCURLY:
                self.error("Expected '{' after 'else'")
            
            self.eat(T_LCURLY)
            else_body = []
            while self.tokens[self.pos][0] != T_RCURLY:
                else_body.append(self.ins())
            self.eat(T_RCURLY)
            
            self.eat(T_INS_END)  # 'else' block must end with ;
            has_end_semicolon = True

        if not has_end_semicolon:
            self.error("Expected ';' at the end of 'if' block")
        return IfNode(condition, if_body, elif_blocks, else_body)
    
    def FunctionDecl(self):
        """Parses a function declaration like fun name(var1, var2, ...) { return expr; code; };"""
        self.func = True
        self.eat(T_KEYWORDS)  # 'fun'
        
        if self.tokens[self.pos][0] != T_ID:
            self.error("Expected function name after 'fun'")
        
        func_name = self.tokens[self.pos]
        self.eat(T_ID)
        
        if self.tokens[self.pos][0] != T_LPAREN:
            self.error("Expected '(' after function name")
        
        self.eat(T_LPAREN)
        
        # Parsing parameters
        params = []
        if self.tokens[self.pos][0] != T_RPAREN:
              
            token = self.tokens[self.pos]

            # Check for declaration keywords (let, var, const)
            if token[0] == T_KEYWORDS and token[1] in ("let", "var", "const"):
                decl_type = [token, None]  # Store keyword type (let, var, const)
                self.eat(T_KEYWORDS)
                decl_type[1] =  self.tokens[self.pos]
            else:
                self.error("Expected 'let', 'var', or 'const' for variable declaration")
            
            if self.tokens[self.pos][0] != T_ID:
                self.error("Expected variable name after declaration keyword")
            name = [self.tokens[self.pos]]
            self.eat(T_ID)

            value = []
            if self.tokens[self.pos][0] == T_ASSIGN:
                self.eat(T_ASSIGN)
                value.append(self.expr())
            params.append(VarAssign(decl_type, name, value))

            while self.tokens[self.pos][0] == T_COLON:
                self.eat(T_COLON)
                token = self.tokens[self.pos]

                # Check for declaration keywords (let, var, const)
                if token[0] == T_KEYWORDS and token[1] in ("let", "var", "const"):
                    decl_type = [token, None]  # Store keyword type (let, var, const)
                    self.eat(T_KEYWORDS)
                    decl_type[1] =  self.tokens[self.pos]
                else:
                    self.error("Expected 'let', 'var', or 'const' for variable declaration")
                
                if self.tokens[self.pos][0] != T_ID:
                    self.error("Expected variable name after declaration keyword")
                name = [self.tokens[self.pos]]
                self.eat(T_ID)

                value = []
                if self.tokens[self.pos][0] == T_ASSIGN:
                    self.eat(T_ASSIGN)
                    value.append(self.expr())
                params.append(VarAssign(decl_type, name, value))

        self.eat(T_RPAREN)
        
        if self.tokens[self.pos][0] != T_LCURLY:
            self.error("Expected '{' after function parameter list")
        
        self.eat(T_LCURLY)
        
        body = []
        return_expr = None
        
        while self.tokens[self.pos][0] != T_RCURLY:
            if self.tokens[self.pos][0] == T_KEYWORDS and self.tokens[self.pos][1] == "return":
                self.eat(T_KEYWORDS)
                if self.tokens[self.pos][0] != T_INS_END:  # If return has an expression
                    return_expr = self.expr()
                if self.tokens[self.pos][0] != T_INS_END:
                    self.error("Expected ';' after return statement")
                self.eat(T_INS_END)
                body.append(return_(return_expr))
            else:
                body.append(self.ins())  # Add normal instructions inside function
        
        self.eat(T_RCURLY)
        
        if self.tokens[self.pos][0] != T_INS_END:
            self.error("Expected ';' at the end of function definition")
        
        self.eat(T_INS_END)
        self.func = False 
        return FunctionNode(func_name, params, body)
    
    def struct(self):
        self.eat(T_KEYWORDS)  # 'struct' 

        if self.tokens[self.pos][0] != T_ID:
            self.error("Expected struct name after 'struct'")
        
        struct_name = self.tokens[self.pos]
        self.eat(T_ID)

        if self.tokens[self.pos][0] != T_LCURLY:
            self.error("Expected '{' after function parameter list")
        
        self.eat(T_LCURLY)
        
        body = []
        
        while self.tokens[self.pos][0] != T_RCURLY:
            token = self.tokens[self.pos]
            if token[0] == T_KEYWORDS and token[1] in ("let", "var", "const"):
                ins = self.var_decl() 
            elif token[0] == T_KEYWORDS and token[1] == "fun":
                ins = self.FunctionDecl()
            elif token[0] == T_KEYWORDS and token[1] == "struct":
                ins = self.struct()
            else: 
                self.error("Expected '};' at the end of struct definition")
            body.append(ins)
        self.eat(T_RCURLY)
        
        if self.tokens[self.pos][0] != T_INS_END:
            self.error("Expected ';' at the end of function definition")
        
        self.eat(T_INS_END)

        return StructNode(struct_name, body)

class StructNode:
    """AST Node for Struct Declaration"""
    def __init__(self, struct_name, body):
        self.struct_name = struct_name
        self.body = body
    
    def __repr__(self):
        body_str = "\n".join(str(ins) for ins in self.body)
        return f"Struct {self.struct_name[1]} \n {body_str}\n}};"

class Item:
    def __init__(self, value):
        self.value = value
    
    def __repr__(self):
        return f"{self.value}"


class IfNode:
    """AST Node for If-Elif-Else statement"""
    def __init__(self, condition, if_body, elif_blocks, else_body):
        self.condition = condition
        self.if_body = if_body
        self.elif_blocks = elif_blocks
        self.else_body = else_body
    
    def __repr__(self):
        result = f"if ({self.condition}) {{\n" + "\n".join(str(ins) for ins in self.if_body) + "\n}"
        for cond, body in self.elif_blocks:
            result += f" elif ({cond}) {{\n" + "\n".join(str(ins) for ins in body) + "\n}"
        
        if self.else_body is not None:
            result += " else {\n" + "\n".join(str(ins) for ins in self.else_body) + "\n};"
        result += ";"
        return result

class FunctionNode:
    """AST Node for Function Declaration"""
    def __init__(self, func_name, params,  body):
        self.func_name = func_name
        self.params = params
        self.body = body
    
    def __repr__(self):
        return f"<fun-{self.func_name[1]}>"

class return_:
    def __init__(self, expr):
        self.expr = expr

class WhileNode:
    """AST Node for While Loop"""
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body

class break_:
    def __init__(self, value):
        self.value = value

class continue_:
    def __init__(self, value):
        self.value = value

class VarAssign:
    """Handles variable assignment in AST."""
    def __init__(self, decl_type, var_names, values):
        self.decl_type = decl_type  # 'let', 'var', 'const'
        self.var_names = var_names
        self.values = values

    def __repr__(self):
        vars_str = ", ".join(v[1] for v in self.var_names)
        vals_str = ", ".join(str(v) for v in self.values)
        return f"{self.decl_type} {vars_str} = {vals_str}"

class ReAssignVar:
    """Handles variable assignment in AST."""
    def __init__(self, var_names, values):
        self.var_names = var_names
        self.values = values

    def __repr__(self):
        vars_str = ", ".join(v[1] for v in self.var_names)
        vals_str = ", ".join(str(v) for v in self.values)
        return f"{vars_str} = {vals_str}"
    
class ReAssignArrayItem:
    """Handles variable assignment in AST."""
    def __init__(self, node, value):
        self.node = node
        self.value = value