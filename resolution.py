
# FIRST ORDER LOGIC (FOL) RESOLUTION
# Case Study: Prove that John likes peanuts

# Literal format:
# (negation, predicate, arguments)

def is_variable(term):
    return term[0].islower()


# Apply substitution to a term
def substitute_term(term, subs):
    while term in subs:
        term = subs[term]
    return term


# Apply substitution to a literal
def substitute_literal(literal, subs):
    neg, pred, args = literal
    return (neg, pred, tuple(substitute_term(a, subs) for a in args))


# Unification algorithm
def unify(x, y, subs=None):
    if subs is None:
        subs = {}

    x = substitute_term(x, subs)
    y = substitute_term(y, subs)

    if x == y:
        return subs

    if is_variable(x):
        subs[x] = y
        return subs

    if is_variable(y):
        subs[y] = x
        return subs

    return None


# Unify two complementary literals
def unify_literals(lit1, lit2):
    neg1, pred1, args1 = lit1
    neg2, pred2, args2 = lit2

    if neg1 == neg2 or pred1 != pred2:
        return None

    if len(args1) != len(args2):
        return None

    subs = {}

    for a, b in zip(args1, args2):
        subs = unify(a, b, subs)
        if subs is None:
            return None

    return subs


# Rename variables to avoid variable clashes
def standardize(clause, count):
    mapping = {}

    for neg, pred, args in clause:
        for arg in args:
            if is_variable(arg) and arg not in mapping:
                mapping[arg] = arg + "_r" + str(count)

    return [
        (neg, pred, tuple(mapping.get(a, a) for a in args))
        for neg, pred, args in clause
    ]


# Check whether a clause is a tautology
def is_tautology(clause):
    for lit in clause:
        opposite = (not lit[0], lit[1], lit[2])
        if opposite in clause:
            return True
    return False


# Resolution algorithm
def resolve(c1, c2, count):
    c2 = standardize(c2, count)

    results = []

    for i, lit1 in enumerate(c1):
        for j, lit2 in enumerate(c2):

            subs = unify_literals(lit1, lit2)

            if subs is not None:

                remaining = (
                    c1[:i] + c1[i+1:] +
                    c2[:j] + c2[j+1:]
                )

                new_clause = [
                    substitute_literal(lit, subs)
                    for lit in remaining
                ]

                # Remove duplicate literals
                new_clause = list(dict.fromkeys(new_clause))

                if not is_tautology(new_clause):
                    results.append(new_clause)

    return results


# Display clauses
def display(clause):
    if not clause:
        return "EMPTY CLAUSE (CONTRADICTION)"

    output = []

    for neg, pred, args in clause:
        literal = pred + "(" + ",".join(args) + ")"
        output.append(("NOT " if neg else "") + literal)

    return " OR ".join(output)


# ------------------------------------------------
# KNOWLEDGE BASE - CNF CLAUSES
# ------------------------------------------------

clauses = [

    # 1. John likes all kinds of food
    [(True, "Food", ("x",)),
     (False, "Likes", ("John", "x"))],

    # 2. Apple is food
    [(False, "Food", ("Apple",))],

    # 3. Vegetables are food
    [(False, "Food", ("Vegetables",))],

    # 4. Anything anyone eats and whose eater is not killed is food
    [(True, "Eats", ("x", "y")),
     (False, "Killed", ("x",)),
     (False, "Food", ("y",))],

    # 5. Anil eats peanuts
    [(False, "Eats", ("Anil", "Peanuts"))],

    # 6. Anil is alive
    [(False, "Alive", ("Anil",))],

    # 7. Harry eats everything Anil eats
    [(True, "Eats", ("Anil", "x")),
     (False, "Eats", ("Harry", "x"))],

    # 8. Anyone alive implies not killed
    [(True, "Alive", ("x",)),
     (True, "Killed", ("x",))],

    # 9. Anyone not killed implies alive
    [(False, "Killed", ("x",)),
     (False, "Alive", ("x",))],

    # 10. Negation of the goal:
    # John does NOT like peanuts
    [(True, "Likes", ("John", "Peanuts"))]
]


# ------------------------------------------------
# APPLY RESOLUTION
# ------------------------------------------------

print("INITIAL CNF CLAUSES")
for i, clause in enumerate(clauses, 1):
    print(f"C{i}: {display(clause)}")

print("\nSTARTING RESOLUTION...\n")

count = 0
proved = False
seen = {frozenset(c) for c in clauses}

while True:
    new_clauses = []

    for i in range(len(clauses)):
        for j in range(i + 1, len(clauses)):

            count += 1

            resolvents = resolve(
                clauses[i], clauses[j], count
            )

            for clause in resolvents:

                if not clause:
                    print("Resolution produced:")
                    print("EMPTY CLAUSE (CONTRADICTION)")
                    print("\nCONCLUSION PROVED!")
                    print("John likes peanuts.")
                    proved = True
                    break

                key = frozenset(clause)

                if key not in seen:
                    seen.add(key)
                    new_clauses.append(clause)
                    print("New clause:", display(clause))

            if proved:
                break

        if proved:
            break

    if proved:
        break

    if not new_clauses:
        print("\nNo more clauses can be generated.")
        print("Conclusion could not be proved.")
        break

    clauses.extend(new_clauses)


