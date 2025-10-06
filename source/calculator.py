from lark import Lark, Tree, Token

def tree_to_list(tree: Tree):
    tree = tree.children
    for child in tree:
        if type(child) == Tree:
            tree_to_list(child)

        elif type(child) == Token:
            child = [
                child.type,
                child.value,
                child.column,
                child.line
            ]

    return tree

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
print(tree_to_list(tree))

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