"""Entry point of the notes app."""
from __future__ import annotations

import sys

from notes.cli import dispatch, parse_args
from notes.service import NoteService

def seed(service: NoteService) -> None:
    """Fill the in-memory storage with a few sample notes."""
    service.create("Buy milk", body="Two liters, semi-skimmed", tags=["shopping"])
    service.create("Call the bank", body="About the card", tags=["admin"])
    service.create("Read about RAG", body="Embeddings and vector stores", tags=["study"])


def main(argv: list[str] | None = None) -> int: # modified main.py
    service = NoteService()
    seed(service)
    args = parse_args(argv)
    return dispatch(service, args)


if __name__ == "__main__":
    sys.exit(main())
