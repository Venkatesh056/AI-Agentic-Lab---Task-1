"""Train a word-level neural language model from random weights and generate one token at a time."""
import torch
from torch import nn


class TinyLM(nn.Module):
    def __init__(self, words):
        super().__init__()
        self.words = words
        self.ids = {word: i for i, word in enumerate(words)}
        self.embedding = nn.Embedding(len(words), 48)
        self.gru = nn.GRU(48, 96, batch_first=True)
        self.output = nn.Linear(96, len(words))

    def forward(self, tokens, state=None):
        features, state = self.gru(self.embedding(tokens), state)
        return self.output(features), state

    @torch.inference_mode()
    def generate(self, prompt, trace=None):
        tokens = [self.ids[word] for word in prompt.split()] + [self.ids["<start>"]]
        logits, state = self(torch.tensor([tokens]))
        answer = []
        for _ in range(48):
            token = int(logits[0, -1].argmax())
            if self.words[token] == "<end>":
                return " ".join(answer)
            if trace is not None:
                scores, indices = logits[0, -1].softmax(-1).topk(3)
                trace.append([(self.words[i], float(p)) for i, p in zip(indices, scores)])
            answer.append(self.words[token])
            logits, state = self(torch.tensor([[token]]), state)
        raise RuntimeError("The model reached the answer length limit.")


def train(examples):
    torch.manual_seed(42)
    torch.set_num_threads(1)
    vocabulary = set(" ".join([*examples.keys(), *examples.values()]).split())
    model = TinyLM(["<pad>", "<start>", "<end>"] + sorted(vocabulary))
    inputs, targets = [], []
    for prompt, answer in examples.items():
        prefix = prompt.split() + ["<start>"]
        sequence = [model.ids[w] for w in prefix + answer.split() + ["<end>"]]
        inputs.append(torch.tensor(sequence[:-1]))
        targets.append(torch.tensor([-100] * (len(prefix) - 1) + sequence[len(prefix):]))

    pad = nn.utils.rnn.pad_sequence
    x = pad(inputs, batch_first=True)
    y = pad(targets, batch_first=True, padding_value=-100)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.012)
    loss_fn = nn.CrossEntropyLoss(ignore_index=-100)
    for step in range(1, 801):
        logits, _ = model(x)
        loss = loss_fn(logits.transpose(1, 2), y)
        if step % 10 == 0 and (logits.argmax(-1)[y != -100] == y[y != -100]).all() and loss.item() < 0.035:
            model.training_stats = dict(steps=step, loss=round(loss.item(), 5),
                                        vocabulary=len(model.words), examples=len(examples))
            print(f"Training complete in {step} steps. Training loss: {loss.item():.4f}")
            return model.eval()
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    raise RuntimeError("Training did not reproduce the lesson examples. Check the lesson data.")
