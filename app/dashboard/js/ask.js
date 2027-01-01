
import { $, el } from "./dom.js";
import { post } from "./api.js";

// Conversation history shared between Ask LLM requests.
const history = [];

// Keep the three buttons together so we can disable them during requests.
const retrieveButton = $("#btn-retrieve");
const askButton = $("#btn-ask");
// const resetButton = $("#btn-reset");

// Display a message below the buttons.
function setAskStatus(message, isError = false) {
  const status = $("#ask-status");

  status.textContent = message;
  status.classList.toggle("err", isError);
}

// Disable or enable buttons while a request is running.
function setBusy(busy) {
  retrieveButton.disabled = busy;
  askButton.disabled = busy;
  // resetButton.disabled = busy;
}

// Read and validate the user's question and k value.
function getQuestion() {
  const question = $("#ask-q").value.trim();
  const k = Number($("#ask-k").value);

  if (!question) {
    setAskStatus("Please enter a question.", true);
    return null;
  }

  if (!Number.isInteger(k) || k < 1 || k > 20) {
    setAskStatus("k must be an integer between 1 and 20.", true);
    return null;
  }

  return { question, k };
}

// Display the retrieved source chunks.
function renderSources(sources) {
  const panel = $("#sources-panel");
  const container = $("#ask-sources");

  container.replaceChildren();

  if (!sources || sources.length === 0) {
    panel.hidden = true;
    return;
  }

  for (const source of sources) {
    const metadata = source.metadata || {};

    const path =
      source.path ||
      source.file ||
      metadata.path ||
      metadata.file ||
      "Unknown file";

    const content =
      source.content ||
      source.text ||
      source.chunk ||
      source.snippet ||
      "";

    const start = source.start ?? metadata.start;
    const end = source.end ?? metadata.end;

    const details = [
      path,
      start != null ? `Lines ${start}${end != null ? `–${end}` : ""}` : ""
    ].filter(Boolean).join(" · ");

    container.append(
      el("details", { class: "src" },
        el("summary", {}, details),
        el("pre", {}, typeof content === "string"
          ? content
          : JSON.stringify(content, null, 2))
      )
    );
  }

  panel.hidden = false;
}

// Clear the previous answer.
function clearAnswer() {
  $("#ask-answer").textContent = "";
  $("#answer-panel").hidden = true;
}

// Display the LLM answer.
function renderAnswer(answer) {
  $("#ask-answer").textContent = answer || "";
  $("#answer-panel").hidden = false;
}

// Retrieve button.
async function handleRetrieve() {
  const input = getQuestion();

  if (!input) return;

  const { question, k } = input;

  setBusy(true);
  setAskStatus("Retrieving…");

  clearAnswer();
  $("#sources-panel").hidden = true;

  try {
    const chunks = await post("/context", {
      query: question,
      top_k: k
    });

    renderSources(chunks);
    setAskStatus("Retrieval complete.");
  } catch (error) {
    setAskStatus(error.message, true);
  } finally {
    setBusy(false);
  }
}

// Ask LLM button.
async function handleAsk() {
  const input = getQuestion();

  if (!input) return;

  const { question, k } = input;

  setBusy(true);
  setAskStatus("Thinking…");

  try {
    const data = await post("/ask", {
      question,
      top_k: k,
    });

    // Display the answer and its sources.
    renderAnswer(data.answer);
    renderSources(data.sources);

    // Save this conversation turn for future requests.
    history.push(
      { role: "user", content: question },
      { role: "assistant", content: data.answer }
    );

    setAskStatus("Answer received.");
  } catch (error) {
    setAskStatus(error.message, true);
  } finally {
    setBusy(false);
  }
}

// Start a fresh conversation.
function handleReset() {
  history.length = 0;

  $("#ask-q").value = "";
  clearAnswer();

  $("#ask-sources").replaceChildren();
  $("#sources-panel").hidden = true;

  setAskStatus("New conversation started.");
}

// Register button event listeners.
export function initAsk() {
  retrieveButton.addEventListener("click", handleRetrieve);
  askButton.addEventListener("click", handleAsk);
  // resetButton.addEventListener("click", handleReset);
}
