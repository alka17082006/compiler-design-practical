def parse_string(text, productions, start):
    stack = "$"
    text = text.replace(" ", "") + "$"
    index = 0

    print("\nSTACK\t\tINPUT\t\tACTION")

    for _ in range(500):
        remaining = text[index:]

        if stack == "$" + start and remaining == "$":
            print(f"{stack}\t\t{remaining}\t\tACCEPTED")
            return True

        reduced = False
        for lhs, rhs in productions:
            if rhs and stack.endswith(rhs):
                print(f"{stack}\t\t{remaining}\t\tREDUCE {lhs} -> {rhs}")
                stack = stack[:-len(rhs)] + lhs
                reduced = True
                break

        if reduced:
            continue

        if remaining != "$":
            symbol = text[index]
            print(f"{stack}\t\t{remaining}\t\tSHIFT {symbol}")
            stack += symbol
            index += 1
        else:
            break

    print(f"{stack}\t\t{text[index:]}\t\tREJECTED")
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
    start = None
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

        if start is None:
            start = lhs

        for rhs in rhs_part.split("|"):
            if not rhs:
                print("Invalid empty alternative.")
                return None, None
            if rhs != "#":
                productions.append((lhs, rhs))

    return productions, start

def main():
    print("SHIFT-REDUCE PARSER")
    productions, start = read_grammar()
    if productions is None:
        return

    text = input("\nEnter input string: ")
    parse_string(text, productions, start)

if __name__ == "__main__":
    main()
