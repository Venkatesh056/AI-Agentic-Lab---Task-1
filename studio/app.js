const $ = (selector) => document.querySelector(selector);
const flowsElement = $("#flows");
const lessonSelect = $("#lesson");
const expressionInput = $("#expr");
const runButton = $("#run");
const statusElement = $("#status");
const resultsElement = $("#results");
const historyKey = "lumen-experiment-notebook-v1";
const accents = ["#a6ef68", "#62d9c4", "#75b9ff", "#ffbd68", "#f18ab5", "#d4a9ff"];
const glyphs = ["◌", "↗", "⌁", "Ⅱ", "⌘", "⟳"];
let workflows = [];
let selectedWorkflow = "Augmented LLM";
let latestResults = [];

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[character]);
}

function setStatus(message, isError = false) {
  statusElement.textContent = message;
  statusElement.classList.toggle("error", isError);
}

function renderWorkflows() {
  flowsElement.innerHTML = workflows.map((name, index) => `
    <button class="flow" type="button" data-flow="${escapeHtml(name)}" aria-pressed="${name === selectedWorkflow}" style="--accent:${accents[index % accents.length]}">
      <span class="flow-glyph" aria-hidden="true">${glyphs[index % glyphs.length]}</span>
      <span>${escapeHtml(name)}</span>
      <small>${["Context + tool", "Draft → refine", "Choose a path", "Run together", "Delegate work", "Review loop"][index % 6]}</small>
    </button>`).join("");
  flowsElement.querySelectorAll("[data-flow]").forEach((button) => {
    button.addEventListener("click", () => {
      selectedWorkflow = button.dataset.flow;
      flowsElement.querySelectorAll("[data-flow]").forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
    });
  });
}

function updateInputMode() {
  const isCalculator = lessonSelect.value === "calc";
  expressionInput.hidden = !isCalculator;
  lessonSelect.setAttribute("aria-label", "Choose a lesson or calculator");
  expressionInput.required = isCalculator;
}

function getHistory() {
  try {
    const stored = JSON.parse(localStorage.getItem(historyKey) || "[]");
    return Array.isArray(stored) ? stored : [];
  } catch {
    return [];
  }
}

function renderHistory() {
  const history = getHistory();
  const container = $("#notebook-list");
  $("#notebook-count").textContent = String(history.length).padStart(2, "0");
  if (!history.length) {
    container.innerHTML = '<p class="empty-note">Your saved experiments will collect here.</p>';
    return;
  }
  container.innerHTML = history.map((entry) => `
    <button class="notebook-entry" type="button" data-signature="${escapeHtml(entry.signature)}" title="Load this experiment">
      <span class="notebook-mark" aria-hidden="true">✳</span>
      <span class="notebook-copy"><strong>${escapeHtml(entry.label)}</strong><small>${escapeHtml(entry.date)} · ${escapeHtml(entry.flowLabel)}</small></span>
      <span class="notebook-time">${escapeHtml(entry.duration)} ms</span>
    </button>`).join("");
}

function saveExperiment(results, label) {
  const history = getHistory();
  const date = new Date();
  const signature = `${date.toISOString().slice(0, 10).replaceAll("-", "")}-${Math.random().toString(36).slice(2, 6).toUpperCase()}`;
  const duration = Math.min(...results.map((result) => result.ms));
  history.unshift({
    signature,
    label,
    date: date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    flowLabel: results.length > 1 ? `${results.length} workflows` : results[0].name,
    duration: Number(duration).toFixed(1),
    results,
  });
  localStorage.setItem(historyKey, JSON.stringify(history.slice(0, 8)));
  latestResults = results.map((result) => ({ ...result, signature }));
  $("#signature").textContent = signature;
  renderHistory();
}

function renderComparison(results) {
  const container = $("#comparison");
  if (results.length < 2) {
    container.innerHTML = "";
    return;
  }
  const fastest = [...results].sort((a, b) => a.ms - b.ms)[0];
  container.innerHTML = results.map((result, index) => `
    <article class="compare-card ${result.name === fastest.name ? "is-fastest" : ""}" style="--accent:${accents[index % accents.length]}">
      <div class="compare-top"><span>${escapeHtml(result.name)}</span>${result.name === fastest.name ? '<b>QUICKEST</b>' : ""}</div>
      <p>${escapeHtml(result.steps.at(-1)?.[1] || "No final output")}</p>
      <small>${Number(result.ms).toFixed(1)} ms <i>·</i> ${result.calls.length} model ${result.calls.length === 1 ? "call" : "calls"}</small>
    </article>`).join("");
}

function renderSteps(result) {
  $("#steps").innerHTML = result.steps.map(([label, text], index) => `
    <div class="step" data-n="${String(index + 1).padStart(2, "0")}">
      <strong>${escapeHtml(label)}</strong><p>${escapeHtml(text)}</p>
    </div>`).join("");
  const totalTokens = result.calls.reduce((sum, call) => sum + call.tokens.length, 0);
  $("#metrics").textContent = `${Number(result.ms).toFixed(1)} ms  /  ${result.calls.length} CALLS  /  ${totalTokens} TOKENS`;
}

