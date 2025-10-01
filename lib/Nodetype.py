
# Wrapper class for Integer literals (optional, for clarity)
class Integer:
    def __init__(self, value: int):
        self.value = value

    def __repr__(self):
        return f"Integer({self.value})"
    
class false:
    """Boolean false literal"""
    def __init__(self):
        self.value = False
    
    def __repr__(self):
        return "false"
    
    def __bool__(self):
        return False


class true:
    """Boolean true literal"""
    def __init__(self):
        self.value = True
    
    def __repr__(self):
        return "true"
    
    def __bool__(self):
        return True


# ======================
# Expression Nodes
# ======================

class BinOp:
    """Binary Operation Node: left op right"""
    def __init__(self, left, op, right):
        self.left = left
        self.op = op  # e.g., '+', '-', '*', etc.
        self.right = right

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return f"({self.left} {self.op[1]} {self.right})"

class UnaryOp:
    """Unary Operation Node: -x, +x, ~x"""
    def __init__(self, op, node):
        self.op = op
        self.node = node

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return f"({self.op[1]}{self.node})"

class FuncCall:
    """Function Call Node"""
    def __init__(self, node, args):
        self.node = node
        self.args = args

    def __repr__(self):
        return self.__str__()


class Array:
    """Array literal Node"""
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        elems_str = ", ".join(str(e) for e in self.value)
        return f"[{elems_str}]"

class dec_Array:
    """Array literal Node"""
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        elems_str = ", ".join(str(e) for e in self.value)
        return f"[{elems_str}]"

class Index:
    """Array Index Access Node"""
    def __init__(self, node, index):
        node, index
        self.node = node
        self.index = index

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return f"{self.node}[{self.index}]"

class MemberAccess:
    """Struct/Obj Member Access Node (a.b)"""
    def __init__(self, obj, member):
        self.obj = obj
        self.member = member

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return f"{self.obj}.{self.member[1]}"


# ======================
# Literal Nodes
# ======================

class String:
    """String literal Node"""
    def __init__(self, text):
        self.text = text

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return f'{self.text}'


class Integer:
    """Integer literal Node"""
    def __init__(self, value: int):
        self.value = value

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return str(self.value)


class varcall:
    """Variable reference Node"""
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return self.name[1]


class StructNode:
    """AST Node for Struct Declaration"""
    def __init__(self, struct_name, body):
        self.struct_name = struct_name
        self.body = body
    
    def __repr__(self):
        return self.__str__()

    def __str__(self):
        body_str = "\n".join(str(ins) for ins in self.body)
        return f"struct {self.struct_name[1]} {{\n{body_str}\n}};"


class IfNode:
    """AST Node for If-Elif-Else statement"""
    def __init__(self, condition, if_body, elif_blocks, else_body):
        self.condition = condition
        self.if_body = if_body
        self.elif_blocks = elif_blocks
        self.else_body = else_body
    
    def __repr__(self):
        return self.__str__()

    def __str__(self):
        result = f"if ({self.condition}) {{\n" + "\n".join(str(ins) for ins in self.if_body) + "\n}"
        for cond, body in self.elif_blocks:
            result += f" elif ({cond}) {{\n" + "\n".join(str(ins) for ins in body) + "\n}"
        if self.else_body is not None:
            result += " else {\n" + "\n".join(str(ins) for ins in self.else_body) + "\n}"
        return result + ";"


class FunctionNode:
    """AST Node for Function Declaration"""
    def __init__(self, func_name, params, body):
        self.func_name = func_name
        self.params = params
        self.body = body
    
    def __repr__(self):
        return self.__str__()

    def __str__(self):
        params_str = ", ".join(str(p) for p in self.params)
        body_str = "\n".join(str(ins) for ins in self.body)
        return f"fun {self.func_name[1]}({params_str}) {{\n{body_str}\n}};"


class WhileNode:
    """AST Node for While Loop"""
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        body_str = "\n".join(str(ins) for ins in self.body)
        return f"while ({self.condition}) {{\n{body_str}\n}};"


class VarAssign:
    """Handles variable assignment in AST."""
    def __init__(self, decl_type, var_names, values):
        self.decl_type = decl_type  # 'let', 'var', 'const'
        self.var_names = var_names
        self.values = values

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        decl = self.decl_type[0][1] if self.decl_type else ""
        vars_str = ", ".join(v[1] for v in self.var_names)
        vals_str = ", ".join(str(v) for v in self.values)
        return f"{decl} {vars_str} = {vals_str};"


class ReAssignVar:
    """Handles variable reassignment in AST."""
    def __init__(self, var_names, values):
        self.var_names = var_names
        self.values = values

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        vars_str = ", ".join(v[1] for v in self.var_names)
        vals_str = ", ".join(str(v) for v in self.values)
        return f"{vars_str} = {vals_str};"

class ReAssignArrayItem:
    """Handles array item reassignment in AST."""
    def __init__(self, node, value):
        self.node = node
        self.value = value

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return f"{self.node} = {self.value};"

class return_:
    def __init__(self, expr):
        self.expr = expr

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return f"return {self.expr};"

class break_:
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return "break;"

    def __str__(self):
        return "break;"

class continue_:
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return "continue;"

    def __str__(self):
        return "continue;"