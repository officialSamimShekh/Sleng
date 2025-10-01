# Token.py
from .Nodetype import *

# Tokenizer.py me constants

# Literals
T_INT       = "INT"
T_STRING    = "STRING"
T_ID        = "ID"

# Keywords
T_KEYWORDS  = "KEYWORD"

# Operators
T_ASSIGN    = "ASSIGN"       # =
T_PLUS      = "PLUS"         # +
T_MINUS     = "MINUS"        # -
T_MUL       = "MUL"          # *
T_DIV       = "DIV"          # /
T_FLOORDIV  = "FLOORDIV"     # //
T_MOD       = "MOD"          # %
T_POW       = "POW"          # **

# Bitwise
T_BIT_AND   = "BIT_AND"      # &
T_BIT_OR    = "BIT_OR"       # |
T_BIT_XOR   = "BIT_XOR"      # ^
T_BIT_NOT   = "BIT_NOT"      # ~

# Shifts
T_SHL       = "SHL"          # <<
T_SHR       = "SHR"          # >>

# Logical operators (converted keywords)
T_LOG_AND   = "LOG_AND"
T_LOG_OR    = "LOG_OR"
T_LOG_NOT   = "LOG_NOT"

# Comparison operators
T_EQ        = "EQ"           # ==
T_NEQ       = "NEQ"          # !=
T_GT        = "GT"           # >
T_LT        = "LT"           # <
T_GTE       = "GTE"          # >=
T_LTE       = "LTE"          # <=

# Grouping symbols
T_LPAREN    = "LPAREN"       # (
T_RPAREN    = "RPAREN"       # )
T_LCURLY    = "LCURLY"       # {
T_RCURLY    = "RCURLY"       # }
T_LBRACKET  = "LBRACKET"     # [
T_RBRACKET  = "RBRACKET"     # ]

# Other symbols
T_COLON     = "COLON"        # ,
T_DOTE      = "DOTE"         # .
T_INS_END   = "INS_END"      # ;
T_EOF       = "EOF"          # end of file


KEYWORDS = {
    "let", "var", "const", 
    "while", "if", "elif", "else", 
    "fun", "struct", "return", 
    "break", "continue",
    "not", "and", "or"
}

# Registers (X86 Real Mode)
X86_REAL_MODE_REGISTERS = {
    "AX", "BX", "CX", "DX",
    "SI", "DI", "BP", "SP",
    "CS", "DS", "ES", "SS", "IP", "FLAGS"
}

