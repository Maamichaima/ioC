"""Command-line interface for the notes app."""
from __future__ import annotations

import argparse

from .service import NoteService
from .storage import Note


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="notes", description="Tiny notes app")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add a note")
    add.add_argument("title")
    add.add_argument("--body", default="")
    add.add_argument("--tag", action="append", default=[])

    sub.add_parser("list", help="list all notes")

    search = sub.add_parser("search", help="search titles and bodies")
    search.add_argument("term")

    tag = sub.add_parser("tag", help="list notes with a tag")
    tag.add_argument("name")

    remove = sub.add_parser("remove", help="remove a note by id")
    remove.add_argument("note_id", type=int)

    return parser.parse_args(argv)


def format_note(note: Note) -> str:
    tags = f" [{', '.join(note.tags)}]" if note.tags else ""
    return f"#{note.id} {note.title}{tags}"


def dispatch(service: NoteService, args: argparse.Namespace) -> int:
    """Run the command described by args and return a process exit code."""
    if args.command == "add":
        note = service.create(args.title, body=args.body, tags=args.tag)
        print(f"added {format_note(note)}")
    elif args.command == "list":
        for note in service.storage.list_all():
            print(format_note(note))
    elif args.command == "search":
        for note in service.search(args.term):
            print(format_note(note))
    elif args.command == "tag":
        for note in service.by_tag(args.name):
            print(format_note(note))
    elif args.command == "remove":
        if service.remove(args.note_id):
            print(f"removed #{args.note_id}")
        else:
            print(f"no note with id {args.note_id}")
            return 1
    return 0
