#!/usr/bin/env python3
"""Store session decisions in a local, harness-independent SQLite database."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sqlite3
import sys
import uuid


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def database_path():
    state = os.environ.get("XDG_STATE_HOME")
    if state and not Path(state).is_absolute():
        raise ValueError("XDG_STATE_HOME must be an absolute path")
    return (Path(state) if state else Path.home() / ".local" / "state") / "agent-bob" / "decisions.sqlite3"


def connect(path, mode="capture"):
    if mode in ("ro", "rw"):
        if path.stat().st_mode & 0o077:
            raise ValueError(f"database must not be accessible to group or others: {path}")
        db = sqlite3.connect(path.resolve().as_uri() + f"?mode={mode}", uri=True)
        if mode == "ro":
            db.execute("PRAGMA query_only = ON")
        return db
    path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    # SQLite creates its journal with permissions derived from the database.
    fd = os.open(path, os.O_CREAT | os.O_WRONLY, 0o600)
    os.close(fd)
    if path.stat().st_mode & 0o077:
        raise ValueError(f"database must not be accessible to group or others: {path}")
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY, label TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL REFERENCES sessions(id),
            created_at TEXT NOT NULL,
            title TEXT NOT NULL,
            options TEXT NOT NULL,
            choice TEXT NOT NULL,
            reasoning TEXT NOT NULL,
            changes TEXT NOT NULL DEFAULT '[]',
            evidence TEXT NOT NULL DEFAULT '[]',
            timing TEXT NOT NULL DEFAULT 'contemporaneous'
        );
    """)
    db.execute("BEGIN IMMEDIATE")
    columns = {row[1] for row in db.execute("PRAGMA table_info(decisions)")}
    for column, default in (
        ("changes", "'[]'"), ("evidence", "'[]'"), ("timing", "'unknown'")
    ):
        if column not in columns:
            db.execute(f"ALTER TABLE decisions ADD COLUMN {column} TEXT NOT NULL DEFAULT {default}")
    return db


def read_object():
    value = json.load(sys.stdin)
    if not isinstance(value, dict):
        raise ValueError("input must be a JSON object")
    return value


def text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def strings(value, field):
    if not isinstance(value, list):
        raise ValueError(f"{field} must be an array of non-empty strings")
    return [text(item, field) for item in value]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--db", type=Path, help="database path (relative to the current directory if not absolute)"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("start", help="create a session; read label from JSON on stdin")
    add = commands.add_parser("add", help="record a decision from JSON on stdin")
    add.add_argument("--session", required=True)
    show = commands.add_parser("show", help="show a session and its decisions")
    show.add_argument("--session", required=True)
    commands.add_parser("sessions", help="list recorded sessions")
    clear = commands.add_parser("clear", help="delete one session and its decisions")
    clear.add_argument("--session", required=True)
    clear.add_argument("--confirm", action="store_true", required=True, help="confirm session deletion")
    reset = commands.add_parser("reset", help="delete all sessions and decisions in this database")
    reset.add_argument("--confirm", action="store_true", required=True, help="confirm database reset")
    args = parser.parse_args()

    try:
        if args.command == "start":
            label = text(read_object().get("label"), "label")
        elif args.command == "add":
            data = read_object()
            title = text(data.get("title"), "title")
            options = data.get("options")
            if not isinstance(options, list) or not options:
                raise ValueError("options must be a non-empty array of strings")
            options = [text(option, "option") for option in options]
            if len(set(options)) != len(options):
                raise ValueError("options must be distinct")
            choice = text(data.get("choice"), "choice")
            if choice not in options:
                raise ValueError("choice must match an option")
            reasoning = text(data.get("reasoning"), "reasoning")
            changes = strings(data.get("changes", []), "changes")
            evidence = strings(data.get("evidence", []), "evidence")
            timing = data.get("timing", "contemporaneous")
            if timing not in ("contemporaneous", "retrospective"):
                raise ValueError("timing must be contemporaneous or retrospective")

        with connect(
            args.db if args.db is not None else database_path(),
            mode=("ro" if args.command in ("show", "sessions")
                  else "rw" if args.command in ("clear", "reset") else "capture"),
        ) as db:
            db.row_factory = sqlite3.Row
            if args.command == "start":
                result = {"id": str(uuid.uuid4()), "label": label, "created_at": timestamp()}
                db.execute("INSERT INTO sessions VALUES (:id, :label, :created_at)", result)
            elif args.command == "add":
                if not db.execute("SELECT 1 FROM sessions WHERE id = ?", (args.session,)).fetchone():
                    raise ValueError("session not found")
                created_at = timestamp()
                cursor = db.execute(
                    "INSERT INTO decisions "
                    "(session_id, created_at, title, options, choice, reasoning, changes, evidence, timing) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (args.session, created_at, title, json.dumps(options), choice, reasoning,
                     json.dumps(changes), json.dumps(evidence), timing),
                )
                result = {"id": cursor.lastrowid, "session_id": args.session, "created_at": created_at}
            elif args.command == "clear":
                # Lock before checking identity so concurrent clear calls cannot both succeed.
                db.execute("BEGIN IMMEDIATE")
                if not db.execute("SELECT 1 FROM sessions WHERE id = ?", (args.session,)).fetchone():
                    raise ValueError("session not found")
                cursor = db.execute("DELETE FROM decisions WHERE session_id = ?", (args.session,))
                result = {"session_id": args.session, "cleared_decisions": cursor.rowcount, "cleared": True}
                db.execute("DELETE FROM sessions WHERE id = ?", (args.session,))
            elif args.command == "reset":
                db.execute("BEGIN IMMEDIATE")
                decisions = db.execute("DELETE FROM decisions").rowcount
                sessions = db.execute("DELETE FROM sessions").rowcount
                result = {"reset": True, "cleared_sessions": sessions, "cleared_decisions": decisions}
            elif args.command == "show":
                session = db.execute("SELECT * FROM sessions WHERE id = ?", (args.session,)).fetchone()
                if session is None:
                    raise ValueError("session not found")
                decisions = [dict(row) for row in db.execute(
                    "SELECT * "
                    "FROM decisions WHERE session_id = ? ORDER BY id", (args.session,)
                )]
                for decision in decisions:
                    decision["options"] = json.loads(decision["options"])
                    decision["changes"] = json.loads(decision.get("changes", "[]"))
                    decision["evidence"] = json.loads(decision.get("evidence", "[]"))
                    decision.setdefault("timing", "unknown")
                result = {"session": dict(session), "decisions": decisions}
            else:
                result = [dict(row) for row in db.execute(
                    "SELECT * FROM sessions ORDER BY created_at, id"
                )]
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (OSError, sqlite3.Error, ValueError) as error:
        print(f"decision_log: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
