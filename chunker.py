import ast
import itertools
import os
import re
import sys


class Chunker:
    def chunk(self, path):
        """Cut one text file into logical chunks."""
        # 1. Read the file as a list of lines
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            lines = f.read().split("\n")

        # 2. Give every line a label (the block it belongs to)
        ext = os.path.splitext(path)[1].lower()
        labels = None
        if ext == ".py":
            labels = self._label_python(lines)  # None if the code is broken
        elif ext == ".md":
            labels = self._label_by_title(lines, r"#{1,6} ")
        elif ext in (".yml", ".yaml"):
            labels = self._label_by_title(lines, r"[^\s#-][^:]*:")
        if labels is None:
            labels = self._label_blocks(lines)  # fallback

        # 3. Neighbour lines with the same label become one chunk
        return self._build(path, lines, labels)

    def _label_python(self, lines):
        try:
            tree = ast.parse("\n".join(lines))
        except (SyntaxError, ValueError):
            return None

        # Imports, constants, etc. keep the "<module>" label
        labels = ["<module>"] * len(lines)
        defs = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)

        def visit(nodes, prefix):
            for node in nodes:
                if not isinstance(node, defs):
                    continue
                name = prefix + node.name
                # Start at the first decorator, if there is one
                start = min([node.lineno] + [d.lineno for d in node.decorator_list])
                for i in range(start - 1, node.end_lineno):
                    labels[i] = name
                # Methods overwrite the class label on their own lines
                if isinstance(node, ast.ClassDef):
                    visit(node.body, name + ".")

        visit(tree.body, "")
        return labels

    def _label_by_title(self, lines, pattern):
        """Markdown headings or YAML top-level keys."""
        labels, name = [], "<top>"
        for line in lines:
            if re.match(pattern, line):
                name = line.strip()
            labels.append(name)
        return labels

    def _label_blocks(self, lines):
        """New block = a non-indented line after an empty line."""
        labels, name = [], "<top>"
        previous = ""
        for line in lines:
            if not previous.strip() and line[:1].strip():
                name = line.strip()[:60]
            labels.append(name)
            previous = line
        return labels

    def _build(self, path, lines, labels):
        chunks, seen = [], {}
        start = 0
        for name, group in itertools.groupby(labels):
            end = start + len(list(group))
            first, last = start, end
            start = end

            # Remove empty lines at both edges
            while first < last and not lines[first].strip():
                first += 1
            while last > first and not lines[last - 1].strip():
                last -= 1
            if first == last:
                continue

            # Same name twice in a file: add a number to keep IDs unique
            seen[name] = seen.get(name, 0) + 1
            chunk_id = f"{path}::{name}"
            if seen[name] > 1:
                chunk_id += f"#{seen[name]}"

            chunks.append({
                "id": chunk_id,
                "path": path,
                "name": name,
                "start": first + 1,
                "end": last,
                "text": "\n".join(lines[first:last]),
            })
        return chunks


if __name__ == "__main__":
    for c in Chunker().chunk(sys.argv[1]):
        print(f"--- {c['id']}  (lines {c['start']}-{c['end']})")
        print(c["text"])
