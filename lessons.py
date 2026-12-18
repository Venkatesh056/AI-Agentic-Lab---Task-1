"""Short, human-written examples used to train the model. Edit this file to teach it."""
from typing import NamedTuple


class Lesson(NamedTuple):
    question: str
    note: str
    draft: str
    answer: str
    quiz: str
    feedback: str
    plan: str = "explain quiz"
    expression: str = ""


PRICE = 25
LESSONS = [
    Lesson("What is an LLM?", "A large language model learns to predict tokens.",
           "It is a language model.", "An LLM learns patterns in text to predict the next token.",
           "What does the model predict?", "Explain what it predicts."),
    Lesson("What is an augmented LLM?", "External notes and tools give a model extra information.",
           "It uses extra information.", "An augmented LLM can use external notes or tools to answer.",
           "What tool could check an arithmetic answer?", "Name a source of extra information."),
    Lesson("What is prompt chaining?", "The next model call reads the previous output.",
           "It uses several prompts.", "Prompt chaining passes one response into the next prompt.",
           "What does the second prompt receive?", "Explain how the prompts are connected."),
    Lesson("What is routing?", "A router sends a request to a suitable handler.",
           "It selects a path.", "Routing sends each request to the handler that can answer it.",
           "Which handler should receive a sum?", "Say what the router selects."),
    Lesson("What is parallelization?", "Independent tasks run concurrently and their outputs are combined.",
           "It runs tasks.", "Parallelization runs independent tasks concurrently and combines their results.",
           "Can the second task depend on the first?", "Mention independence and combining the results."),
    Lesson("What is an orchestrator?", "An orchestrator plans tasks and assigns them to workers.",
           "It makes a plan.", "An orchestrator delegates tasks to workers and combines their outputs.",
           "Who decides which workers to use?", "Explain the role of workers."),
    Lesson("What is an evaluator-optimizer?", "A reviewer gives feedback to improve a draft.",
           "It improves a draft.", "An evaluator reviews a draft and an optimizer revises it using feedback.",
           "When should the review loop stop?", "Describe the feedback loop."),
    Lesson("How much do 3 notebooks cost?", f"One notebook costs {PRICE} rupees.",
           "The total is {value}", "The notebooks cost {value} rupees.",
           "How would the cost change for four notebooks?", "Include the currency.",
           "price total", f"3 * {PRICE}"),
]

# Internal lesson for the separate calculator option. Python fills the numeric slot.
CALCULATOR = Lesson("Calculate an expression", "", "The result is {value}",
                    "The result is {value}", "How could you check that result?",
                    "ACCEPT", "total")


def context(note, has_calculation):
    return (note + (" Verified result: {value}" if has_calculation else "")).strip()


def training_examples():
    pairs = {}
    for item in [*LESSONS, CALCULATOR]:
        source = context(item.note, bool(item.expression) or item == CALCULATOR)
        for task, text, response in [
            ("answer", source, item.answer), ("draft", source, item.draft),
            ("rewrite", item.draft, item.answer), ("quiz", source, item.quiz),
            ("plan", item.question, item.plan),
            ("review", source + " | " + item.draft, item.feedback),
            ("review", source + " | " + item.answer, "ACCEPT"),
            ("revise", item.draft + " | " + item.feedback, item.answer),
        ]:
            pairs[task + " | " + text] = response
    price_note = LESSONS[-1].note
    pairs["quote | " + price_note] = price_note
    return pairs
