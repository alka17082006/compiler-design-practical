def is_nt(symbol, grammar):
    return symbol in grammar

def calculate_first(grammar):
    first = {nt: set() for nt in grammar}
    changed = True
    while changed:
        changed = False
        for A, rules in grammar.items():
            for rule in rules:
                nullable = True
                for symbol in rule:
                    current = first[symbol] if is_nt(symbol, grammar) else {symbol}
                    before = len(first[A])
                    first[A].update(current - {"#"})
                    if len(first[A]) != before:
                        changed = True
                    if "#" not in current:
                        nullable = False
                        break
                if nullable and "#" not in first[A]:
                    first[A].add("#")
                    changed = True
    return first

def calculate_follow(grammar, first, start):
    follow = {nt: set() for nt in grammar}
    follow[start].add("$")
    changed = True
    while changed:
        changed = False
        for A, rules in grammar.items():
            for rule in rules:
                for i, B in enumerate(rule):
                    if not is_nt(B, grammar):
                        continue
                    nullable = True
                    for symbol in rule[i + 1:]:
                        current = first[symbol] if is_nt(symbol, grammar) else {symbol}
                        before = len(follow[B])
                        follow[B].update(current - {"#"})
                        if len(follow[B]) != before:
                            changed = True
                        if "#" not in current:
                            nullable = False
                            break
                    if nullable:
                        before = len(follow[B])
                        follow[B].update(follow[A])
                        if len(follow[B]) != before:
                            changed = True
    return follow

def first_of_string(string, grammar, first):
    result = set()
    nullable = True
    for symbol in string:
        current = first[symbol] if is_nt(symbol, grammar) else {symbol}
        result.update(current - {"#"})
        if "#" not in current:
            nullable = False
            break
    if nullable:
        result.add("#")
    return result

def create_table(grammar, first, follow):
    table = {}
    for A, rules in grammar.items():
        for rule in rules:
            rule_first = first_of_string(rule, grammar, first)
            for terminal in rule_first - {"#"}:
                key = (A, terminal)
                if key in table and table[key] != rule:
                    print("Grammar is NOT LL(1): conflict detected.")
                    return None
                table[key] = rule
            if "#" not in rule_first:
                continue
            for terminal in follow[A]:
                key = (A, terminal)
                if key in table and table[key] != rule:
                    print("Grammar is NOT LL(1): conflict detected.")
                    return None
                table[key] = rule
    return table

def parse_string(start, string, grammar, table):
    stack = ["$", start]
    string = string.replace(" ", "") + "$"
    index = 0
    print("\nStack\t\tInput\t\tAction")
    while stack:
        top = stack[-1]
        current = string[index]
        if top == current == "$":
            print("$\t\t$\t\tACCEPTED")
            return
        if not is_nt(top, grammar):
            if top != current:
                print(f"{''.join(stack[::-1])}\t\t{string[index:]}\t\tREJECTED")
                return
            stack.pop()
            index += 1
            action = f"Match {top}"
        else:
            rule = table.get((top, current))
            if rule is None:
                print(f"{''.join(stack[::-1])}\t\t{string[index:]}\t\tREJECTED")
                return
            stack.pop()
            if rule != "#":
                stack.extend(reversed(rule))
            action = f"{top} -> {rule}"
        print(f"{''.join(stack[::-1])}\t\t{string[index:]}\t\t{action}")
    print("REJECTED")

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
    print("Enter productions (example: E -> TR | #):")
    for _ in range(n):
        line = input().replace(" ", "")
        if "->" not in line:
            print("Invalid production format. Use '->'.")
            return None
        A, rhs = line.split("->", 1)
        if not A or not rhs:
            print("Invalid production format.")
            return None
        for rule in rhs.split("|"):
            if not rule:
                print("Invalid empty alternative.")
                return None
            grammar.setdefault(A, []).append(rule)
    return grammar

def main():
    grammar = read_grammar()
    if grammar is None:
        return
    start = next(iter(grammar))
    first = calculate_first(grammar)
    follow = calculate_follow(grammar, first, start)
    print("\nFIRST SETS:")
    for A in grammar:
        print(f"FIRST({A}) = {{ {', '.join(sorted(first[A]))} }}")
    print("\nFOLLOW SETS:")
    for A in grammar:
        print(f"FOLLOW({A}) = {{ {', '.join(sorted(follow[A]))} }}")
    table = create_table(grammar, first, follow)
    if table is None:
        return
    print("\nPREDICTIVE PARSING TABLE:")
    for key, value in sorted(table.items()):
        print(f"M[{key[0]}, {key[1]}] = {key[0]} -> {value}")
    string = input("\nEnter input string: ")
    parse_string(start, string, grammar, table)

if __name__ == "__main__":
    main()
