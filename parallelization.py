from concurrent.futures import ThreadPoolExecutor
from lab import evidence, menu, show


def answer(lesson, ask, emit=print):
    facts, value = evidence(lesson)
    with ThreadPoolExecutor(max_workers=2) as pool:
        answer_task = pool.submit(ask, "answer", facts)
        quiz_task = pool.submit(ask, "quiz", facts)
        emit("Answer:", show(answer_task.result(), value))
        emit("Practice question:", show(quiz_task.result(), value))


if __name__ == "__main__":
    menu("Parallelization", answer)
