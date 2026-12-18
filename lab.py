"""Shared menu, exact decimal calculator and model setup for the six workflows."""
import operator
import re
import sys
from decimal import Decimal
from lessons import CALCULATOR, LESSONS, context, training_examples

OPERATIONS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}


def calculate(expression):
    number = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)"
    match = re.fullmatch(rf"\s*({number})\s*([+*/-])\s*({number})\s*", expression)
    if not match:
        raise ValueError("Enter two numbers with one operator, for example 12.5 * 4.")
    left, symbol, right = match.groups()
    if symbol == "/" and Decimal(right) == 0:
        raise ValueError("Division by zero is undefined.")
    return format(OPERATIONS[symbol](Decimal(left), Decimal(right)), "f")


def evidence(lesson):
    value = calculate(lesson.expression) if lesson.expression else ""
    return context(lesson.note, bool(lesson.expression)), value


def show(text, value):
    return text.replace("{value}", value)


def start_model(practice=False):
    examples = training_examples()
    if practice:
        print("PRACTICE: using written examples. The calculator still performs real arithmetic.")
        return lambda task, text: examples[task + " | " + text]
    from tiny_lm import train
    print("Training the local language model from random weights ...", flush=True)
    model = train(examples)
    return lambda task, text: model.generate(task + " | " + text)


def menu(title, workflow):
    print(title)
    ask = start_model("--demo" in sys.argv)
    for i, lesson in enumerate(LESSONS, 1):
        print(f"{i}. {lesson.question}")
    print("c. Calculator (+, -, *, /)     q. Quit")
    while True:
        try:
            choice = input(f"\nChoose 1-{len(LESSONS)}, c or q: ").strip().lower()
            if choice == "q":
                break
            if choice == "c":
                expr = input("Expression, e.g. 12.5 * 4: ").strip()
                if not expr:
                    print("Enter an expression such as 12.5 * 4.")
                    continue
                lesson = CALCULATOR._replace(expression=expr)
            elif choice in map(str, range(1, len(LESSONS) + 1)):
                lesson = LESSONS[int(choice) - 1]
            else:
                print("Choose a listed option.")
                continue
            workflow(lesson, ask)
        except (ValueError, RuntimeError) as error:
            print(error)
        except (KeyboardInterrupt, EOFError):
            break
