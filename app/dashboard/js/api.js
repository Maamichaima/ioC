import { $ } from "./dom.js";

export async function api(path) {
  const response = await fetch(path);

  if (!response.ok) {
    throw new Error(`${response.status} on ${path}`);
  }

  return response.json();
}

export function showError(message) {
  const banner = $("#banner");
  banner.hidden = !message;
  banner.textContent = message || "";
}

export async function post(path, body) {
  const r = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.detail || `${r.status} on ${path}`);
  return data;
}