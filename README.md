# Agentic AI Lab

A simple project for learning six LLM workflow patterns. Run examples in the browser, compare workflows, and inspect their execution traces.

The included word-level GRU is a small educational model trained on the examples in `lessons.py`; it is not a general-purpose LLM.

## Run

Start the browser studio in demo mode (no extra packages required):

```bash
python studio.py --demo
```

Open http://127.0.0.1:8765 in your browser.

To run the trained model, install PyTorch and start without `--demo`:

```bash
python -m pip install torch
python studio.py
```

Stop the server with `Ctrl+C`.
