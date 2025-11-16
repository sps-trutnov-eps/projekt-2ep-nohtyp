from lark import Lark, Transformer

grammar = r"""
    start: (command_line | text_line)+

    command_line: "#" COMMAND arguments?
    arguments: /[^\n#]+/

    text_line: /[^\n#]+/

    COMMAND: /[a-zA-Z_][a-zA-Z0-9_]*/

    %import common.WS
    %ignore WS
"""

#globalni variables
global functions_c
functions_c = ["""#include <stdio.h>

int main() {
"""]

global run_available_commands
run_available_commands = [
    "print"
]

global let_available_commands
let_available_commands = [
    "int", "str", "bool"
]

global braket_count
braket_count = 0

global logical_operators
logical_operators = [
    "and", "or"
]

#definované funkce
def write_to_file(file_path, writing): #zapise do souboru
    with open(file_path, "w") as file:
        file.write(writing)

def read_a_file(file_path): #precte ze souboru
    with open(file_path, "r") as file:
        read_file = file.read()
        return read_file

def check_brakets(args):
    global braket_count

    loop_count = 0

    if all(args[-1][0] == c == "$" for c in args[-1]) and braket_count != len(args[-1]):
        loop_count = braket_count - len(args[-1])

    if all(args[-1][0] == c == "$" for c in args[-1]) and braket_count == len(args[-1]):
        return args[:-1]

    elif (not all(args[-1][0] == c for c in args[-1]) and braket_count > 0):
        loop_count = braket_count

    if loop_count > 0:
        for i in range(loop_count):
            functions_c[0] += "\n}"
            braket_count -= 1

    return args

def command_let(args): #pro definovani promennych
    args = check_brakets(args)

    for command in let_available_commands:
        if args[-3].strip("()") == command:
            if args[-2] == "<-":
                value = args[:-3]
                functions_c[0] += "\n"
                functions_c[0] += (args[-3].replace("(", "").replace(")", "") + " " + args[-1] + "=" + "".join(value) + ";")

def command_run(args): #pro veci bez definovani promene
    args = check_brakets(args)

    for command in run_available_commands:
        if args[-1].strip("()") == command:
            args_2 = args
            args_2.remove(args[-1])

            functions_c[0] += "\n"
            functions_c[0] += command + "(" + ",".join(args_2) + ");"

    # runs a function, function name is last argument

def command_dif(args):
    global braket_count

    args = check_brakets(args)

    porovnani = {
        "<-->": "==",
        "-->>": "<",
        "<<--": ">",
        "<->>": "<=",
        "<<->": ">=",
        "-><-": "!=",
        "AND":  "&&",
        "OR":   "||"
    }

    if args[-2].strip("()") != "for":

        znamenko = porovnani[args[1].strip("()")]
        logickej_operator = ""

        if len(args) > 5:
            logickej_operator = porovnani[args[3]]

    if args[-2].strip("()") == "if":
        args_if = args[:-1]
        args_if.remove(args_if[-1])
        multi_if = False

        functions_c[0] += "\n"
        functions_c[0] += "if "

        print(args_if)

        while len(args_if) > 0:
            if len(args_if) <= 3:
                if multi_if == False:
                    functions_c[0] += "(" + args_if[0] + " " + znamenko + " " + args_if[2] + ") {"
                    args_if = []

                elif multi_if:
                    functions_c[0] += "(" + args_if[0] + " " + znamenko + " " + args_if[2] + ")) {"
                    args_if = []
                    multi_if = False

            elif len(args_if) >= 4:
                functions_c[0] += "((" + args_if[0] + " " + znamenko + " " + args_if[2] + ") " + logickej_operator + " "

                args_if.remove(args_if[0]) #1.arg
                args_if.remove(args_if[0]) #znamenko
                args_if.remove(args_if[0]) #2.arg
                args_if.remove(args_if[0]) #logickej operator

                multi_if = True
        
        braket_count += 1

    elif args[-2].strip("()") == "for":
        functions_c[0] += "\n"
        functions_c[0] += "for "

        c_args = ""

        functions_c[0] += "("

        for arg in args[:-2]:
            if arg in porovnani:
                arg = porovnani[arg]

            functions_c[0] += arg

        functions_c[0] += " {\n"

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

text = read_a_file("source/text.yp")

process_text(text)

for i in range(len(functions_c) - 1):
    write_to_file("source/test.c", functions_c[i + 1] + "\n}")
write_to_file("source/test.c", functions_c[0] + "\n}")
