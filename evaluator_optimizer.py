from lab import evidence, menu, show


def answer(lesson, ask, emit=print):
    facts, value = evidence(lesson)
    draft = ask("draft", facts)
    for attempt in range(1, 4):
        emit(f"Attempt {attempt}:", show(draft, value))
        feedback = ask("review", facts + " | " + draft)
        emit("Evaluator:", feedback)
        if feedback == "ACCEPT":
            emit("Accepted answer:", show(draft, value))
            return
        if attempt < 3:
            draft = ask("revise", draft + " | " + feedback)
    emit("Stopped:", "Three reviews without acceptance.")


if __name__ == "__main__":
    menu("Evaluator-Optimizer", answer)
