// Small helpers for working with the HTML document.
export const $ = (selector) => document.querySelector(selector);

export function el(tag, attrs = {}, ...kids) {
  const node = document.createElement(tag);

  for (const [key, value] of Object.entries(attrs)) {
    if (key.startsWith("on")) {
      node.addEventListener(key.slice(2), value);
    } else if (key === "class") {
      node.className = value;
    } else {
      node.setAttribute(key, value);
    }
  }

  // Strings are appended as text, not interpreted as HTML.
  node.append(...kids);
  return node;
}
