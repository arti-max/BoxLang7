import os
from compiler.Tokens import *

class LexerError(Exception):
    def __init__(self, msg: str, line: int, col: int):
        super().__init__(f"[Lexer] {msg} at {line}:{col}")
        self.line = line
        self.col  = col



lexer_column: int = 0
lexer_line: int = 0

token_types = [0]*1024
token_values = [0]*1024
token_lines = [0]*1024
token_columns = [0]*1024
token_id = 0
lexer_source = "" # in boxlang ver: ptr to text
lexer_source_length = 0
lexer_pos = 0

# arr.length - константа на этапе компиляции, как len(arr)

keywords = ["box", "open", "ret", "num16", "char", "asm", "num16*", "char*", "break", "continue"]
keywords_tokens = [TOKEN_BOX, TOKEN_OPEN, TOKEN_RET, TOKEN_NUM16, TOKEN_CHAR, TOKEN_ASM, TOKEN_NUM16PTR, 
                   TOKEN_CHARPTR, TOKEN_BREAK, TOKEN_CONTINUE]

operators = [":", ";", ".", "/", "*", "+", "-", "&", "(", ")", "[", "]", "<", ">"]
operators_tokens = [TOKEN_COLON, TOKEN_SEMICOLON, TOKEN_POINT, TOKEN_SLASH, 
                    TOKEN_STAR, TOKEN_PLUS, TOKEN_MINUS, TOKEN_AMP, TOKEN_LPAREN, 
                    TOKEN_RPAREN, TOKEN_LBRACKET, TOKEN_RBRACKET, TOKEN_LT, TOKEN_GT]

def is_alpha(c:str):
    return ('a' <= c <= 'z') or ('A' <= c <= 'Z') or c == '_'

def is_digit(c:str):
    return '0' <= c <= '9'

def is_alnum(c:str):
    return is_alpha(c) or is_digit(c)

def peek(offset:int):
    global lexer_source, lexer_source_length, lexer_pos
    pos = lexer_pos+offset
    c = ""
    if (pos < lexer_source_length):
        c = lexer_source[pos]
    return c

def advance():
    global lexer_column, lexer_line, token_values, token_lines, token_columns, token_types, lexer_pos
    c = lexer_source[lexer_pos]
    lexer_pos+=1
    if (c == '\n'):
        lexer_line += 1
        lexer_column = 1
    else:
        lexer_column+=1
    return c

# value - ptr to buffer with token value, copy into arr
def addToken(tokentype:int, value:str):
    global token_types, token_values, token_columns, token_lines, token_id
    if (token_id < 1024):
        token_types[token_id] = tokentype
        token_values[token_id] = value # тут будет потом когда self-hosted копирование из буффера до \x00
        token_columns[token_id] = lexer_column
        token_lines[token_id] = lexer_line
        token_id+=1
    else:
        raise LexerError("Token limit!", lexer_line, lexer_column)

def skipWhitespace():
    global lexer_source, lexer_source_length, lexer_pos
    pc = peek(0)
    while (pc in (" ", "\t", "\r", "\n")):
        advance()
        pc = peek(0)
        
def skipComment():
    global lexer_source, lexer_source_length, lexer_pos
    pc = peek(0)
    while(pc and pc != "\n"):
        advance()
        pc = peek(0)

def parse(source: str=""):
    global token_types, token_values, token_lines, token_columns, lexer_source_length, lexer_source, lexer_pos, token_id
    lexer_source = source
    token_id = 0
    lexer_source_length = len(source)
    lexer_pos = 0
    buffer = ""
    while (lexer_pos < lexer_source_length):
        buffer = ""
        skipWhitespace()
        if (lexer_pos >= lexer_source_length):
            break
            
        c = advance()
        
        if (c == "/" and peek(0) == "/"):
            skipComment()
            continue
        
        if (c == "'"):
            c = advance()
            if (peek(0) != "'"):
                raise LexerError(f"Expected closing ' after char literal", lexer_line, lexer_column)
            advance()   # skip '
            buffer+=c
            addToken(TOKEN_LIT, buffer)
            continue
        
        if (c == '"'):
            c = advance()
            if (c == '\\'):
                esc = advance()
                if (esc == "x"):
                    h1 = advance()
                    h2 = advance()
                    buffer += chr(int(h1+h2, 16))
                if (esc == "n"):
                    buffer += '\n'
                if (esc == "t"):
                    buffer += "\t"
                if (esc == "\\"):
                    buffer += "\\"
                if (esc == "r"):
                    buffer += "\r"
            else:
                buffer += c
            
            advance()   # skip '
            addToken(TOKEN_STR, buffer)
            continue
        
        if (is_digit(c)):
            start = lexer_pos - 1
            buffer = lexer_source[start]
            
            if (buffer == "0"):
                if (peek(0) == "x" or peek(0) == "X"):
                    buffer += advance()
                    while (peek(0) and (peek(0) in "0123456789ABCDEFabcdef")):
                        buffer += advance()
                if (peek(0) == "b" or peek(0) == "B"):
                    buffer += advance()
                    while (peek(0) and (peek(0) in "01")):
                        buffer += advance()
            else:
                while (peek(0) and is_digit(peek(0))):
                    buffer += advance()
                    
            addToken(TOKEN_NUM, buffer)
            continue
        
        if (is_alpha(c)):
            buffer = c
            i = 0
            while (peek(0) and (is_alnum(peek(0)) or peek(0) == "_" or peek(0) == "*")):
                buffer += advance()
                
            find = False
            while (i < len(keywords)):
                if (buffer == keywords[i]): # в boxlang будет strcmp, который сравнвиает буфферы
                    addToken(keywords_tokens[i], buffer)
                    find = True
                    break
                i+=1
            if (find): continue
            addToken(TOKEN_IDENT, buffer)
            continue
        
        
        if (c == "=" and peek(0) == "="):
            advance()
            addToken(TOKEN_DEQ, "==")
            continue
        if (c == "<" and peek(0) == "<"):
            advance()
            addToken(TOKEN_LSHIFT, "<<")
            continue
        if (c == ">" and peek(0) == ">"):
            advance()
            addToken(TOKEN_RSHIFT, ">>")
            continue
        if (c == "!" and peek(0) == "="):
            advance()
            addToken(TOKEN_NEQ, "!=")
            continue
        if (c == "<" and peek(0) == "="):
            advance()
            addToken(TOKEN_LTE, "<=")
            continue
        if (c == ">" and peek(0) == "="):
            advance()
            addToken(TOKEN_GTE, ">=")
            continue
        
        i = 0
        find = False
        while(i < len(operators)):
            if (c == operators[i]):
                buffer = c
                addToken(operators_tokens[i], buffer)
                find = True
                break
            i+=1
        
        if (find): continue    
        
        raise LexerError(f"Unexpected character {c!r}", lexer_line, lexer_column)
    
    addToken(TOKEN_EOF, "EOF")