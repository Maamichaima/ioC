import { $, el } from "./dom.js";

// Remember event keys so reconnects do not add duplicate activity entries.
const seen = new Set();

export function addActivity(ev) {
  const key = `${ev.time}|${ev.type}|${ev.path}`;
  if (seen.has(key)) return;
  seen.add(key);

  const empty = $("#feed-empty");
  if (empty) empty.remove();

  let detail = "";
  if (ev.type === "synced") {
    detail = `embedded ${ev.added} · moved ${ev.moved} · removed ${ev.removed}`;
  }

  const time = new Date(ev.time).toLocaleTimeString();
  const feed = $("#feed");

  feed.prepend(
    el("div", { class: "item" },
      el("time", {}, time),
      el("span", { class: "tag " + ev.type }, ev.type),
      el("span", { class: "path" }, ev.path || ""),
      el("span", { class: "detail" }, detail)
    )
  );

  while (feed.children.length > 100) {
    feed.lastChild.remove();
  }
}
