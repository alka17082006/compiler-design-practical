def is_terminal(symbol, non_terminals):
    return symbol not in non_terminals

def calculate_firstvt(productions, non_terminals):
    firstvt = {nt: set() for nt in non_terminals}
    changed = True

    while changed:
        changed = False
        for lhs, rhs in productions:
            if not rhs:
                continue
            first = rhs[0]
            if is_terminal(first, non_terminals):
                if first not in firstvt[lhs]:
                    firstvt[lhs].add(first)
                    changed = True
            else:
                if len(rhs) > 1 and is_terminal(rhs[1], non_terminals):
                    if rhs[1] not in firstvt[lhs]:
                        firstvt[lhs].add(rhs[1])
                        changed = True
                for symbol in firstvt[first]:
                    if symbol not in firstvt[lhs]:
                        firstvt[lhs].add(symbol)
                        changed = True

    return firstvt

def calculate_lastvt(productions, non_terminals):
    lastvt = {nt: set() for nt in non_terminals}
    changed = True

    while changed:
        changed = False
        for lhs, rhs in productions:
            if not rhs:
                continue
            last = rhs[-1]
            if is_terminal(last, non_terminals):
                if last not in lastvt[lhs]:
                    lastvt[lhs].add(last)
                    changed = True
            else:
                if len(rhs) > 1 and is_terminal(rhs[-2], non_terminals):
                    if rhs[-2] not in lastvt[lhs]:
                        lastvt[lhs].add(rhs[-2])
                        changed = True
                for symbol in lastvt[last]:
                    if symbol not in lastvt[lhs]:
                        lastvt[lhs].add(symbol)
                        changed = True

    return lastvt

def build_precedence_table(productions, non_terminals, start):
    firstvt = calculate_firstvt(productions, non_terminals)
    lastvt = calculate_lastvt(productions, non_terminals)
    table = {}
    conflict = False

    for lhs, rhs in productions:
        for i in range(len(rhs) - 1):
            a = rhs[i]
            b = rhs[i + 1]

            if is_terminal(a, non_terminals) and is_terminal(b, non_terminals):
                key = (a, b)
                if key in table and table[key] != "=":
                    conflict = True
                else:
                    table[key] = "="

            if is_terminal(a, non_terminals) and b in non_terminals:
                for t in firstvt[b]:
                    key = (a, t)
                    if key in table and table[key] != "<":
                        conflict = True
                    else:
                        table[key] = "<"

            if a in non_terminals and is_terminal(b, non_terminals):
                for t in lastvt[a]:
                    key = (t, b)
                    if key in table and table[key] != ">":
                        conflict = True
                    else:
                        table[key] = ">"

            if (
                i + 2 < len(rhs)
                and is_terminal(a, non_terminals)
                and b in non_terminals
                and is_terminal(rhs[i + 2], non_terminals)
            ):
                key = (a, rhs[i + 2])
                if key in table and table[key] != "=":
                    conflict = True
                else:
                    table[key] = "="

    for t in firstvt[start]:
        key = ("$", t)
        if key in table and table[key] != "<":
            conflict = True
        else:
            table[key] = "<"

    for t in lastvt[start]:
        key = (t, "$")
        if key in table and table[key] != ">":
            conflict = True
        else:
            table[key] = ">"

    return firstvt, lastvt, table, conflict

def parse_string(text, productions, non_terminals, start, table):
    stack = "$"
    text = text.replace(" ", "") + "$"
    pos = 0

    print("\nSTACK\t\tINPUT\t\tACTION")

    for _ in range(500):
        remaining = text[pos:]

        if stack == "$" + start and remaining == "$":
            print(f"{stack}\t\t{remaining}\t\tACCEPTED")
            return True

        top_index = -1
        for i in range(len(stack) - 1, -1, -1):
            if stack[i] == "$" or stack[i] not in non_terminals:
                top_index = i
                break

        if top_index == -1 or pos >= len(text):
            break

        top_terminal = stack[top_index]
        next_symbol = text[pos]
        relation = table.get((top_terminal, next_symbol))

        if relation in ("<", "="):
            print(f"{stack}\t\t{remaining}\t\tSHIFT")
            stack += next_symbol
            pos += 1
        elif relation == ">":
            current = top_index
            boundary = -1

            while current > 0:
                previous = -1
                for i in range(current - 1, -1, -1):
                    if stack[i] == "$" or stack[i] not in non_terminals:
                        previous = i
                        break
                if previous == -1:
                    break
                rel = table.get((stack[previous], stack[current]))
                if rel == "<":
                    boundary = previous
                    break
                if rel not in ("=", ">"):
                    break
                current = previous

            if boundary == -1:
                break

            handle = stack[boundary + 1:]
            matching_lhs = None
            for lhs, rhs in productions:
                if rhs == handle:
                    matching_lhs = lhs
                    break

            if matching_lhs is None:
                break

            print(f"{stack}\t\t{remaining}\t\tREDUCE {matching_lhs} -> {handle}")
            stack = stack[:boundary + 1] + matching_lhs
        else:
            break

    print(f"{stack}\t\t{text[pos:]}\t\tREJECTED")
    return False

def read_grammar():
    try:
        n = int(input("Enter number of productions: "))
    except ValueError:
        print("Invalid number of productions.")
        return None, None

    if n <= 0:
        print("Number of productions must be positive.")
        return None, None

    productions = []
    non_terminals = set()
    print("Enter productions (example: E -> E+E | E*E | i):")

    for _ in range(n):
        line = input().replace(" ", "")
        if "->" not in line:
            print("Invalid production format. Use '->'.")
            return None, None

        lhs, rhs_part = line.split("->", 1)
        if not lhs or not rhs_part:
            print("Invalid production format.")
            return None, None

        non_terminals.add(lhs)
        for rhs in rhs_part.split("|"):
            if not rhs:
                print("Invalid empty alternative.")
                return None, None
            productions.append((lhs, rhs))

    return productions, non_terminals

def main():
    print("OPERATOR PRECEDENCE PARSER")
    productions, non_terminals = read_grammar()
    if productions is None:
        return

    start = productions[0][0]
    valid = True

    for lhs, rhs in productions:
        if "#" in rhs or any(
            rhs[i] in non_terminals and rhs[i + 1] in non_terminals
            for i in range(len(rhs) - 1)
        ):
            valid = False

    if not valid:
        print("Invalid operator grammar.")
        return

    firstvt, lastvt, table, conflict = build_precedence_table(
        productions, non_terminals, start
    )

    print("\nFIRSTVT:")
    for nt in sorted(non_terminals):
        print(f"FIRSTVT({nt}) = {{ {', '.join(sorted(firstvt[nt]))} }}")

    print("\nLASTVT:")
    for nt in sorted(non_terminals):
        print(f"LASTVT({nt}) = {{ {', '.join(sorted(lastvt[nt]))} }}")

    if conflict:
        print("\nGrammar has precedence conflicts.")
        return

    print("\nPRECEDENCE RELATIONS:")
    for (a, b), relation in sorted(table.items()):
        print(f"{a} {relation} {b}")

    expression = input("\nEnter input string: ")
    parse_string(expression, productions, non_terminals, start, table)

if __name__ == "__main__":
    main()
