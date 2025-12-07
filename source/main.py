from lark import Lark, Transformer
import os
import sys
import subprocess
import platform

windows = False

if platform.system() == "Windows":
    windows = True

grammar = r"""
    start: (command_line | text_line)+

    command_line: "#" COMMAND arguments?
    arguments: /[^\n#]+/

    text_line: /[^\n#]+/

    COMMAND: /[a-zA-Z_][a-zA-Z0-9_]*/

    %import common.WS
    %ignore WS
"""

global functions_c
global functions
global function_pointer
global buffer_count
global funkce
funkce = False

functions = 0
function_pointer = 0
buffer_count = 0

functions_c = ["""
int main() {
"""]

if windows:
    functions_c = ["""
int main() {
"""]
    
if not windows:
    functions_c.append("""#include <stdio.h>
#include <string.h>

#define str char*

#define bool int

#define true 1
#define false 0

#define True 1
#define False 0

#define print(x) _Generic((x), \\
    int: print_int, \\
    char*: print_str \\
)(x)

void print_int(int x) { printf("%d", x); }
void print_str(char *x) { printf("%s", x); }

str input(str s, str buffer) {
    print(s);
    fgets(buffer, sizeof(buffer), stdin);
    buffer[strcspn(buffer, "\\n")] = 0;
    return buffer;
}
""")

if windows:
    functions_c.append("""#include <stdio.h>
#include <string.h>

#define str char*

#define bool int

#define true 1
#define false 0

#define True 1
#define False 0

#define print(x) _Generic((x), \\
    int: print_int, \\
    char*: print_str \\
)(x)

void print_int(int x) { printf("%d", x); }
void print_str(char *x) { printf("%s", x); }

str input(str s, str buffer, size_t buffer_size) {
    print(s);
    fgets(buffer, buffer_size, stdin);
    buffer[strcspn(buffer, "\\n")] = 0;
    return buffer;
}
""")

global run_available_commands
run_available_commands = [
    "print", "update", "fDONE", "return"
]

global let_available_commands
let_available_commands = [
    "int", "str", "bool", "input"
]

global braket_count
braket_count = 0

global logical_operators
logical_operators = [
    "and", "or"
]

def generate_comparison(arg1, symbol, arg2):
    if (arg1.startswith('"') or arg2.startswith('"') or 
        arg1.endswith('_str') or arg1.startswith('hrac_') or 
        arg1.startswith('vstup') or arg2.startswith('vstup')):
        if symbol == "==":
            return f"(strcmp({arg1}, {arg2}) == 0)"
        elif symbol == "!=":
            return f"(strcmp({arg1}, {arg2}) != 0)"
    return f"({arg1} {symbol} {arg2})"

def read_a_file(file_path):
    with open(file_path, "r") as file:
        read_file = file.read()
        return read_file

def check_brakets(args):
    global braket_count

    if all(args[-1][0] == c == "$" for c in args[-1]):
        braket_count -= len(args[-1])
        functions_c[function_pointer] += "\n}" * len(args[-1])

    if all(args[-1][0] == c == "$" for c in args[-1]) and braket_count == len(args[-1]):
        return args[:-1]

    return args

