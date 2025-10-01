from .Parser import *

class SymbalTebel:
    def __init__(self, pdata = None):
        self.pdata = pdata
        self.data = {}
    
    def get(self, name):
        value = self.data.get(name)
        if (not value) and self.pdata:
            value = self.pdata.get(name)
        return value
    
    def set(self, name, value):
        self.data[name] = value

class Interpreter:
    def error(self, message, token):
        raise InterpreterError(message, token[2], token[3], token[4], self.text, self.path)
    
    def __init__(self, ins, text, path, pdata):
        self.ins, self.text, self.path = ins, text, path
        self.dataTebal = SymbalTebel(pdata)
        self.loop = False
        self.ret = None
        self._break_ = False
        self._continue_ = False

        if None == pdata:
            self.dataTebal.set("false", const(false())) 
            self.dataTebal.set("true", const(true())) 
            self.dataTebal.set("echo", const(SystemFun("echo", 2, defult_fun.echo))) 
            self.dataTebal.set("len", const(SystemFun("len", 1, defult_fun.len))) 
            self.dataTebal.set("append", const(SystemFun("append", 2, defult_fun.append))) 
            self.dataTebal.set("TypeName", const(SystemFun("TypeName", 1, defult_fun.TypeName))) 
            self.dataTebal.set("addStr", const(SystemFun("addStr", 2, defult_fun.addStr)))
            self.dataTebal.set("eqStr", const(SystemFun("eqStr", 2, defult_fun.eqStr)))
            self.dataTebal.set("getIndexStr", const(SystemFun("getIndexStr", 2, defult_fun.getIndexStr)))
            
    
    def _run_(self):
        for ins in self.ins:
            if not self.ret:
                self.visit(ins) 
            else:
                return self.ret
        if self.ret: return self.ret
        return false() 
    
    def visit(self, node):
        if self.loop and (self._break_ or self._continue_):
            return NotResult()
        if self.ret: return NotResult()
        if isinstance(node, return_):
            self.ret = self.visit(node.expr)
            return NotResult()
        elif isinstance(node, BinOp):
            left = self.visit(node.left)
            right = self.visit(node.right)
            if isinstance(left, Integer):
                left = left.value
            if isinstance(right, Integer):
                right = right.value
                
            if isinstance(left, String) and isinstance(right, String):
                if node.op[0] == T_PLUS:
                    return String(left.text + right.text)
                elif node.op[0] == T_EQ:
                    value = left.text == right.text
                    if value:
                        return true()
                    return false()
                elif node.op[0] == T_NEQ:
                    value = left.text != right.text
                    if value:
                        return true()
                    return false()
                else:
                        raise InterpreterError("valueError: invalit op", node.op[2], node.op[3], node.op[4], self.text, self.path)
            try:
                if node.op[0] == T_PLUS:
                    return Integer(left + right)
                elif node.op[0] == T_MINUS:
                    return Integer(left - right)
                elif node.op[0] == T_MUL:
                    return Integer(left * right)
                elif node.op[0] == T_DIV:
                    if right == 0:
                        raise InterpreterError("ZeroDivisionError: division by zero", node.op[2], node.op[3], node.op[4], self.text, self.path)
                    return Integer(left / right)
                elif node.op[0] == T_FLOORDIV:
                    if right == 0:
                        raise InterpreterError("ZeroDivisionError: integer division or modulo by zero", node.op[2], node.op[3], node.op[4], self.text, self.path)
                    return Integer(left // right)
                elif node.op[0] == T_MOD:
                    if right == 0:
                        raise InterpreterError("ZeroDivisionError: integer modulo by zero", node.op[2], node.op[3], node.op[4], self.text, self.path)
                    return Integer(left % right)
                elif node.op[0] == T_POW:
                    return Integer(left ** right)
                elif node.op[0] == T_EQ:
                    if left == right:
                        return true()
                    return false()
                elif node.op[0] == T_NEQ:
                    if left != right:
                        return true()
                    return false()
                elif node.op[0] == T_GT:
                    if left > right:
                        return true()
                    return false()
                elif node.op[0] == T_LT:
                    if left < right:
                        return true()
                    return false()
                elif node.op[0] == T_GTE:
                    if left >= right:
                        return true()
                    return false()
                elif node.op[0] == T_LTE:
                    if left <= right:
                        return true()
                    return false()
                elif node.op[0] == T_BIT_AND:
                    return Integer(left & right)
                elif node.op[0] == T_BIT_OR:
                    return Integer(left | right)
                elif node.op[0] == T_BIT_XOR:
                    return Integer(left ^ right)
                elif node.op[0] == T_SHL:
                    if right < 0:
                        raise InterpreterError("ValueError: negative shift count", node.op[2], node.op[3], self.text, self.path)
                    return Integer(left << right)
                elif node.op[0] == T_SHR:
                    return Integer(left >> right)
                elif node.op[0] == T_LOG_AND:
                    if left and right:
                        return true()
                    return false()
                elif node.op[0] == T_LOG_OR:
                    if left or right:
                        return true()
                    return false()
            except TypeError:
                raise InterpreterError("SyntaxError: Invalid operation between non-numeric types", node.op[2], node.op[3], self.text, self.path)
        elif isinstance(node, UnaryOp):
            value = self.visit(node.node)
            if node.op[0] == T_LOG_NOT:
                if not value: return true()
                else: return false()
            elif node.op[0] == T_BIT_NOT:
                return (~value)
            elif node.op[0] == T_PLUS:  
                return (+value) 
            elif node.op[0] == T_MINUS: 
                return (-value) 
            else: raise InterpreterError("SyntaxError: invalid syntax", node.op[2], node.op[3], node.op[4], self.text, self.path)
        elif isinstance(node, VarAssign):
            for name in enumerate(node.var_names):
                value = false()
                if name[0] < len(node.values):
                    value = node.values[name[0]]

                if self.dataTebal.data.get(name[1][1]):
                    self.error(f"NameError: name '{name[1][1]}' is defined", name[1]) 
                
                if node.decl_type[0][1] == "const":
                    self.dataTebal.set(name[1][1], const(self.visit(value)))
                else:
                    self.dataTebal.set(name[1][1], Value(self.visit(value)))
            return NotResult()
        elif isinstance(node, false):
            return false()
        elif isinstance(node, Array):
            return node
        elif isinstance(node, dec_Array):
            array = []
            for el in  node.value:
                value = self.visit(el)
                if isinstance(value, int):
                    value = Integer(value)
                if isinstance(value, Array):
                    value = defult_fun.copyArray(value) 
                array.append(value)
            return Array(array)
        elif isinstance(node, String):
            return node
        elif isinstance(node, Index):
            name = self.visit(node.node)
            if isinstance(name, Array):
                num = self.visit(node.index)
                if isinstance(num, int):
                    if len(name.value) > num:
                        name = name.value[num] 
                    else:
                        self.error(f"IndexError: list index out of range", [0,0,0,0,0])
                else:
                    self.error(f"ValueError: not Integer", [0,0,0,0,0])
            elif isinstance(name, String):
                num = self.visit(node.index)
                if isinstance(num, Integer):
                    if len(name.text) > num.value:
                        name = name.text[num.value] 
                    else:
                        self.error(f"IndexError: list index out of range", [0,0,0,0,0])
                else:
                    self.error(f"ValueError: not Integer", [0,0,0,0,0])
            else:
                self.error(f"ValueError: not array", [0,0,0,0,0])
            return name
        elif isinstance(node, ReAssignArrayItem):
            na = node.node 
            if isinstance(na, Index):
                name = self.visit(na.node)
                if isinstance(name, Array):
                    num = self.visit(na.index)
                    if isinstance(num, Integer):
                        if len(name.value) > num.value:
                            value = self.visit(node.value)
                            if isinstance(value, Array):
                                value = defult_fun.copyArray(value) 
                            name.value[num.value] = value 
                        else:
                            self.error(f"IndexError: list index out of range", [0,0,0,0,0])
                    else:
                        self.error(f"ValueError: not Integer", [0,0,0,0,0])
            else:
                self.error(f"Error: Array" + type(na).__name__, [0,0,0,0,0])
            return NotResult()
        elif isinstance(node, true):
            return true()
        elif isinstance(node, Integer):
            return node.value
        elif isinstance(node, Value):
            return node
        elif isinstance(node, const):
            return node.value
        elif isinstance(node, varcall):
            value = self.dataTebal.get(node.name[1])
            if not value:
                self.error(f"NameError: name '{node.name[1]}' is not defined", node.name)
            return value.value
        
        elif isinstance(node, ReAssignVar):
            for name in enumerate(node.var_names):
                value = false()
                if name[0] < len(node.values):
                    value = node.values[name[0]]

                var = self.dataTebal.data.get(name[1][1])
                if not var:
                    self.error(f"NameError: name '{name[1][1]}' is defined", name[1]) 
                
                if isinstance(var, const):
                    self.error(f"ValueError: '{name[1][1]}' is const var not update", name[1]) 

                self.dataTebal.set(name[1][1], Value(self.visit(value)))
            return NotResult()
        elif isinstance(node, WhileNode):
            _break_ = False
            while True:
                if _break_: break
                cn = self.visit(node.condition)
                if isinstance(cn, false): break
                elif isinstance(cn, Integer):
                    if cn.value == 0: break

                for ins in node.body:
                    self.loop = True
                    self.visit(ins)
                    if self._break_:
                        _break_ = True
                        self._break_ = False
                        break
                    if self._continue_:
                        self._continue_ = False
                        break
                    if self.ret:
                        self.loop = False
                        return NotResult()
                self.loop = False
            return NotResult()
        if (isinstance(node, break_) or isinstance(node, continue_) and self.loop):
            if isinstance(node, break_):
                self._break_ = True
            elif isinstance(node, continue_):
                self._continue_ = True
            return NotResult()
        elif isinstance(node, IfNode):
            f = False 
            cn = self.visit(node.condition)
            if isinstance(cn, false): pass
            elif isinstance(cn, Integer):
                if cn.value == 0: pass
                else:
                    f = True
            else:
                f = True
            if f: 
                for ins in node.if_body: self.visit(ins)
                return NotResult()
            
            for elif_condition, elif_body in node.elif_blocks:
                f = False 
                cn = self.visit(elif_condition)
                if isinstance(cn, false): pass
                elif isinstance(cn, Integer):
                    if cn.value == 0: pass
                    else:
                        f = True
                else:
                    f = True
                if f: 
                    for ins in elif_body: 
                        self.visit(ins)
                        if self.ret: return NotResult()
                    return NotResult()
            
            for ins in node.else_body: self.visit(ins)
            return NotResult()
        elif isinstance(node, FunctionNode):
            var = self.dataTebal.data.get(node.func_name[1])
            if var:
                self.error(f"NameError: name '{node.func_name[1]}' is defined", node.func_name) 

            self.dataTebal.set(node.func_name[1], Value(node))
        elif isinstance(node, FuncCall):
            va =  self.visit(node.node)
            if isinstance(va, FunctionNode):
                func = Interpreter(va.body, self.text, self.path, self.dataTebal) 
                for ins in va.params:
                    func.visit(ins)
                
                if len(va.params) >= len(node.args):
                    for x, expr in enumerate(node.args):
                        varname = va.params[x].var_names[0][1]
                        func.dataTebal.set(varname, Value(self.visit(expr)))
                else:
                    self.error(f"NameError: name params not fun", [0, 0, 0, 0, 0]) 
                return func._run_()
            elif isinstance(va, SystemFun):
                if va.params >= len(node.args):
                    da = []
                    for expr in node.args:
                        da.append(self.visit(expr))
                    return va.body(*da)
                self.error(f"SystemFun: params", [0, 0, 0, 0, 0]) 
            else:
                self.error(f"NameError: name s not fun", [0, 0, 0, 0, 0]) 
        else:
            print(f"not found ins {node}" , type(node))

class SystemFun:
    def __init__(self, func_name, params,  body):
        self.func_name = func_name
        self.params = params
        self.body = body
    
    def __repr__(self):
        return f"<Sys-{self.func_name}>"

class defult_fun:
    @staticmethod
    def addStr(a=String(""), b=String("")):
        if isinstance(a, String) and isinstance(b, String):
            return String(a.text + b.text)
        return false()
    
    @staticmethod
    def eqStr(a=String(""), b=String("")):
        if isinstance(a, String) and isinstance(b, String):
            if a.text == b.text:
                return true()
            return false()
        return false()
    
    @staticmethod
    def getIndexStr(a=String(""), b=Integer(0)):
        if isinstance(a, String) and (isinstance(b, Integer) or isinstance(b, int)):
            if isinstance(b, int):
                b = Integer(b)
            if len(a.text) > b.value:
                return String(a.text[b.value])
            else:
                return false()
        return false()

    @staticmethod
    def echo(text="", end="\n"):
        print(text, end=f"{end}")
        return false() 
    
    @staticmethod
    def len(array=Array([])):
        if isinstance(array, Array): 
            return Integer(len(array.value))
        elif isinstance(array, String):
            return Integer(len(array.text))
        else:
            return false()
    
    @staticmethod
    def append(array=Array([]), value=false()):
        if isinstance(array, Array): 
            array.value.append(value)
            return true()
        else:
            return false()
    
    @staticmethod
    def TypeName(value):
        return String(type(value).__name__)
    
    def copyArray(data : Array):
        array = []
        for item in data.value:
            if isinstance(item, Array):
                value = defult_fun.copyArray(item)
            else:
                value = item 
            array.append(value)
        return Array(array)
    
    def copyString(text : String):
        return String(text.text)

class Value:
    def __init__(self, value):
        self.value = value
    
    def __repr__(self):
        return f"{self.value}"

class const:
    def __init__(self, value):
        self.value = value
    
    def __repr__(self):
        return f"{self.value}"

class NotResult:
    def __init__(self):
        pass

    def __repr__(self):
        return "NaN"