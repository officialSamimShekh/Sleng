from .Token import *

import sys

class InterpreterError(Exception):
    def __init__(self, message, line=None, start=None, end=None, text=None, path="<stdin>"):
        super().__init__(message)
        self.message = message
        self.line = line or 0        # default 0
        self.start = start or 1      # default col 1
        self.end = end or self.start
        self.text = text or ""
        self.path = path

    def __str__(self):
        try:
            # Get specific line text
            if isinstance(self.text, str):
                lines = self.text.splitlines()
                if 1 <= self.line <= len(lines):
                    error_line = lines[self.line - 1]
                else:
                    error_line = ""
            else:
                error_line = ""

            # Marker for highlighting error
            marker = " " * (max(0, self.start - 1)) + "^" * max(1, self.end - self.start + 1)

            return (
                f"File \"{self.path}\", line {self.line}\n"
                f"  {error_line}\n"
                f"  {marker}\n"
                f"{self.__class__.__name__}: {self.message}"
            )
        except Exception as e:
            # Agar __str__ ke andar bhi error aaya to fallback simple msg de
            return f"{self.__class__.__name__}: {self.message} (at line {self.line}, col {self.start})"

# --- Disable default traceback printing ---
def handle_exception(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, InterpreterError):
        print(exc_value)   # sirf __str__ ka output print karega
    else:
        sys.__excepthook__(exc_type, exc_value, exc_traceback)

sys.excepthook = handle_exception

class Tokenizer:
    def __init__(self, text, path="<stdin>"):
        self.text = text
        self.path = path
        self.pos = 0
        self.line = 1
        self.col = 1

    def advance(self):
        if self.current_char() == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        self.pos += 1

    def current_char(self):
        if self.pos < len(self.text):
            return self.text[self.pos]
        return None

    def peek(self, offset=1):
        if self.pos + offset < len(self.text):
            return self.text[self.pos + offset]
        return None

    def make_tokens(self):
        tokens = []
        while self.current_char() is not None:
            c = self.current_char()

            # Ignore whitespace
            if c.isspace():
                self.advance()
                continue

            # Numbers
            if c.isdigit():
                tokens.append(self.make_number())
                continue

            # Identifiers & Keywords
            if c.isalpha() or c == "_":
                tokens.append(self.make_identifier())
                continue

            # Strings
            if c in ('"', "'"):
                tokens.append(self.make_string())
                continue

            # Operators & punctuation
            symbol_token = self.make_symbol()
            if symbol_token is not None:
                tokens.append(symbol_token)

        tokens.append([T_EOF, None, self.line, self.col, self.path])
        return tokens

    def make_number(self):
        start_col = self.col
        num_str = ""
        while self.current_char() is not None and self.current_char().isdigit():
            num_str += self.current_char()
            self.advance()
        return [T_INT, Integer(int(num_str)), self.line, start_col, self.path]

    def make_identifier(self):
        start_col = self.col
        id_str = ""
        while self.current_char() is not None and (self.current_char().isalnum() or self.current_char() == "_"):
            id_str += self.current_char()
            self.advance()

        # Keyword
        if id_str in KEYWORDS:
            return [T_KEYWORDS, id_str, self.line, start_col, self.path]

        # Register (case-sensitive like X86)
        if id_str.upper() in X86_REAL_MODE_REGISTERS:
            return [T_ID, id_str.upper(), self.line, start_col, self.path]

        return [T_ID, id_str, self.line, start_col, self.path]

    def make_string(self):
        quote = self.current_char()
        start_col = self.col
        self.advance()
        str_val = ""
        escape = False

        while self.current_char() is not None and (escape or self.current_char() != quote):
            c = self.current_char()
            if escape:
                if c == "n":
                    str_val += "\n"
                elif c == "t":
                    str_val += "\t"
                elif c == "r":
                    str_val += "\r"
                elif c == "s":   # custom: space
                    str_val += " "
                elif c == "\\":
                    str_val += "\\"
                elif c == "\"":
                    str_val += "\""
                elif c == "'":
                    str_val += "'"
                else:
                    # Agar unknown escape hai, to usi char ko add kar do
                    str_val += c
                escape = False
            else:
                if c == "\\":
                    escape = True
                else:
                    str_val += c
            self.advance()

        self.advance()  # closing quote
        return [T_STRING, str_val, self.line, start_col, self.path]


    def make_symbol(self):
        start_col = self.col
        c = self.current_char()

        # Two-character operators
        if c == "=" and self.peek() == "=":
            self.advance(); self.advance()
            return [T_EQ, "==", self.line, start_col, self.path]
        if c == "!" and self.peek() == "=":
            self.advance(); self.advance()
            return [T_NEQ, "!=", self.line, start_col, self.path]
        if c == ">" and self.peek() == "=":
            self.advance(); self.advance()
            return [T_GTE, ">=", self.line, start_col, self.path]
        if c == "<" and self.peek() == "=":
            self.advance(); self.advance()
            return [T_LTE, "<=", self.line, start_col, self.path]
        if c == "/" and self.peek() == "/":
            self.advance(); self.advance()
            return [T_FLOORDIV, "//", self.line, start_col, self.path]
        if c == "*" and self.peek() == "*":
            self.advance(); self.advance()
            return [T_POW, "**", self.line, start_col, self.path]
        if c == "<" and self.peek() == "<":
            self.advance(); self.advance()
            return [T_SHL, "<<", self.line, start_col, self.path]
        if c == ">" and self.peek() == ">":
            self.advance(); self.advance()
            return [T_SHR, ">>", self.line, start_col, self.path]
        if c == "#":
            # Comment till end of line
            while self.current_char() is not None and self.current_char() != "\n":
                self.advance()
            return None  # ignore comment 

        # Single-character symbols
        single_map = {
            "=": T_ASSIGN,
            "+": T_PLUS,
            "-": T_MINUS,
            "*": T_MUL,
            "/": T_DIV,
            "%": T_MOD,
            "&": T_BIT_AND,
            "|": T_BIT_OR,
            "^": T_BIT_XOR,
            "~": T_BIT_NOT,
            ">": T_GT,
            "<": T_LT,
            "(": T_LPAREN,
            ")": T_RPAREN,
            "{": T_LCURLY,
            "}": T_RCURLY,
            "[": T_LBRACKET,
            "]": T_RBRACKET,
            ",": T_COLON,
            ".": T_DOTE,
            ";": T_INS_END
        }

        if c in single_map:
            self.advance()
            return [single_map[c], c, self.line, start_col, self.path]

        # Unknown character
        raise InterpreterError(f"Unexpected character '{c}'", self.line, self.col,  self.col)