def command_let(args):
    global functions
    global function_pointer
    global buffer_count
    global funkce

    better_args = args.copy()
    if all(args[-1][0] == c == "$" for c in args[-1]):
        better_args = args[:-1].copy()

    for command in let_available_commands:
        if better_args[-3].strip("()") == command and better_args[-3].strip("()") != "input":
            if better_args[-2] == "<-":
                value = better_args[:-3]
                functions_c[function_pointer] += "\n"
                functions_c[function_pointer] += (better_args[-3].replace("(", "").replace(")", "") + " " + better_args[-1] + "=" + "".join(value) + ";")
            
        elif better_args[-3].strip("()") == "input":
            if better_args[-2] == "<-":
                better_args_2 = better_args
                better_args_2.remove(better_args[-2])
                better_args_2.remove(better_args[-2])

                better_args_3 = better_args_2.copy()
                better_args_3.remove(better_args_3[-1])

                buffer_count += 1
                if funkce == True:
                    if not windows:
                        functions_c[function_pointer] += "\n"
                        functions_c[function_pointer] += f"char buffer{buffer_count}[1024];\n"
                        functions_c[function_pointer] += "str " + better_args_2[-1] + " = input(" + " ".join(better_args_3) + f", buffer{buffer_count});"
                    
                    else:
                        functions_c[function_pointer] += "\n"
                        functions_c[function_pointer] += f"char buffer{buffer_count}[1024];\n"
                        functions_c[function_pointer] += "str " + better_args_2[-1] + " = input(" + " ".join(better_args_3) + f", buffer{buffer_count}, sizeof(buffer{buffer_count}));"

                else:
                    if not windows:
                        functions_c[function_pointer] += "\n"
                        functions_c[function_pointer] += f"char buffer{buffer_count}[1024];\n"
                        functions_c[function_pointer] += "str " + better_args_2[-1] + " = input(" + " ".join(better_args_3) + f", buffer{buffer_count});"
                    
                    else:
                        functions_c[function_pointer] += "\n"
                        functions_c[function_pointer] += f"char buffer{buffer_count}[1024];\n"
                        functions_c[function_pointer] += "str " + better_args_2[-1] + " = input(" + " ".join(better_args_3) + f", buffer{buffer_count}, sizeof(buffer{buffer_count}));"

    if len(better_args) >= 4 and better_args[-4][0] == 'f' and better_args[-1] == ":":
        function_pointer = functions + 1

        better_args_2 = better_args.copy()

        better_args_2.remove(better_args_2[-1])
        better_args_2.remove(better_args_2[-2])

        for i in range(len(better_args_2)):
            better_args_2[i] = better_args_2[i].replace("(", "").replace(")", "")
        better_args_2[-2] = better_args_2[-2].replace("f", "")

        functions_c.append("\n")
        functions_c[functions + 1] += better_args_2[-2] + " " + better_args_2[-1] + "("

        input_variables = better_args_2.copy()
        input_variables.remove(input_variables[-1])
        input_variables.remove(input_variables[-1])

        length_input_variables = -(len(input_variables))

        while length_input_variables < 0:
            functions_c[functions + 1] += input_variables[length_input_variables + 1] + " "
            length_input_variables += 1
        functions_c[functions + 1] += ") {"

        run_available_commands.append(better_args_2[-1])
        functions += 1
        funkce = True

    args = check_brakets(args)

def command_run(args):
    global function_pointer
    global funkce

    better_args = args.copy()
    if all(args[-1][0] == c == "$" for c in args[-1]):
        better_args = args[:-1].copy()

    for command in run_available_commands:
        if better_args[-1].strip("()") == command and better_args[-1].strip("()") != "update" and better_args[-1].strip("()") != "fDONE":
            better_args_2 = better_args
            better_args_2.remove(better_args[-1])

            functions_c[function_pointer] += "\n"
            functions_c[function_pointer] += command + "(" + " ".join(better_args_2) + ");"

        elif better_args[-1].strip("()") == command and better_args[-1].strip("()") == "update":
            args_2 = better_args
            args_2.remove(better_args[-1])

            functions_c[function_pointer] += "\n"
            functions_c[function_pointer] += "".join(args_2) + ";"

        elif better_args[-1].strip("()") == command and better_args[-1].strip("()") == "fDONE":
            functions_c[functions] += "\n}"
            function_pointer = 0
            funkce = False

    args = check_brakets(args)

