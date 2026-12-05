"""Lab 8: prove Likes(John, Peanuts) by resolution by refutation.

The slides use function-free rules. We can therefore instantiate their
variables with the constants in the example before doing resolution.
"""

from collections import deque
from itertools import product


# Each pair means: if every literal in the body holds, the head holds.
# An empty body is a fact. "~" means logical negation.
RULES = [
    ("Likes John ?x", ("Food ?x",)),
    ("Food Apple", ()),
    ("Food Vegetables", ()),
    ("Food ?y", ("Eats ?x ?y", "~Killed ?x")),
    ("Eats Anil Peanuts", ()),
    ("Alive Anil", ()),
    ("Eats Harry ?x", ("Eats Anil ?x",)),
    ("Alive ?x", ("~Killed ?x",)),
    ("~Killed ?x", ("Alive ?x",)),
]


def negate(literal):
    return literal[1:] if literal.startswith("~") else "~" + literal


def show_clause(literals):
    return " OR ".join(literals) or "[] (empty clause)"


def ground_rules(rules, query):
    """Generate ground instances, using one binding per variable per rule."""
    atoms = [query]
    for head, body in rules:
        atoms.extend((head, *body))
    constants = sorted({arg for atom in atoms for arg in atom.split()[1:]
                        if not arg.startswith("?")})

    for head, body in rules:
        atoms = [head, *body]
        variables = sorted({arg for atom in atoms for arg in atom.split()[1:]
                            if arg.startswith("?")})
        for values in product(constants, repeat=len(variables)):
            binding = dict(zip(variables, values))
            instance = [" ".join(binding.get(word, word) for word in atom.split())
                        for atom in atoms]
            # A AND B -> H has the clause H OR ~A OR ~B.
            yield instance[0], tuple(negate(atom) for atom in instance[1:])


def prove(query, rules):
    """Search for a refutation of a ground query using the lab rules."""
    clauses = list(ground_rules(rules, query))
    start = (negate(query),)
    queue = deque([(start, [])])
    seen = {start}

    while queue:
        current, proof = queue.popleft()
        if not current:
            return proof

        # Cancel the first literal against a complementary rule head.
        for head, rest in clauses:
            if head != negate(current[0]):
                continue
            result = tuple(dict.fromkeys(rest + current[1:]))
            if result not in seen:
                seen.add(result)
                step = ((head, *rest), result)
                queue.append((result, proof + [step]))
    return None


if __name__ == "__main__":
    query = "Likes John Peanuts"
    print("Negated query:", negate(query))
    proof = prove(query, RULES)
    if proof is None:
        print("No proof found.")
    else:
        for clause, result in proof:
            print("Resolve with:", show_clause(clause))
            print("     Result:", show_clause(result))
        print("Proved: John likes peanuts.")
