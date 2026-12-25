"""In-memory storage for notes."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Note:
    """A single note."""

    id: int
    title: str
    body: str = ""
    tags: list[str] = field(default_factory=list)


class Storage:
    """Keeps notes in a dict, keyed by their id."""

    def __init__(self) -> None:
        self._notes: dict[int, Note] = {}
        self._next_id = 1

    def add(self, title: str, body: str = "", tags: list[str] | None = None) -> Note:
        note = Note(id=self._next_id, title=title, body=body, tags=tags or [])
        self._notes[note.id] = note
        self._next_id += 1
        return note

    def get(self, note_id: int) -> Note | None:
        return self._notes.get(note_id)

    def list_all(self) -> list[Note]:
        return list(self._notes.values())

    def delete(self, note_id: int) -> bool:
        if note_id in self._notes:
            del self._notes[note_id]
            return True
        return False 