function renderCallDetails(result, callIndex = 0) {
  const call = result.calls[callIndex];
  if (!call) {
    $("#details").innerHTML = '<p class="empty-note">This workflow used no model calls.</p>';
    return;
  }
  $("#details").innerHTML = `
    <div class="prompt-box"><span class="caption">PROMPT</span><p>${escapeHtml(call.task)} <i>|</i> ${escapeHtml(call.prompt)}</p></div>
    <div class="caption token-caption">NEXT-TOKEN TRAIL <span>top 3 candidates</span></div>
    <div class="token-trail">${call.tokens.map((candidateSet, index) => {
      const [winner, ...alternatives] = candidateSet;
      if (!winner) return "";
      return `<button class="token-node" type="button" data-token="${index}" title="Token ${index + 1}: ${escapeHtml(winner[0])}, ${Math.round(winner[1] * 100)}%">
        <span>${escapeHtml(winner[0])}</span><small>${Math.round(winner[1] * 100)}%</small>
        <span class="token-alternates">${alternatives.map(([token, score]) => `${escapeHtml(token)} ${Math.round(score * 100)}%`).join(" · ") || "single candidate"}</span>
      </button>`;
    }).join("")}</div>
    <p class="caveat">Token probability describes the model's next-token preference, not factual confidence.</p>`;
}

function renderResults(results, signature) {
  latestResults = results.map((result) => ({ ...result, signature }));
  const first = results[0];
  $("#title").textContent = results.length > 1 ? "Workflow comparison" : first.name;
  $("#signature").textContent = signature;
  resultsElement.hidden = false;
  renderComparison(results);
  renderSteps(first);
  const callSelect = $("#call");
  callSelect.innerHTML = first.calls.map((call, index) => `<option value="${index}">${escapeHtml(call.task)} · call ${index + 1}</option>`).join("");
  renderCallDetails(first);
  $("#workflow-label").textContent = results.length > 1 ? `${results.length} workflows compared` : first.name;
  resultsElement.scrollIntoView({ behavior: "smooth", block: "start" });
}

async function runExperiment(compareAll = false) {
  const params = new URLSearchParams({ lesson: lessonSelect.value, flow: compareAll ? "all" : selectedWorkflow });
  if (lessonSelect.value === "calc") params.set("expr", expressionInput.value.trim());
  runButton.disabled = true;
  $("#compare").disabled = true;
  setStatus(compareAll ? "Running six workflows against the same input…" : `Running ${selectedWorkflow}…`);
  try {
    const response = await fetch(`/run?${params}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "The experiment could not run.");
    const label = lessonSelect.value === "calc" ? expressionInput.value.trim() : lessonSelect.selectedOptions[0].textContent;
    saveExperiment(data, label);
    renderResults(data, latestResults[0].signature);
    setStatus("Experiment complete. Results are saved in this browser's notebook.");
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    runButton.disabled = false;
    $("#compare").disabled = false;
  }
}

function exportResults() {
  if (!latestResults.length) return;
  const blob = new Blob([JSON.stringify({ signature: latestResults[0].signature, exportedAt: new Date().toISOString(), results: latestResults }, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `workflow-run-${latestResults[0].signature}.json`;
  link.click();
  URL.revokeObjectURL(url);
}

async function boot() {
  renderHistory();
  lessonSelect.addEventListener("change", updateInputMode);
  $("#run").addEventListener("click", (event) => { event.preventDefault(); runExperiment(false); });
  $("#compare").addEventListener("click", () => runExperiment(true));
  $("#save").addEventListener("click", exportResults);
  $("#call").addEventListener("change", (event) => renderCallDetails(latestResults[0], Number(event.target.value)));
  $("#clear-notebook").addEventListener("click", () => {
    localStorage.removeItem(historyKey);
    renderHistory();
  });
  $("#model").addEventListener("click", async () => {
    try {
      const config = await (await fetch("/config")).json();
      const stats = config.stats;
      $("#info").textContent = stats ? `A word-level GRU trained for ${stats.steps} steps on ${stats.examples} hand-written examples, with a ${stats.vocabulary}-word vocabulary and final training loss ${stats.loss}.` : "Demo mode uses the written lesson examples directly. Start studio.py without --demo to train the local word-level GRU.";
      $("dialog").showModal();
    } catch (error) { setStatus(error.message, true); }
  });
  $("#close").addEventListener("click", () => $("dialog").close());
  $("#notebook-list").addEventListener("click", (event) => {
    const button = event.target.closest("[data-signature]");
    if (!button) return;
    const entry = getHistory().find((item) => item.signature === button.dataset.signature);
    if (entry?.results) renderResults(entry.results, entry.signature);
  });
  try {
    const response = await fetch("/config");
    const config = await response.json();
    workflows = config.names;
    renderWorkflows();
    lessonSelect.innerHTML = config.questions.map((question, index) => `<option value="${index}">${escapeHtml(question)}</option>`).join("") + '<option value="calc">Calculator · enter an expression</option>';
    $("#model").textContent = config.stats ? `GRU · ${config.stats.steps} STEPS` : "DEMO MODE";
    updateInputMode();
    $("#compare").disabled = false;
  } catch {
    setStatus("Studio is not connected. Start it with python studio.py --demo.", true);
  }
}

boot();