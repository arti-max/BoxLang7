import sys
import os

from compiler.Preprocessor import *
from compiler.Lexer import *

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <source_file.box>")
        sys.exit(1)

    source_file = sys.argv[1]
    abs_source = os.path.abspath(source_file)
    print(f"Source file: {abs_source}")
    if not os.path.isfile(abs_source):
        print("Error: file not found.")
        sys.exit(1)

    # Системные пути
    sys_include_paths = [os.path.join(os.path.dirname(__file__), './', 'boxlang/')]
    sys_include_paths = [os.path.abspath(p) for p in sys_include_paths]
    print(f"Include paths: {sys_include_paths}")

    init_preprocessor(sys_include_paths)
    
    out = preprocess(source_file)
    parse(out)
    
    
    print(f"TOKENS: {token_types}")
    print(f"VALUES: {token_values}")

if __name__ == '__main__':
    main()