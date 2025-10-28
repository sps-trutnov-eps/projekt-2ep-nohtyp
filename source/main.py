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

global dif_available_commands
dif_available_commands = [
    "if", "for", "while"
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

def command_let(args): #pro definovani promennych
    for command in let_available_commands:
        if args[-3].strip("()") == command:
            if args[-2] == "<-":
                value = args[:-3]
                functions_c[0] += "\n"
                functions_c[0] += (args[-3].replace("(", "").replace(")", "") + " " + args[-1] + "=" + "".join(value) + ";") #možnej problém s args 3,

def command_run(args): #pro veci bez definovani promene
    for command in run_available_commands:
        if args[-1].strip("()") == command:
            args_2 = args
            args_2.remove(args[-1])

            functions_c[0] += "\n"
            functions_c[0] += command + "(" + ",".join(args_2) + ");"

    # runs a function, function name is last argument

def command_dif(args): #if
    global braket_count
    for command in dif_available_commands:
        if args[-2].strip("()") == "if" and command == args[-2].strip("()"): #if statement
            args_if = args
            args_if.remove(args[-1])
            args_if.remove(args[-1])

            #znamenko prevadec
            znamenko = ""
            if args[1].strip("()") == "<-->":
                znamenko = "=="

            elif args[1].strip("()") == "-->>":
                znamenko = "<"

            elif args[1].strip("()") == "<<--":
                znamenko = ">"

            elif args[1].strip("()") == "<->>":
                znamenko = "<="

            elif args[1].strip("()") == "-->>":
                znamenko = ">="

            elif args[1].strip("()") == "-><-":
                znamenko = "!="

            #logical operator prekladac
            logickej_operator = ""
            if args[1] == "and":
                logickej_operator = "&&"
            
            elif args[1] == "or":
                logickej_operator = "||"

            functions_c[0] += "\n"
            functions_c[0] += "if (" + args_if[0] + " " + znamenko + " " + args_if[2] + ") {"
            braket_count += 1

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

# Test input
text = read_a_file("source/text.yp")

process_text(text)

#zapisovani do souboru
for i in range(len(functions_c) - 1):
    write_to_file("source/test.c", functions_c[i + 1] + "\n}")
write_to_file("source/test.c", functions_c[0] + "\n}")