def command_dif(args):
    global braket_count
    global function_pointer
    global funkce

    better_args = args.copy()
    if all(args[-1][0] == c == "$" for c in args[-1]):
        better_args = args[:-1].copy()

    compare = {
        "<-->": "==",
        "-->>": "<",
        "<<--": ">",
        "<->>": "<=",
        "<<->": ">=",
        "-><-": "!=",
        "AND":  "&&",
        "OR":   "||"
    }

    if better_args[-2].strip("()") != "for":

        symbol = compare[better_args[1].strip("()")]
        logic_operator = ""

        if len(better_args) > 5:
            logic_operator = compare[better_args[3]]

    if better_args[-2].strip("()") == "if":
        better_args_if = better_args[:-1]
        better_args_if.remove(better_args_if[-1])
        multi_if = False

        functions_c[function_pointer] += "\n"
        functions_c[function_pointer] += "if "

        while len(better_args_if) > 0:
            if funkce:
                if len(better_args_if) <= 3:
                    if multi_if == False:
                        functions_c[function_pointer] += generate_comparison(better_args_if[0], symbol, better_args_if[2]) + " {"
                        better_args_if = []

                    elif multi_if:
                        functions_c[function_pointer] += generate_comparison(better_args_if[0], symbol, better_args_if[2]) + ") {"
                        better_args_if = []
                        multi_if = False

                elif len(better_args_if) >= 4:
                    functions_c[function_pointer] += "(" + generate_comparison(better_args_if[0], symbol, better_args_if[2]) + " " + logic_operator + " "

                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])

                    multi_if = True

            if funkce == False:
                if len(better_args_if) <= 3:
                    if multi_if == False:
                        functions_c[0] += generate_comparison(better_args_if[0], symbol, better_args_if[2]) + " {"
                        better_args_if = []

                    elif multi_if:
                        functions_c[0] += generate_comparison(better_args_if[0], symbol, better_args_if[2]) + ") {"
                        better_args_if = []
                        multi_if = False

                elif len(better_args_if) >= 4:
                    functions_c[0] += "(" + generate_comparison(better_args_if[0], symbol, better_args_if[2]) + " " + logic_operator + " "

                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])

                    multi_if = True

        braket_count += 1

    if better_args[-2].strip("()") == "while":
        better_args_if = better_args[:-1]
        better_args_if.remove(better_args_if[-1])
        multi_while = False

        functions_c[function_pointer] += "\n"
        functions_c[function_pointer] += "while "

        while len(better_args_if) > 0:
            if funkce:
                if len(better_args_if) <= 3:
                    if multi_while == False:
                        functions_c[function_pointer] += generate_comparison(better_args_if[0], symbol, better_args_if[2]) + " {"
                        better_args_if = []

                    elif multi_while:
                        functions_c[function_pointer] += generate_comparison(better_args_if[0], symbol, better_args_if[2]) + ") {"
                        better_args_if = []
                        multi_while = False

                elif len(better_args_if) >= 4:
                    functions_c[function_pointer] += "(" + generate_comparison(better_args_if[0], symbol, better_args_if[2]) + " " + logic_operator + " "

                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])

                    multi_while = True

            if funkce == False:
                if len(better_args_if) <= 3:
                    if multi_while == False:
                        functions_c[0] += generate_comparison(better_args_if[0], symbol, better_args_if[2]) + " {"
                        better_args_if = []

                    elif multi_while:
                        functions_c[0] += generate_comparison(better_args_if[0], symbol, better_args_if[2]) + ") {"
                        better_args_if = []
                        multi_while = False

                elif len(better_args_if) >= 4:
                    functions_c[0] += "(" + generate_comparison(better_args_if[0], symbol, better_args_if[2]) + " " + logic_operator + " "

                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])
                    better_args_if.remove(better_args_if[0])

                    multi_while = True

        braket_count += 1

    elif better_args[-2].strip("()") == "for":
        functions_c[function_pointer] += "\n"
        functions_c[function_pointer] += "for "

        c_better_args = ""

        for arg in better_args[:-2]:
            if arg in compare:
                arg = compare[arg]

            if funkce:
                functions_c[function_pointer] += arg + ' '

            if funkce == False:
                functions_c[0] += arg + ' '

        if funkce:
            functions_c[function_pointer] += " {"

        if funkce == False:
            functions_c[0] += " {"

        braket_count += 1

    args = check_brakets(args)

def compile_and_run(c_file_path, output_name):
    folder_with_c = os.path.dirname(os.path.abspath(c_file_path))
    file_name = os.path.basename(c_file_path)

    exe_path = os.path.join(folder_with_c, output_name)

    compile_cmd = ["gcc", file_name, "-o", exe_path]

    if windows:
        compile_cmd = ["gcc", "-g", file_name, "-o", exe_path]

    compile_result = subprocess.run(compile_cmd, capture_output=True, text=True, cwd=folder_with_c)

    print("GCC return code:", compile_result.returncode)
    print("GCC stdout:", compile_result.stdout)
    print("GCC stderr:", compile_result.stderr)

    if compile_result.returncode != 0:
        return {
            "compile_success": False,
            "compile_stdout": compile_result.stdout,
            "compile_stderr": compile_result.stderr
        }

    p = subprocess.Popen(
        exe_path,
        stdin=sys.stdin,
        stdout=sys.stdout,
        stderr=sys.stderr
    )

    p.wait()

def error(args):
    print(args)

class CommandProcessor(Transformer):
    def command_line(self, items):
        command = str(items[0])
        args = str(items[1].children[0]).strip().split() if len(items) > 1 else ""
        self.run_command(command, args)

    def run_command(self, command, args):
        actions = {
            "let": command_let,
            "run": command_run,
            "dif": command_dif
        }
        func = actions.get(command, lambda arg: error(f"Unknown command '#{command}'"))
        func(args)

    def text_line(self, _):
        error("syntax error")

parser = Lark(grammar, parser="lalr")

def process_text(text):
    tree = parser.parse(text)
    processor = CommandProcessor()
    processor.transform(tree)

input_file_path = input("Cesta k .yp souboru: ")
text = read_a_file(input_file_path)

process_text(text)

with open("source/text.c", "w") as file:
    for i in range(len(functions_c) - 1):
        file.write(functions_c[i + 1] + "\n")
    file.write(functions_c[0] + ("\n}" * (braket_count + 1)))

output_file_name = input("Název výstupního souboru: ")
print(compile_and_run("source/text.c", output_file_name))