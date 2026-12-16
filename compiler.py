import sys
from lexer import Lexer
from errors import CompilerError

if len(sys.argv) != 2:
    print("Usage: python compiler.py <file>")
    sys.exit(1)

path = sys.argv[1]

try:
    with open(path) as f:
        source = f.read()
except FileNotFoundError:
    print(f"File not found: {path}")
    sys.exit(1)

try:
    tokens = Lexer(source).lex()
except CompilerError as e:
    print(f"{type(e).__name__}: {e}")
    sys.exit(1)

for t in tokens:
    print(f"Line {t.location.row}:{t.location.column:<2} -> {t._type.name}({t.value!r})")
