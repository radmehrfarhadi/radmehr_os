def Tools():
    while True:
        print("1. Calculator")
        print("2. exit")
        choice = input("Choose: ").strip()
        if choice == "2":
            return
        if choice != "1":
            print("Invalid choice!")
            continue
        while True:
            expression = input("Expression (or back): ").strip()
            if expression.lower() == "back":
                break
            try:
                x, op, y = expression.split()
                x, y = float(x), float(y)
                if op == "+":
                    result = x + y
                elif op == "-":
                    result = x - y
                elif op == "*":
                    result = x * y
                elif op == "/":
                    result = x / y
                else:
                    print("Unsupported operator!")
                    continue
                print(result)
            except ValueError:
                print("Invalid! Example: 10 + 5")
            except ZeroDivisionError:
                print("Cannot divide by zero!")
