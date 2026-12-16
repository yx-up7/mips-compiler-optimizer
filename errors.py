class CompilerError(Exception):
    def __init__(self, message: str, row: int, column: int) -> None:
        super().__init__(f"{message} (line {row}, column {column})")
        self.row = row
        self.column = column


class LexerError(CompilerError):
    pass


class ParserError(CompilerError):
    pass


class SemanticError(CompilerError):
    pass
