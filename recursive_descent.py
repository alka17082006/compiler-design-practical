def match(text, pos, expected):
    if pos < len(text) and text[pos] == expected:
        print(f"Match {expected}")
        return pos + 1
    return -1

def parse_E(text, pos):
    print("E -> TR")
    pos = parse_T(text, pos)
    if pos == -1:
        return -1
    return parse_R(text, pos)

def parse_R(text, pos):
    if pos < len(text) and text[pos] == "+":
        print("R -> +TR")
        pos = match(text, pos, "+")
        pos = parse_T(text, pos)
        if pos == -1:
            return -1
        return parse_R(text, pos)
    print("R -> #")
    return pos

def parse_T(text, pos):
    print("T -> FQ")
    pos = parse_F(text, pos)
    if pos == -1:
        return -1
    return parse_Q(text, pos)

def parse_Q(text, pos):
    if pos < len(text) and text[pos] == "*":
        print("Q -> *FQ")
        pos = match(text, pos, "*")
        pos = parse_F(text, pos)
        if pos == -1:
            return -1
        return parse_Q(text, pos)
    print("Q -> #")
    return pos

def parse_F(text, pos):
    if pos < len(text) and text[pos] == "(":
        print("F -> (E)")
        pos = match(text, pos, "(")
        pos = parse_E(text, pos)
        if pos == -1:
            return -1
        return match(text, pos, ")")
    if pos < len(text) and text[pos] == "i":
        print("F -> i")
        return match(text, pos, "i")
    return -1

def main():
    print("RECURSIVE DESCENT PARSER")
    print("Grammar:")
    print("E -> TR")
    print("R -> +TR | #")
    print("T -> FQ")
    print("Q -> *FQ | #")
    print("F -> (E) | i")

    text = input("\nEnter input string: ").replace(" ", "")
    if not text:
        print("\nREJECTED")
        return

    print("\nPARSING STEPS:")
    end_pos = parse_E(text, 0)

    if end_pos == len(text):
        print("\nACCEPTED")
    else:
        print("\nREJECTED")

if __name__ == "__main__":
    main()
