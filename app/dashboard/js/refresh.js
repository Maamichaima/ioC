import { state } from "./state.js";
import { api, showError } from "./api.js";
import { renderStatus, renderFileRows, renderFileNav } from "./render.js";
import { openFile, loadFile } from "./files.js";

export async function refreshAll() {
  try {
    const [status, files] = await Promise.all([
      api("/status"),
      api("/files")
    ]);

    state.files = files;

    renderStatus(status);
    renderFileRows(openFile);
    renderFileNav(openFile);
    showError("");
  } catch (error) {
    showError(`Cannot reach the API (${error.message}). Retrying…`);
  }
}

let refreshTimer = null;

export function scheduleRefresh(ev) {
  clearTimeout(refreshTimer);

  refreshTimer = setTimeout(() => {
    refreshAll();

    if (ev && ev.path && ev.path === state.selected) {
      loadFile(ev.path);
    }
  }, 250);
}
