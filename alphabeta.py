# Alpha-Beta Pruning

def alpha_beta(node, alpha, beta, maximizing):

    # Terminal node
    if isinstance(node, int):
        return node

    if maximizing:
        best = float('-inf')

        for child in node:
            value = alpha_beta(child, alpha, beta, False)
            best = max(best, value)
            alpha = max(alpha, best)

            if alpha >= beta:
                break

    else:
        best = float('inf')

        for child in node:
            value = alpha_beta(child, alpha, beta, True)
            best = min(best, value)
            beta = min(beta, best)

            if alpha >= beta:
                break

    return best


# Game tree
tree = [
    [[10, 9], [14, 18]],
    [[5, 4], [50, 3]]
]

result = alpha_beta(tree, float('-inf'), float('inf'), True)

print("Optimal value:", result)