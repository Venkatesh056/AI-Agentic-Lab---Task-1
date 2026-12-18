"""Local workflow explorer. Run python studio.py or python studio.py --demo."""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from time import perf_counter
from urllib.parse import parse_qs, urlsplit

import augmented_llm, evaluator_optimizer, orchestrator_workers
import parallelization, prompt_chaining, routing
from lessons import LESSONS, CALCULATOR, training_examples

WORKFLOWS = {
    "Augmented LLM": augmented_llm,
    "Prompt chaining": prompt_chaining,
    "Routing": routing,
    "Parallelization": parallelization,
    "Orchestrator": orchestrator_workers,
    "Evaluator": evaluator_optimizer,
}
STATIC = Path(__file__).with_name("studio")


def experiment(name, lesson, model, examples):
    steps, calls = [], []

    def emit(label, text):
        steps.append([label.rstrip(":"), text])

    def ask(task, text):
        prompt = task + " | " + text
        tokens = []
        response = model.generate(prompt, tokens) if model else examples[prompt]
        calls.append(dict(task=task, prompt=text, response=response, tokens=tokens))
        return response

    start = perf_counter()
    WORKFLOWS[name].answer(lesson, ask, emit)
    if name == "Parallelization":
        calls.sort(key=lambda c: c["task"] == "quiz")
    return dict(name=name, steps=steps, calls=calls, ms=round((perf_counter()-start)*1000, 2))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        args = parse_qs(url.query)
        if url.path in ("/", "/style.css", "/app.js"):
            file = STATIC / (url.path[1:] or "index.html")
            mime = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}
            return self.respond(file.read_bytes(), mime[file.suffix])
        if url.path == "/config":
            return self.json(dict(questions=[l.question for l in LESSONS],
                                  names=list(WORKFLOWS),
                                  stats=self.server.model.training_stats if self.server.model else None))
        if url.path != "/run":
            return self.send_error(404)
        try:
            key = args["lesson"][0]
            if key == "calc":
                expr = args.get("expr", [""])[0].strip()
                if not 1 <= len(expr) <= 80:
                    raise ValueError("Enter an expression up to 80 characters.")
                lesson = CALCULATOR._replace(expression=expr)
            else:
                if key not in map(str, range(len(LESSONS))):
                    raise ValueError("Choose a lesson.")
                lesson = LESSONS[int(key)]
            selected = args["flow"][0]
            names = WORKFLOWS if selected == "all" else [selected]
            self.json([experiment(n, lesson, self.server.model, self.server.examples) for n in names])
        except (KeyError, ValueError, RuntimeError) as error:
            self.json(dict(error=str(error)), 400)

    def json(self, data, status=200):
        self.respond(json.dumps(data).encode(), "application/json", status)

    def respond(self, body, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if sys.argv[1:2] and sys.argv[1].isdigit() else 8765), Handler)
    server.examples = training_examples()
    server.model = None
    if "--demo" not in sys.argv:
        from tiny_lm import train
        server.model = train(server.examples)
    print(f"Open http://127.0.0.1:{server.server_port}  (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()

