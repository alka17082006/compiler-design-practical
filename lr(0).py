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
            if symbol not in non_terminals:
                continue
            for i, (A, _) in enumerate(productions):
                if A == symbol and (i, 0) not in items:
                    items.add((i, 0))
                    changed = True
    return frozenset(items)

def goto(items, symbol, productions, non_terminals):
    moved = set()
    for p, dot in items:
        rhs = productions[p][1]
        if dot < len(rhs) and rhs[dot] == symbol:
            moved.add((p, dot + 1))
    if moved:
        return closure(moved, productions, non_terminals)
    return frozenset()

def build_states(productions, non_terminals, terminals):
    initial = closure({(0, 0)}, productions, non_terminals)
    states = [initial]
    state_map = {initial: 0}
    transitions = {}
    queue = [0]
    symbols = sorted(non_terminals | terminals)
    while queue:
        i = queue.pop(0)
        for symbol in symbols:
            next_state = goto(states[i], symbol, productions, non_terminals)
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

def build_table(states, transitions, productions, non_terminals, terminals):
    action = {}
    goto_table = {}
    for i, items in enumerate(states):
        for symbol in non_terminals | terminals:
            if (i, symbol) not in transitions:
                continue
            j = transitions[(i, symbol)]
            if symbol in terminals:
                if not add_action(action, (i, symbol), ("s", j)):
                    return None, None
            else:
                goto_table[(i, symbol)] = j
        for p, dot in items:
            rhs = productions[p][1]
            if dot != len(rhs):
                continue
            if p == 0:
                if not add_action(action, (i, "$"), ("acc", 0)):
                    return None, None
                continue
            for terminal in terminals | {"$"}:
                if not add_action(action, (i, terminal), ("r", p)):
                    return None, None
    return action, goto_table

def display_states(states, productions):
    print("\nCANONICAL COLLECTION OF LR(0) ITEMS")
    for i, items in enumerate(states):
        print(f"\nI{i}:")
        for p, dot in sorted(items):
            lhs, rhs = productions[p]
            print(f"  {lhs} -> {rhs[:dot]}.{rhs[dot:]}")

def display_table(action, goto_table):
    print("\nACTION TABLE")
    for (state, symbol), value in sorted(action.items()):
        print(f"ACTION[{state}, {symbol}] = {value}")
    print("\nGOTO TABLE")
    for (state, symbol), value in sorted(goto_table.items()):
        print(f"GOTO[{state}, {symbol}] = {value}")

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
            stack.extend([symbol, value])
            index += 1
            description = f"SHIFT {value}"
        elif kind == "r":
            lhs, rhs = productions[value]
            for _ in range(2 * len(rhs)):
                stack.pop()
            next_state = goto_table.get((stack[-1], lhs))
            if next_state is None:
                print(f"{stack}\t\t{text[index:]}\t\tREJECTED")
                return
            stack.extend([lhs, next_state])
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
        return None, None, None
    if n <= 0:
        print("Number of productions must be positive.")
        return None, None, None
    grammar = {}
    non_terminals = set()
    start = None
    print("Enter productions (example: S -> CC):")
    for _ in range(n):
        line = input().replace(" ", "")
        if "->" not in line:
            print("Invalid production format. Use '->'.")
            return None, None, None
        lhs, rhs = line.split("->", 1)
        if not lhs or not rhs:
            print("Invalid production format.")
            return None, None, None
        if start is None:
            start = lhs
        non_terminals.add(lhs)
        for rule in rhs.split("|"):
            if not rule:
                print("Invalid empty alternative.")
                return None, None, None
            grammar.setdefault(lhs, []).append("" if rule == "#" else rule)
    productions = [("@", start)]
    non_terminals.add("@")
    for lhs, rules in grammar.items():
        for rhs in rules:
            productions.append((lhs, rhs))
    terminals = set()
    for _, rhs in productions:
        for symbol in rhs:
            if symbol not in non_terminals:
                terminals.add(symbol)
    return productions, non_terminals, terminals

def main():
    productions, non_terminals, terminals = read_grammar()
    if productions is None:
        return
    states, transitions = build_states(productions, non_terminals, terminals)
    display_states(states, productions)
    action, goto_table = build_table(states, transitions, productions, non_terminals, terminals)
    if action is None:
        print("\nGrammar is NOT LR(0): parsing conflict detected.")
        return
    print("\nGrammar is LR(0).")
    display_table(action, goto_table)
    text = input("\nEnter input string: ")
    parse_string(text, productions, action, goto_table)

if __name__ == "__main__":
    main()
