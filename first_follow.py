def calculate_first(productions):
    first_sets = {nt: set() for nt in productions}
    changed = True
    while changed:
        changed = False
        for nt, rules in productions.items():
            for rule in rules:
                nullable = True
                for symbol in rule:
                    symbols_first = first_sets[symbol] if symbol in productions else {symbol}
                    before = len(first_sets[nt])
                    first_sets[nt].update(symbols_first - {"#"})
                    if len(first_sets[nt]) != before:
                        changed = True
                    if "#" not in symbols_first:
                        nullable = False
                        break
                if nullable and "#" not in first_sets[nt]:
                    first_sets[nt].add("#")
                    changed = True
    return first_sets

def calculate_follow(productions, first_sets, start_symbol):
    follow_sets = {nt: set() for nt in productions}
    follow_sets[start_symbol].add("$")
    changed = True
    while changed:
        changed = False
        for nt, rules in productions.items():
            for rule in rules:
                for i, symbol in enumerate(rule):
                    if symbol not in productions:
                        continue
                    first_remaining = set()
                    nullable = True
                    for s in rule[i + 1:]:
                        s_first = first_sets[s] if s in productions else {s}
                        first_remaining.update(s_first - {"#"})
                        if "#" not in s_first:
                            nullable = False
                            break
                    before = len(follow_sets[symbol])
                    follow_sets[symbol].update(first_remaining)
                    if nullable:
                        follow_sets[symbol].update(follow_sets[nt])
                    if len(follow_sets[symbol]) != before:
                        changed = True
    return follow_sets

def read_grammar():
    try:
        n = int(input("Enter number of productions: "))
    except ValueError:
        print("Invalid number of productions.")
        return None
    if n <= 0:
        print("Number of productions must be positive.")
        return None
    productions = {}
    print("Enter productions (example: E -> TR | #):")
    for _ in range(n):
        line = input().replace(" ", "")
        if "->" not in line:
            print("Invalid production format. Use '->'.")
            return None
        nt, rhs = line.split("->", 1)
        if not nt or not rhs:
            print("Invalid production format.")
            return None
        for rule in rhs.split("|"):
            if not rule:
                print("Invalid empty alternative.")
                return None
            productions.setdefault(nt, []).append(rule)
    return productions

def main():
    productions = read_grammar()
    if productions is None:
        return
    start_symbol = next(iter(productions))
    first_sets = calculate_first(productions)
    follow_sets = calculate_follow(productions, first_sets, start_symbol)
    print("\nFIRST SETS")
    for nt in productions:
        print(f"FIRST({nt}) = {{ {', '.join(sorted(first_sets[nt]))} }}")
    print("\nFOLLOW SETS")
    for nt in productions:
        print(f"FOLLOW({nt}) = {{ {', '.join(sorted(follow_sets[nt]))} }}")

if __name__ == "__main__":
    main()
