import { $, el } from "./dom.js";
import { state } from "./state.js";

export function renderStatus(status) {
  $("#h-chunks").textContent = status.chunks;
  $("#h-models").textContent = `${status.ask_model} / ${status.code_model}`;

  const cards = [
    ["Chunks indexed", status.chunks, true],
    ["Target project", status.target],
    ["Chroma", status.chroma],
    ["Embedding model", status.embedding_model],
    ["Ask model", status.ask_model],
    ["Code model", status.code_model],
    ["Ollama backend", status.ollama_url]
  ];

  $("#cards").replaceChildren(
    ...cards.map(([label, value, highlight]) =>
      el("div", { class: "card" + (highlight ? " hl" : "") },
        el("div", { class: "k" }, label),
        el("div", { class: "v" }, String(value))
      )
    )
  );
}

export function renderFileRows(openFile) {
  const box = $("#file-rows");
  const files = state.files;

  if (!files.length) {
    box.replaceChildren(
      el("p", { class: "empty" }, "No files found in the target project.")
    );
    return;
  }

  const max = Math.max(1, ...files.map((file) => file.chunks));

  box.replaceChildren(
    ...files.map((file) => {
      const onDisk = file.on_disk !== false;
      const cls = !onDisk ? "bad" : file.chunks === 0 ? "warn" : "";
      const label = !onDisk
        ? "orphaned"
        : `${file.chunks} chunk${file.chunks === 1 ? "" : "s"}`;
      const hint = !onDisk
        ? "Chunks exist but the file is gone from disk"
        : file.chunks === 0
          ? "On disk but nothing indexed"
          : "Open in the Files tab";

      return el("button", {
        class: "frow " + cls,
        title: hint,
        onclick: () => openFile(file.path)
      },
        el("span", { class: "p" }, file.path),
        el("span", { class: "n" }, label),
        el("span", { class: "bar" },
          el("i", { style: `width:${(file.chunks / max) * 100}%` })
        )
      );
    })
  );
}

export function renderFileNav(openFile) {
  $("#flist").replaceChildren(
    ...state.files.map((file) =>
      el("button", {
        "aria-current": String(file.path === state.selected),
        onclick: () => openFile(file.path)
      },
        el("span", {}, file.path),
        el("span", { class: "c" }, String(file.chunks))
      )
    )
  );
}

export function renderViewer(file, openFile) {
  const lines = file.content.split("\n");
  if (lines.at(-1) === "") lines.pop();

  const starts = new Map();

  file.chunks.forEach((chunk, index) => {
    if (!starts.has(chunk.start)) starts.set(chunk.start, []);
    starts.get(chunk.start).push([chunk, index + 1]);
  });

  const rows = [];

  lines.forEach((lineText, index) => {
    const lineNumber = index + 1;

    for (const [chunk, number] of starts.get(lineNumber) || []) {
      rows.push(
        el("div", { class: "chunk-head" },
          `chunk #${number} — ${chunk.name} — starts at line ${chunk.start}`
        )
      );
    }

    const inChunk = file.chunks.some(
      (chunk) => lineNumber >= chunk.start && lineNumber <= chunk.end
    );

    rows.push(
      el("div", { class: "line" + (inChunk ? " in" : "") },
        el("span", { class: "mark" }, starts.has(lineNumber) ? "▶" : ""),
        el("span", { class: "no" }, String(lineNumber)),
        el("span", { class: "code" }, lineText === "" ? " " : lineText)
      )
    );
  });

  $("#viewer").replaceChildren(
    el("div", { class: "vhead" },
      el("span", {}, file.path),
      el("span", {},
        `${lines.length} lines · ${file.bytes} bytes · ${file.chunks.length} chunks`
      )
    ),
    lines.length
      ? el("div", { class: "code-box" }, ...rows)
      : el("p", { class: "empty" }, "Empty file.")
  );

  renderFileNav(openFile);
}
