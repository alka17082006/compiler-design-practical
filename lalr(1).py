def is_nt(c, non_terminals):
    return c in non_terminals

def first_sequence(sequence, first, non_terminals):
    result = set()
    nullable = True
    for c in sequence:
        current = first[c] if is_nt(c, non_terminals) else {c}
        result.update(current - {"#"})
        if "#" not in current:
            nullable = False
            break
    if nullable:
        result.add("#")
    return result

def find_first(grammar, non_terminals):
    first = {nt: set() for nt in non_terminals}
    changed = True
    while changed:
        changed = False
        for A, rules in grammar.items():
            for rhs in rules:
                current = first_sequence(rhs, first, non_terminals)
                before = len(first[A])
                first[A].update(current)
                if len(first[A]) != before:
                    changed = True
    return first

def closure(items, productions, non_terminals, first):
    items = set(items)
    changed = True
    while changed:
        changed = False
        for p, dot, lookahead in list(items):
            rhs = productions[p][1]
            if dot >= len(rhs):
                continue
            B = rhs[dot]
            if not is_nt(B, non_terminals):
                continue
            beta = rhs[dot + 1:] + lookahead
            lookaheads = first_sequence(beta, first, non_terminals) - {"#"}
            for i, (A, _) in enumerate(productions):
                if A != B:
                    continue
                for a in lookaheads:
                    item = (i, 0, a)
                    if item not in items:
                        items.add(item)
                        changed = True
    return frozenset(items)

def go_to(items, symbol, productions, non_terminals, first):
    moved = set()
    for p, dot, lookahead in items:
        rhs = productions[p][1]
        if dot < len(rhs) and rhs[dot] == symbol:
            moved.add((p, dot + 1, lookahead))
    return closure(moved, productions, non_terminals, first) if moved else frozenset()

def build_clr_states(productions, non_terminals, terminals, first):
    initial = closure({(0, 0, "$")}, productions, non_terminals, first)
    states = [initial]
    state_map = {initial: 0}
    transitions = {}
    queue = [0]
    while queue:
        i = queue.pop(0)
        for symbol in sorted(non_terminals | terminals):
            next_state = go_to(states[i], symbol, productions, non_terminals, first)
            if not next_state:
                continue
            if next_state not in state_map:
                state_map[next_state] = len(states)
                states.append(next_state)
                queue.append(state_map[next_state])
            transitions[(i, symbol)] = state_map[next_state]
    return states, transitions

def get_core(state):
    return frozenset((p, dot) for p, dot, _ in state)

def merge_states(states, transitions):
    core_map = {}
    state_group = {}
    for i, state in enumerate(states):
        core = get_core(state)
        if core not in core_map:
            core_map[core] = len(core_map)
        state_group[i] = core_map[core]
    lalr_states = [set() for _ in range(len(core_map))]
    for i, state in enumerate(states):
        group = state_group[i]
        for item in state:
            lalr_states[group].add(item)
    lalr_transitions = {}
    for (i, symbol), j in transitions.items():
        lalr_transitions[(state_group[i], symbol)] = state_group[j]
    return [frozenset(s) for s in lalr_states], lalr_transitions

def add_action(action, key, value):
    if key in action and action[key] != value:
        return False
    action[key] = value
    return True

def build_table(lalr_states, lalr_transitions, productions, non_terminals, terminals):
    action = {}
    goto_table = {}
    for i, items in enumerate(lalr_states):
        for symbol in terminals:
            if (i, symbol) in lalr_transitions:
                if not add_action(action, (i, symbol), ("s", lalr_transitions[(i, symbol)])):
                    return None, None
        for symbol in non_terminals:
            if (i, symbol) in lalr_transitions:
                goto_table[(i, symbol)] = lalr_transitions[(i, symbol)]
        for p, dot, lookahead in items:
            rhs = productions[p][1]
            if dot != len(rhs):
                continue
            if p == 0:
                if not add_action(action, (i, "$"), ("acc", 0)):
                    return None, None
            elif not add_action(action, (i, lookahead), ("r", p)):
                return None, None
    return action, goto_table

def display_states(lalr_states, productions):
    print("\nLALR(1) ITEM COLLECTION")
    for i, items in enumerate(lalr_states):
        print(f"\nI{i}:")
        for p, dot, lookahead in sorted(items):
            lhs, rhs = productions[p]
            print(f"  [{lhs} -> {rhs[:dot]}.{rhs[dot:]}, {lookahead}]")

def display_table(action, goto_table):
    print("\nACTION TABLE")
    for key, value in sorted(action.items()):
        print(f"ACTION[{key[0]}, {key[1]}] = {value}")
    print("\nGOTO TABLE")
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
        return None, None, None, None
    if n <= 0:
        print("Number of productions must be positive.")
        return None, None, None, None
    grammar = {}
    non_terminals = set()
    start = None
    print("Enter productions (example: S -> CC):")
    for _ in range(n):
        line = input().replace(" ", "")
        if "->" not in line:
            print("Invalid production format. Use '->'.")
            return None, None, None, None
        lhs, rhs = line.split("->", 1)
        if not lhs or not rhs:
            print("Invalid production format.")
            return None, None, None, None
        if start is None:
            start = lhs
        non_terminals.add(lhs)
        for rule in rhs.split("|"):
            if not rule:
                print("Invalid empty alternative.")
                return None, None, None, None
            grammar.setdefault(lhs, []).append("" if rule == "#" else rule)
    productions = [("@", start)]
    non_terminals.add("@")
    for lhs, rules in grammar.items():
        for rhs in rules:
            productions.append((lhs, rhs))
    terminals = set()
    for _, rhs in productions:
        for c in rhs:
            if not is_nt(c, non_terminals):
                terminals.add(c)
    return grammar, productions, non_terminals, terminals

def main():
    grammar, productions, non_terminals, terminals = read_grammar()
    if grammar is None:
        return
    first = find_first(grammar, non_terminals)
    print("\nFIRST SETS:")
    for A in grammar:
        print(f"FIRST({A}) = {{ {', '.join(sorted(first[A]))} }}")
    states, transitions = build_clr_states(productions, non_terminals, terminals, first)
    print("\nNumber of CLR(1) states:", len(states))
    lalr_states, lalr_transitions = merge_states(states, transitions)
    print("Number of LALR(1) states:", len(lalr_states))
    display_states(lalr_states, productions)
    action, goto_table = build_table(
        lalr_states, lalr_transitions, productions, non_terminals, terminals
    )
    if action is None:
        print("\nGrammar is NOT LALR(1): conflict detected.")
        return
    print("\nGrammar is LALR(1).")
    display_table(action, goto_table)
    text = input("\nEnter input string: ")
    parse_string(text, productions, action, goto_table)

if __name__ == "__main__":
    main()
