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

def write_to_file(file_path, writing):
    with open(file_path, "w") as file:
        file.write(writing)

def read_a_file(file_path):
    with open(file_path, "r") as file:
        read_file = file.read()
        return read_file

def command_let(args):
    print(args)
    for command in let_available_commands:
        if args[-1] == command:
            args_2 = args
            args_2.remove(args[-1])

            args_3 = args_2
            args_2.remove(args_2[-2], args[-1])

            if args_2[-2] == "<-":
                functions_c[0] += "\n"
                functions_c[0] += (args_2[-3].replace("(", "").replace(")", "") + " " + args_2[-1] + "=" + args_3 + ";") #možnej problém s args 3,

def command_run(args):
    for i in run_available_commands:
        if args[-1] == i:
            args_2 = args
            args_2.remove(args[-1])
            functions_c[0] += "\n"
            functions_c[0] += run_available_commands[i] + "(" + ",".join(args_2) + ");"

    # runs a function, function name is last argument

def error(args):
    print(args)

class CommandProcessor(Transformer):
    def command_line(self, items):
        command = str(items[0])
        args = str(items[1]).strip().split() if len(items) > 1 else ""
        self.run_command(command, args)

    def run_command(self, command, args):
        actions = {
            "let": command_let,
            "run": command_run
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
