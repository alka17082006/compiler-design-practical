def parse_rule(rule, index, text, pos, grammar, depth):
    if depth > 100:
        return []

    if index == len(rule):
        return [pos]

    symbol = rule[index]
    next_positions = parse_symbol(symbol, text, pos, grammar, depth + 1)
    results = []

    for next_pos in next_positions:
        final_positions = parse_rule(rule, index + 1, text, next_pos, grammar, depth)
        for final_pos in final_positions:
            if final_pos not in results:
                results.append(final_pos)

    return results

def parse_symbol(symbol, text, pos, grammar, depth):
    if depth > 100:
        return []

    if symbol == "#":
        return [pos]

    if symbol not in grammar:
        if pos < len(text) and text[pos] == symbol:
            print(f"Match {symbol} at index {pos}")
            return [pos + 1]
        return []

    results = []
    for rule in grammar[symbol]:
        print(f"Trying {symbol} -> {rule}")
        matched_positions = parse_rule(rule, 0, text, pos, grammar, depth)
        if not matched_positions:
            print(f"Backtracking from {symbol} -> {rule}")
        else:
            for p in matched_positions:
                if p not in results:
                    results.append(p)

    return results

def read_grammar():
    try:
        n = int(input("Enter number of productions: "))
    except ValueError:
        print("Invalid number of productions.")
        return None

    if n <= 0:
        print("Number of productions must be positive.")
        return None

    grammar = {}
    print("Enter productions (example: S -> cAd):")

    for _ in range(n):
        line = input().replace(" ", "")
        if "->" not in line:
            print("Invalid production format. Use '->'.")
            return None

        lhs, rhs = line.split("->", 1)
        if not lhs or not rhs:
            print("Invalid production format.")
            return None

        for rule in rhs.split("|"):
            if not rule:
                print("Invalid empty alternative.")
                return None
            grammar.setdefault(lhs, []).append(rule)

    return grammar

def main():
    print("BACKTRACKING PARSER")
    grammar = read_grammar()
    if grammar is None:
        return

    start = next(iter(grammar))
    text = input("\nEnter input string: ").replace(" ", "")

    print("\nPARSING STEPS:")
    end_positions = parse_symbol(start, text, 0, grammar, 0)

    if len(text) in end_positions:
        print("\nACCEPTED")
    else:
        print("\nREJECTED")

if __name__ == "__main__":
    main()
