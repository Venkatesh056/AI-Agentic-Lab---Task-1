from lab import evidence, menu, show


def answer(lesson, ask, emit=print):
    facts, value = evidence(lesson)
    emit("Retrieved context:", show(facts, value))
    reply = ask("answer", facts)
    emit("Answer:", show(reply, value))


if __name__ == "__main__":
    menu("Augmented LLM", answer)
