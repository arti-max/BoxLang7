import os

# ----------------------------------------------------------------------
# Глобальное состояние
# ----------------------------------------------------------------------
defines = {}
include_paths = []
compilation_units = []          # (абсолютный_путь, тип: 'source' или 'bxc')
skip_stack = []                 # стек пропуска $ifdef/$ifndef (общий внутри одного файла)
included_files_per_file = set() # файлы, уже включённые в текущий обрабатываемый файл
preprocess_result: str = ""
# ----------------------------------------------------------------------

def init_preprocessor(sys_include_paths=None):
    global defines, include_paths, compilation_units, skip_stack, preprocess_result
    defines = {}
    include_paths = sys_include_paths if sys_include_paths else []
    compilation_units = []
    skip_stack.append(False)

def preprocess(filename:str = ""):
    global defines, include_paths, compilation_units, skip_stack, preprocess_result
    with open(filename, "r") as f:
        for line in f:
            line = line.strip();
            if (line.startswith("$incl")):
                processInclude(line)
            elif (line.startswith("$define")):
                processDEFINE(line)
            elif (line.startswith("$ifndef")):
                processIFNDEF(line)
            elif (line.startswith("$endif")):
                processENDIF(line)
            elif (line.startswith("$ifdef")):
                processIFDEF(line)
            else:
                if (skip_stack[len(skip_stack)-1] == False):
                    preprocess_result += f"{line}\n"
            
    return preprocess_result
            
def processInclude(line):
    global defines, include_paths, compilation_units, skip_stack, preprocess_result
    parts = line.split()
    if (parts[1].startswith("<")):
        filename = (parts[1])[1:len(parts[1])-1]
        dir = f"{include_paths[0]}\\{filename}.bxh"
        compilation_units.append(f"{dir[:-4]}.bxc")
        preprocess(dir)
    else:
        pass
    
def processIFNDEF(line):
    global defines, include_paths, compilation_units, skip_stack, preprocess_result
    parts = line.split()
    if (parts[1] in defines):
        skip_stack.append(True)
    else:
        skip_stack.append(False)
        
        
def processIFDEF(line):
    global defines, include_paths, compilation_units, skip_stack, preprocess_result
    parts = line.split()
    if (parts[1] in defines):
        skip_stack.append(False)
    else:
        skip_stack.append(True)
        
def processENDIF(line):
    global defines, include_paths, compilation_units, skip_stack, preprocess_result
    parts = line.split()
    if (len(skip_stack)>1):
        skip_stack.pop()   

def processDEFINE(line):
    global defines, include_paths, compilation_units, skip_stack, preprocess_result
    parts = line.split()
    if (len(parts)>2):
        defines[parts[1]] = line[len(parts[0])+len(" ")+len(parts[1])+len(" "):]
    else:
        defines[parts[1]] = ""
    # print(defines)