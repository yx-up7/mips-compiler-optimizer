from enum import Enum, auto
from dataclasses import dataclass
from errors import LexerError

class TokenType(Enum):
    # Literals & Identifiers
    Number = auto()
    Identifier = auto()

    # Keywords
    Int = auto()
    If = auto()
    Else = auto()
    While = auto()
    For = auto()
    Return = auto()
    Print = auto()

    # Arithmetic Operators
    Plus = auto()       # +
    Minus = auto()      # -
    Mul = auto()        # *

    # Assignment & Comparison Operators
    Assign = auto()     # =
    Equal = auto()      # ==
    NotEqual = auto()   # !=
    Less = auto()       # <
    LessEq = auto()     # <=
    Greater = auto()    # >
    GreaterEq = auto()  # >=

    # Delimiters & Ternary
    LParen = auto()     # (
    RParen = auto()     # )
    LBrace = auto()     # {
    RBrace = auto()     # }
    LBracket = auto()   # [
    RBracket = auto()   # ]
    Semicolon = auto()  # ;
    Comma = auto()      # ,
    Question = auto()   # ?
    Colon = auto()      # :

    Eof = auto()


KEYWORDS = {
    "int": TokenType.Int,
    "if": TokenType.If,
    "else": TokenType.Else,
    "while": TokenType.While,
    "for": TokenType.For,
    "return": TokenType.Return,
    "print": TokenType.Print,
}

SINGLE_CHAR_TOKENS = {
    '(': TokenType.LParen,
    ')': TokenType.RParen,
    '{': TokenType.LBrace,
    '}': TokenType.RBrace,
    '[': TokenType.LBracket,
    ']': TokenType.RBracket,
    ';': TokenType.Semicolon,
    ',': TokenType.Comma,
    '?': TokenType.Question,
    ':': TokenType.Colon,
    '+': TokenType.Plus,
    '-': TokenType.Minus,
    '*': TokenType.Mul,
}


@dataclass
class Location:
    row: int
    column: int


@dataclass
class Token:
    location: Location
    _type: TokenType
    value: str


class Lexer:
    def __init__(self, source: str) -> None:
        self.source = source
        self.tokens: list[Token] = []
        self.cursor = 0
        self.row = 1
        self.column = 1

    @property
    def current(self) -> str:
        """Return the current character or EOF marker."""
        if 0 <= self.cursor < len(self.source):
            return self.source[self.cursor]
        return "\0"

    def peek(self, offset: int = 1) -> str:
        """Look ahead without advancing the cursor."""
        idx = self.cursor + offset
        if 0 <= idx < len(self.source):
            return self.source[idx]
        return "\0"

    def increment(self):
        """Move to the next character."""
        if self.current == '\n':
            self.row += 1
            self.column = 1
        else:
            self.column += 1
        self.cursor += 1

    def push_token(self, token_type: TokenType, value: str, row: int, col: int):
        """Add a token with its starting location."""
        self.tokens.append(Token(Location(row, col), token_type, value))

    def lex(self) -> list[Token]:
        while self.current != '\0':
            # 1. Skip whitespace
            if self.current.isspace():
                self.increment()
                continue

            # 2. Skip single-line comments (// ...)
            if self.current == '/' and self.peek() == '/':
                while self.current not in ('\n', '\0'):
                    self.increment()
                continue

            start_row, start_col = self.row, self.column

            # 3. Recognize numbers
            if self.current.isdigit():
                start = self.cursor
                while self.current.isdigit():
                    self.increment()
                self.push_token(TokenType.Number, self.source[start:self.cursor], start_row, start_col)
                continue

            # 4. Recognize identifiers and keywords
            if self.current.isalpha() or self.current == '_':
                start = self.cursor
                while self.current.isalnum() or self.current == '_':
                    self.increment()
                word = self.source[start:self.cursor]
                token_type = KEYWORDS.get(word, TokenType.Identifier)
                self.push_token(token_type, word, start_row, start_col)
                continue

            # 5. Recognize two-character or comparison/assignment operators
            if self.current == '=':
                if self.peek() == '=':
                    self.increment()
                    self.increment()
                    self.push_token(TokenType.Equal, "==", start_row, start_col)
                else:
                    self.increment()
                    self.push_token(TokenType.Assign, "=", start_row, start_col)
                continue

            if self.current == '!':
                if self.peek() == '=':
                    self.increment()
                    self.increment()
                    self.push_token(TokenType.NotEqual, "!=", start_row, start_col)
                    continue
                raise LexerError(f"Unexpected character '{self.current}'", start_row, start_col)

            if self.current == '<':
                if self.peek() == '=':
                    self.increment()
                    self.increment()
                    self.push_token(TokenType.LessEq, "<=", start_row, start_col)
                else:
                    self.increment()
                    self.push_token(TokenType.Less, "<", start_row, start_col)
                continue

            if self.current == '>':
                if self.peek() == '=':
                    self.increment()
                    self.increment()
                    self.push_token(TokenType.GreaterEq, ">=", start_row, start_col)
                else:
                    self.increment()
                    self.push_token(TokenType.Greater, ">", start_row, start_col)
                continue

            # 6. Recognize single-character tokens
            if token_type := SINGLE_CHAR_TOKENS.get(self.current):
                char = self.current
                self.increment()
                self.push_token(token_type, char, start_row, start_col)
                continue

            if self.current == '/':
                raise LexerError(f"Division is not supported", start_row, start_col)

            raise LexerError(f"Unexpected character '{self.current}'", start_row, start_col)

        # Add EOF token
        self.push_token(TokenType.Eof, "", self.row, self.column)
        return self.tokens
