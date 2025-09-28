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

def command_let(args):
    print(f"{args}")

class CommandProcessor(Transformer):
    def command_line(self, items):
        command = str(items[0])
        args = str(items[1]) if len(items) > 1 else ""
        self.run_command(command, args)

    def run_command(self, command, args):
        actions = {
            "let": command_let
        }
        func = actions.get(command, lambda arg: print(f"Unknown command '#{command}'"))
        func(args)

    def text_line(self, _):
        print("syntax error")

parser = Lark(grammar, parser="lalr")

def process_text(text):
    tree = parser.parse(text)
    processor = CommandProcessor()
    processor.transform(tree)

# Test input
text = """
asd asd
#let idk
#unknown should not crash
#let
"""

process_text(text)

