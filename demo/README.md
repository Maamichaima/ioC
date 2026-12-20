# Notes demo app

A tiny in-memory notes app, used as the target project for Inception-of-Context.

## Usage

Each run starts with three sample notes (in-memory storage, nothing is saved).

    python main.py list
    python main.py add "Buy bread" --tag shopping
    python main.py search milk
    python main.py tag study
    python main.py remove 1

## Layout

- `main.py`: entry point, seeds sample notes and dispatches the command
- `notes/storage.py`: `Note` dataclass and `Storage` class (dict-based)
- `notes/service.py`: `NoteService` with validation, search and tag filter
- `notes/cli.py`: argument parsing and command dispatch
- `tests/test_service.py`: unit tests
- `ioc.config.yml`: validation command for the patch loop

## Tests

    python -m unittest discover -s tests
