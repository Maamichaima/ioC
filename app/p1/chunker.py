from __future__ import annotations

import ast
import hashlib
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

import sys

MAX_CHUNK_CHARS = 2000

Range = tuple[int, int, str, str]



class Chunker:

	def __init__(self, file_path: str):
		self.file_path = Path(file_path)
		self.chunks = []

	def read_file(self):
		"""Read and return the file content."""
		
		if not self.file_path.is_file():
			raise FileNotFoundError(f"File not found: {self.file_path}")
		
		return self.file_path.read_text(
            encoding="utf-8",
            errors="replace"
        )
	def get_file_type(self):
		extension = self.file_path.suffix.lower()

		if extension == ".py":
			return "python"
		else:
			return "other"
	def ast_ipmlemtation(self, content):
		tree = ast.parse(content)
		# print(tree)

		for node in ast.walk(tree):
			if isinstance(node, ast.ClassDef):
				element_type = "class"
			elif isinstance(node, ast.AsyncFunctionDef):
				element_type = "async_function"
			elif isinstance(node, ast.FunctionDef):
				element_type = "function"
			else:
				continue
			start = node.lineno
			end = node.end_lineno

			if node.decorator_list:
				start = min(
                    decorator.lineno
                    for decorator in node.decorator_list
                )
			code = "\n".join(content.splitlines()[start - 1:end])
			print(code)
			print(start, end)
			print(type(node).__name__)
			self.chunks.append({
                "type": element_type,
                "name": node.name,
                "start_line": start,
                "end_line": end,
                "decorators": [
                    ast.unparse(decorator)
                    for decorator in node.decorator_list
                ],
                "content": code
            })
		def regex_implementation():
			pass
		
		return self.chunks


chunker = Chunker("demo/main.py")

content = chunker.read_file()
# print("-----content------")
# print(content)
print("-----ast_____")
chunker.ast_ipmlemtation(content)
# chunker.regex_implementation(content)

print("-------chunks-----")
print("------------------")
print(chunker.chunks)
