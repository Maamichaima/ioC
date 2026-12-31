import { $, el } from "./dom.js";
import { state } from "./state.js";
import { api } from "./api.js";
import { showTab } from "./tabs.js";
import { renderViewer } from "./render.js";

export async function openFile(path) {
  state.selected = path;
  showTab("files", openFile);
  await loadFile(path);
}

export async function loadFile(path) {
  try {
    const file = await api(`/file?path=${encodeURIComponent(path)}`);

    // Ignore an older response if the user selected another file meanwhile.
    if (path === state.selected) {
      renderViewer(file, openFile);
    }
  } catch (error) {
    $("#viewer").replaceChildren(
      el("p", { class: "empty" }, `Cannot load ${path}: ${error.message}`)
    );
  }
}
