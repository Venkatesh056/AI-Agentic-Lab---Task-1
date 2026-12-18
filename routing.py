from lab import calculate, menu


def answer(lesson, ask, emit=print):
    if lesson.expression:
        emit("Route:", "calculator")
        if lesson.note:
            emit("Source:", lesson.note)
        emit("Calculation:", f"{lesson.expression} = {calculate(lesson.expression)}")
    else:
        emit("Route:", "study question")
        emit("Answer:", ask("answer", lesson.note))


if __name__ == "__main__":
    menu("Routing", answer)
