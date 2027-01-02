import { $ } from "./dom.js";
import { renderFileNav } from "./render.js";

export function showTab(name, openFile) {
  for (const button of document.querySelectorAll("nav [data-tab]")) {
    button.setAttribute("aria-selected", String(button.dataset.tab === name));
  }

  $("#tab-overview").hidden = name !== "overview";
  $("#tab-files").hidden = name !== "files";
  $("#tab-ask").hidden = name !== "ask";

  history.replaceState(null, "", "#" + name);

  if (name === "files") {
    renderFileNav(openFile);
  }
}

export function initTabs(openFile) {
  for (const button of document.querySelectorAll("nav [data-tab]")) {
    button.addEventListener("click", () => {
      showTab(button.dataset.tab, openFile);
    });
  }
}
