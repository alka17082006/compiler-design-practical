def is_nt(c, non_terminals):
    return c in non_terminals

def find_first(grammar, non_terminals):
    first = {nt: set() for nt in non_terminals}
    changed = True
    while changed:
        changed = False
        for A, rules in grammar.items():
            for rule in rules:
                nullable = True
                for c in rule:
                    current = first[c] if is_nt(c, non_terminals) else {c}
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

def find_follow(grammar, first, non_terminals, start):
    follow = {nt: set() for nt in non_terminals}
    follow[start].add("$")
    changed = True
    while changed:
        changed = False
        for A, rules in grammar.items():
            for rule in rules:
                for i, B in enumerate(rule):
                    if not is_nt(B, non_terminals):
                        continue
                    nullable = True
                    for c in rule[i + 1:]:
                        current = first[c] if is_nt(c, non_terminals) else {c}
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

def closure(items, productions, non_terminals):
    items = set(items)
    changed = True
    while changed:
        changed = False
        for p, dot in list(items):
            rhs = productions[p][1]
            if dot >= len(rhs):
                continue
            symbol = rhs[dot]
            if not is_nt(symbol, non_terminals):
                continue
            for i, (A, _) in enumerate(productions):
                if A == symbol and (i, 0) not in items:
                    items.add((i, 0))
                    changed = True
    return frozenset(items)

def go_to(items, symbol, productions, non_terminals):
    moved = set()
    for p, dot in items:
        rhs = productions[p][1]
        if dot < len(rhs) and rhs[dot] == symbol:
            moved.add((p, dot + 1))
    return closure(moved, productions, non_terminals) if moved else frozenset()

def build_states(productions, non_terminals, terminals):
    initial = closure({(0, 0)}, productions, non_terminals)
    states = [initial]
    state_map = {initial: 0}
    transitions = {}
    queue = [0]
    while queue:
        i = queue.pop(0)
        for symbol in sorted(non_terminals | terminals):
            next_state = go_to(states[i], symbol, productions, non_terminals)
            if not next_state:
                continue
            if next_state not in state_map:
                state_map[next_state] = len(states)
                states.append(next_state)
                queue.append(state_map[next_state])
            transitions[(i, symbol)] = state_map[next_state]
    return states, transitions

def add_action(action, key, value):
    if key in action and action[key] != value:
        return False
    action[key] = value
    return True

def build_table(states, transitions, productions, non_terminals, terminals, follow):
    action = {}
    goto_table = {}
    for i, items in enumerate(states):
        for symbol in terminals:
            if (i, symbol) in transitions:
                if not add_action(action, (i, symbol), ("s", transitions[(i, symbol)])):
                    return None, None
        for symbol in non_terminals:
            if (i, symbol) in transitions:
                goto_table[(i, symbol)] = transitions[(i, symbol)]
        for p, dot in items:
            lhs, rhs = productions[p]
            if dot != len(rhs):
                continue
            if p == 0:
                if not add_action(action, (i, "$"), ("acc", 0)):
                    return None, None
                continue
            for terminal in follow[lhs]:
                if not add_action(action, (i, terminal), ("r", p)):
                    return None, None
    return action, goto_table

def display_states(states, productions):
    print("\nCANONICAL COLLECTION:")
    for i, items in enumerate(states):
        print(f"\nI{i}:")
        for p, dot in sorted(items):
            lhs, rhs = productions[p]
            print(f"  {lhs} -> {rhs[:dot]}.{rhs[dot:]}")

def display_table(action, goto_table):
    print("\nACTION TABLE:")
    for key, value in sorted(action.items()):
        print(f"ACTION[{key[0]}, {key[1]}] = {value}")
    print("\nGOTO TABLE:")
    for key, value in sorted(goto_table.items()):
        print(f"GOTO[{key[0]}, {key[1]}] = {value}")

def parse_string(text, productions, action, goto_table):
    stack = [0]
    text = text.replace(" ", "") + "$"
    index = 0
    print("\nSTACK\t\tINPUT\t\tACTION")
    while True:
        state = stack[-1]
        symbol = text[index]
        operation = action.get((state, symbol))
        if operation is None:
            print(f"{stack}\t\t{text[index:]}\t\tREJECTED")
            return
        kind, value = operation
        if kind == "s":
            stack.append(value)
            index += 1
            description = f"SHIFT {value}"
        elif kind == "r":
            lhs, rhs = productions[value]
            for _ in range(len(rhs)):
                stack.pop()
            next_state = goto_table.get((stack[-1], lhs))
            if next_state is None:
                print(f"{stack}\t\t{text[index:]}\t\tREJECTED")
                return
            stack.append(next_state)
            description = f"REDUCE {lhs} -> {rhs or '#'}"
        else:
            print(f"{stack}\t\t{text[index:]}\t\tACCEPTED")
            return
        print(f"{stack}\t\t{text[index:]}\t\t{description}")

def read_grammar():
    try:
        n = int(input("Enter number of productions: "))
    except ValueError:
        print("Invalid number of productions.")
        return None, None, None, None, None
    if n <= 0:
        print("Number of productions must be positive.")
        return None, None, None, None, None
    grammar = {}
    non_terminals = set()
    start = None
    print("Enter productions (example: S -> CC):")
    for _ in range(n):
        line = input().replace(" ", "")
        if "->" not in line:
            print("Invalid production format. Use '->'.")
            return None, None, None, None, None
        lhs, rhs = line.split("->", 1)
        if not lhs or not rhs:
            print("Invalid production format.")
            return None, None, None, None, None
        if start is None:
            start = lhs
        non_terminals.add(lhs)
        for rule in rhs.split("|"):
            if not rule:
                print("Invalid empty alternative.")
                return None, None, None, None, None
            grammar.setdefault(lhs, []).append("" if rule == "#" else rule)
    productions = [("@", start)]
    non_terminals.add("@")
    for lhs, rules in grammar.items():
        for rule in rules:
            productions.append((lhs, rule))
    terminals = set()
    for _, rhs in productions:
        for c in rhs:
            if not is_nt(c, non_terminals):
                terminals.add(c)
    return grammar, productions, non_terminals, terminals, start

def main():
    grammar, productions, non_terminals, terminals, start = read_grammar()
    if grammar is None:
        return
    first = find_first(grammar, non_terminals)
    follow = find_follow(grammar, first, non_terminals, start)
    print("\nFIRST SETS:")
    for A in grammar:
        print(f"FIRST({A}) = {{ {', '.join(sorted(first[A]))} }}")
    print("\nFOLLOW SETS:")
    for A in grammar:
        print(f"FOLLOW({A}) = {{ {', '.join(sorted(follow[A]))} }}")
    states, transitions = build_states(productions, non_terminals, terminals)
    display_states(states, productions)
    action, goto_table = build_table(
        states, transitions, productions, non_terminals, terminals, follow
    )
    if action is None:
        print("\nGrammar is NOT SLR(1): conflict detected.")
        return
    print("\nGrammar is SLR(1).")
    display_table(action, goto_table)
    text = input("\nEnter input string: ")
    parse_string(text, productions, action, goto_table)

if __name__ == "__main__":
    main()
