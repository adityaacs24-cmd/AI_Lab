# First Order Logic to CNF

from itertools import count

variables = count(1)
skolem = count(1)


# 1. Eliminate implications and biconditionals
def eliminate(f):
    op = f[0]

    if op == 'implies':
        a, b = eliminate(f[1]), eliminate(f[2])
        return ('or', ('not', a), b)

    if op == 'iff':
        return eliminate(('and',
                          ('implies', f[1], f[2]),
                          ('implies', f[2], f[1])))

    if op in ('and', 'or'):
        return (op, eliminate(f[1]), eliminate(f[2]))

    if op == 'not':
        return ('not', eliminate(f[1]))

    if op in ('forall', 'exists'):
        return (op, f[1], eliminate(f[2]))

    return f


# 2. Move negations inward
def move_not(f, neg=False):
    op = f[0]

    if op == 'not':
        return move_not(f[1], not neg)

    if op in ('and', 'or'):
        if neg:
            op = 'or' if op == 'and' else 'and'
        return (op, move_not(f[1], neg),
                    move_not(f[2], neg))

    if op in ('forall', 'exists'):
        if neg:
            op = 'exists' if op == 'forall' else 'forall'
        return (op, f[1], move_not(f[2], neg))

    return ('not', f) if neg else f


# 3, 4, 5. Standardize, Skolemize and drop quantifiers
def skolemize(f, env=None, universal=()):
    if env is None:
        env = {}

    op = f[0]

    if op == 'forall':
        v = 'v' + str(next(variables))

        return skolemize(f[2],
                         {**env, f[1]: v},
                         universal + (v,))

    if op == 'exists':
        s = 'S' + str(next(skolem))

        if universal:
            s = s + '(' + ', '.join(universal) + ')'

        return skolemize(f[2],
                         {**env, f[1]: s},
                         universal)

    if op in ('and', 'or', 'not'):
        return (op,) + tuple(
            skolemize(a, env, universal) for a in f[1:]
        )

    return (op,) + tuple(env.get(a, a) for a in f[1:])


# 6. Distribute OR over AND
def distribute(f):
    op = f[0]

    if op == 'and':
        return distribute(f[1]) + distribute(f[2])

    if op == 'or':
        left = distribute(f[1])
        right = distribute(f[2])

        return [a + b for a in left for b in right]

    return [[f]]


# Convert literal to readable form
def display(f):
    if f[0] == 'not':
        return '¬' + display(f[1])

    return f[0] + '(' + ', '.join(f[1:]) + ')'


def to_cnf(f):
    f = eliminate(f)
    f = move_not(f)
    f = skolemize(f)
    return distribute(f)


# Input FOL statement
statement = (
    'forall', 'x',
    ('implies', ('Person', 'x'),
        ('exists', 'y',
            ('and', ('Heart', 'y'), ('Has', 'x', 'y'))
        )
    )
)

cnf = to_cnf(statement)

print("CNF:")
print(' ∧ '.join(
    '(' + ' ∨ '.join(display(lit) for lit in clause) + ')'
    for clause in cnf
))