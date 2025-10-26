from lark import Lark, Tree, Token


def tree_to_list(tree):
    if isinstance(tree, Tree):
        return [tree.data] + [tree_to_list(child) for child in tree.children]
    elif isinstance(tree, Token):
        return [tree.type, tree.value, tree.column, tree.line]

parser = Lark(
'''
start: expr

?expr: term
     | expr "+" term   -> add
     | expr "-" term   -> sub

?term: factor
     | term "*" factor -> mul
     | term "/" factor -> div

?factor: NUMBER           -> number
       | WORD             -> variable
       | "-" factor       -> neg
       | "(" expr ")"

WORD: /[a-zA-Z_][a-zA-Z0-9_]*/

%import common.NUMBER
%import common.WS
%ignore WS

''')

tree = parser.parse("-3 + x_s2 - 2 + (25 * 3 + 23)")

tree_list = [line.strip() for line in tree.pretty().splitlines()]

print(tree_list)

'''

tree = Tree(
    Token(
        'RULE',
        'start'
        ),

    [Tree(
        'add',
        [Tree(
            'sub',
            [Tree(
                'add',
                [Tree(
                    'neg',
                    [Tree(
                        'number',
                        [Token(
                            'NUMBER',
                            '3'
                        )]
                    )]
                ),
                Tree(
                    'variable',
                    [Token(
                        'WORD',
                        'x_s2'
                    )]
                )
            ]),
            Tree(
                'number',
                [Token(
                    'NUMBER',
                    '2'
                )]
            )
        ]),
        Tree(
            'add',
            [Tree(
                'mul',
                [Tree('number',
                    [Token(
                        'NUMBER',
                        '25'
                    )]
                ),
                Tree(
                    'number',
                    [Token(
                        'NUMBER',
                        '3')]
                    )]
                ),
                Tree(
                    'number',
                    [Token(
                        'NUMBER',
                        '23'
                    )]
                )
            ]
        )]
    )]
)

'''
