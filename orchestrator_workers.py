from lab import calculate, menu


def answer(lesson, ask, emit=print):
    # The model selects a plan from the question before any worker runs.
    plan = ask("plan", lesson.question).split()
    emit("Orchestrator selected:", ", ".join(plan))
    outputs = []
    for worker in plan:
        if worker == "explain":
            result = ask("answer", lesson.note)
        elif worker == "quiz":
            result = ask("quiz", lesson.note)
        elif worker == "price":
            result = ask("quote", lesson.note)
        elif worker == "total":
            result = f"{lesson.expression} = {calculate(lesson.expression)}"
            if lesson.note:
                result += " rupees"
        else:
            raise ValueError(f"Unknown worker: {worker}")
        emit(f"{worker.title()} worker:", result)
        outputs.append(result)
    emit("Combined answer:", " ".join(outputs))


if __name__ == "__main__":
    menu("Orchestrator-Workers", answer)
