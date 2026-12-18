from lab import evidence, menu, show


def answer(lesson, ask, emit=print):
    facts, value = evidence(lesson)
    draft = ask("draft", facts)
    emit("1. Draft:", show(draft, value))
    final = ask("rewrite", draft)
    emit("2. Final answer:", show(final, value))


if __name__ == "__main__":
    menu("Prompt chaining", answer)
