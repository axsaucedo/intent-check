"""jot: short notes in one file."""
import json
import os
import sys

FILE = os.environ.get("JOT_FILE", "jot.json")


def load():
    if not os.path.exists(FILE):
        return []
    with open(FILE) as f:
        return json.load(f)


def save(notes):
    with open(FILE, "w") as f:
        json.dump(notes, f)


def add(text):
    notes = load()
    number = max((n["id"] for n in notes), default=0) + 1
    notes.append({"id": number, "text": text})
    save(notes)
    return number


def delete(number):
    notes = load()
    rest = [n for n in notes if n["id"] != number]
    if len(rest) == len(notes):
        raise KeyError(number)
    save(rest)


def export(path):
    with open(path, "w") as f:
        json.dump(load(), f, indent=2)


def main(argv):
    if not argv:
        print("usage: jot add TEXT | list | delete ID [--yes] | export FILE", file=sys.stderr)
        return 2
    command, args = argv[0], argv[1:]
    if command == "add":
        print(add(" ".join(args)))
    elif command == "list":
        for n in reversed(load()):
            print(n["id"], n["text"])
    elif command == "delete":
        try:
            delete(int(args[0]))
        except KeyError:
            print("no such note", file=sys.stderr)
            return 1
    elif command == "export":
        export(args[0])
    else:
        print("unknown command: " + command, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
