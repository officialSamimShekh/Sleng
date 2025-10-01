from lib.Parser import *
from lib.Interpreter import *

path = r"main.sleng"

try:
    Tok = Tokenizer(open(path, "r").read(), path).make_tokens()
    Pr = Parser(Tok, open(path, "r").read(), path)
    Pr.pars()
    run = Interpreter(Pr.inslist, open(path, "r").read(), path, None)
    run._run_()
except IndentationError as e:
    print(e)