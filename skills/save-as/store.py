#!/usr/bin/env python3
"""Storage for the /save-as skill.

  store.py upsert ENTRY.json    add an entry, replacing any with the same session_id
  store.py older-than DAYS      print session_ids saved more than DAYS ago
  store.py remove ID [ID ...]   delete entries by session_id
  store.py selftest             run against a throwaway file
"""
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone

PATH = os.path.expanduser(os.environ.get("SAVE_AS_FILE", "~/.claude-save-as.json"))
REQUIRED = {
    "session_id", "emoji", "slug", "title", "description", "tags", "priority",
    "last_user_message", "last_assistant_response", "cwd", "agent", "saved_at",
}
PRIORITIES = {None, "p1", "p2", "p3"}


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def load():
    if not os.path.exists(PATH):
        return {"version": 1, "sessions": []}
    with open(PATH) as f:
        return json.load(f)


def write(data):
    data["sessions"].sort(key=lambda s: parse_time(s["saved_at"]), reverse=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(PATH))
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, PATH)


def validate(entry):
    missing = REQUIRED - entry.keys()
    if missing:
        sys.exit(f"missing keys: {sorted(missing)}")
    if entry["priority"] not in PRIORITIES:
        sys.exit(f"priority must be p1, p2, p3 or null, got {entry['priority']!r}")
    if not isinstance(entry["tags"], list):
        sys.exit("tags must be a list")
    if not (entry["agent"] is None or isinstance(entry["agent"], str)):
        sys.exit("agent must be a string or null")
    parse_time(entry["saved_at"])


def upsert(entry_path):
    with open(entry_path) as f:
        entry = json.load(f)
    validate(entry)
    data = load()
    data["sessions"] = [s for s in data["sessions"] if s["session_id"] != entry["session_id"]]
    data["sessions"].append(entry)
    write(data)
    print(f"saved {entry['slug']} ({entry['session_id']})")


def older_than(days):
    cutoff = datetime.now(timezone.utc) - timedelta(days=int(days))
    for s in load()["sessions"]:
        if parse_time(s["saved_at"]) < cutoff:
            print(s["session_id"])


def remove(ids):
    data = load()
    before = len(data["sessions"])
    data["sessions"] = [s for s in data["sessions"] if s["session_id"] not in ids]
    write(data)
    print(f"removed {before - len(data['sessions'])}")


def selftest():
    global PATH
    with tempfile.TemporaryDirectory() as d:
        PATH = os.path.join(d, "store.json")
        old = (datetime.now(timezone.utc) - timedelta(days=40)).isoformat()
        base = {k: "x" for k in REQUIRED} | {"tags": [], "priority": None}
        for sid, at in [("a", old), ("b", "2099-01-01T00:00:00Z")]:
            entry_path = os.path.join(d, "e.json")
            with open(entry_path, "w") as f:
                json.dump(base | {"session_id": sid, "saved_at": at}, f)
            upsert(entry_path)
        upsert(entry_path)  # re-saving "b" must not duplicate it
        assert [s["session_id"] for s in load()["sessions"]] == ["b", "a"]
        remove({"a"})
        assert [s["session_id"] for s in load()["sessions"]] == ["b"]
    print("ok")


if __name__ == "__main__":
    cmd, *args = sys.argv[1:] or ["help"]
    if cmd == "upsert":
        upsert(args[0])
    elif cmd == "older-than":
        older_than(args[0])
    elif cmd == "remove":
        remove(set(args))
    elif cmd == "selftest":
        selftest()
    else:
        sys.exit(__doc__)
