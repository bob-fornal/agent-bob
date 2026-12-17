import json
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "decision_log.py"
BUNDLED_SCRIPT = SCRIPT.parents[1] / "claude" / "decision-log" / "scripts" / "decision_log.py"


class DecisionLogTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.env = {**os.environ, "XDG_STATE_HOME": self.temp.name}

    def run_log(self, *args, data=None, raw=None, cwd=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            input=raw if raw is not None else json.dumps(data),
            capture_output=True, text=True, env=self.env, cwd=cwd,
        )

    def start(self, label):
        result = self.run_log("start", data={"label": label})
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["id"]

    def test_decisions_persist_and_are_isolated_by_session(self):
        first = self.start("first session")
        second = self.start("second session")
        data = {
            "title": "Storage",
            "options": ["SQLite", "JSON files"],
            "choice": "SQLite",
            "reasoning": "SQLite supports concurrent writes.",
        }
        added = self.run_log("add", "--session", first, data=data)
        self.assertEqual(added.returncode, 0, added.stderr)
        result = self.run_log("show", "--session", first)
        self.assertEqual(result.returncode, 0, result.stderr)
        decision = json.loads(result.stdout)["decisions"][0]
        for key, value in data.items():
            self.assertEqual(decision[key], value)
        self.assertEqual(json.loads(self.run_log("show", "--session", second).stdout)["decisions"], [])
        self.assertEqual(len(json.loads(self.run_log("sessions").stdout)), 2)
        database = Path(self.temp.name) / "agent-bob" / "decisions.sqlite3"
        self.assertEqual(database.stat().st_mode & 0o777, 0o600)

    def test_invalid_decisions_and_unknown_sessions_are_rejected(self):
        session = self.start("test")
        data = {"title": "Storage", "options": ["SQLite"], "choice": "JSON", "reasoning": "why"}
        invalid = self.run_log("add", "--session", session, data=data)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertIn("choice must match an option", invalid.stderr)
        data["choice"] = "SQLite"
        missing = self.run_log("add", "--session", "missing", data=data)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("session not found", missing.stderr)
        malformed = self.run_log("add", "--session", session, raw="{")
        self.assertNotEqual(malformed.returncode, 0)
        self.assertIn("decision_log:", malformed.stderr)
        self.assertEqual(json.loads(self.run_log("show", "--session", session).stdout)["decisions"], [])

    def test_rejects_database_with_insecure_permissions(self):
        self.start("test")
        database = Path(self.temp.name) / "agent-bob" / "decisions.sqlite3"
        database.chmod(0o644)
        result = self.run_log("sessions")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must not be accessible", result.stderr)

    def test_concurrent_writers_preserve_each_decision(self):
        session = self.start("concurrent")

        def add(index):
            return self.run_log("add", "--session", session, data={
                "title": f"Decision {index}",
                "options": ["yes", "no"],
                "choice": "yes",
                "reasoning": "Chosen for this task.",
            })

        with ThreadPoolExecutor(max_workers=8) as executor:
            results = list(executor.map(add, range(8)))
        for result in results:
            self.assertEqual(result.returncode, 0, result.stderr)
        decisions = json.loads(self.run_log("show", "--session", session).stdout)["decisions"]
        self.assertEqual({item["title"] for item in decisions}, {f"Decision {i}" for i in range(8)})

    def test_project_local_database_uses_selected_path_for_all_commands(self):
        project = Path(self.temp.name) / "project"
        project.mkdir()
        subprocess.run(["git", "init", "-q", str(project)], check=True)
        (project / ".gitignore").write_text("/.agent-bob/\n")
        db = project / ".agent-bob" / "decisions.sqlite3"
        args = ("--db", ".agent-bob/decisions.sqlite3")
        started = self.run_log(*args, "start", data={"label": "local"}, cwd=project)
        self.assertEqual(started.returncode, 0, started.stderr)
        session = json.loads(started.stdout)["id"]
        added = self.run_log(*args, "add", "--session", session, data={
            "title": "Local storage", "options": ["local", "home"],
            "choice": "local", "reasoning": "Keep the log with the project.",
        }, cwd=project)
        self.assertEqual(added.returncode, 0, added.stderr)
        shown = self.run_log(*args, "show", "--session", session, cwd=project)
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertEqual(json.loads(shown.stdout)["decisions"][0]["choice"], "local")
        listed = self.run_log(*args, "sessions", cwd=project)
        self.assertEqual(json.loads(listed.stdout)[0]["id"], session)
        self.assertEqual(db.stat().st_mode & 0o777, 0o600)
        ignored = subprocess.run(
            ["git", "-C", str(project), "check-ignore", "-q", str(db)], check=False
        )
        self.assertEqual(ignored.returncode, 0)
        self.assertFalse((Path(self.temp.name) / "agent-bob" / "decisions.sqlite3").exists())

    def test_change_evidence_and_retrospective_timing_are_preserved(self):
        session = self.start("checkpoints")
        data = {
            "title": "Checkpoint for decision 1",
            "options": ["Keep interface"],
            "choice": "Keep interface",
            "reasoning": "Reconstructed from the task transcript.",
            "changes": ["src/api.py:parse validates the input"],
            "evidence": ["python3 -m unittest: observed 4 passed"],
            "timing": "retrospective",
        }
        result = self.run_log("add", "--session", session, data=data)
        self.assertEqual(result.returncode, 0, result.stderr)
        decision = json.loads(self.run_log("show", "--session", session).stdout)["decisions"][0]
        for key, value in data.items():
            self.assertEqual(decision[key], value)
        for field, invalid in (("changes", "not a list"), ("evidence", [1]), ("timing", [])):
            with self.subTest(field=field):
                result = self.run_log("add", "--session", session, data={**data, field: invalid})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("decision_log:", result.stderr)

    def test_read_commands_do_not_create_database(self):
        for command in (("sessions",), ("show", "--session", "missing")):
            with self.subTest(command=command):
                result = self.run_log(*command)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("decision_log:", result.stderr)
                self.assertFalse((Path(self.temp.name) / "agent-bob").exists())

    def test_legacy_database_read_is_unchanged_and_write_migrates(self):
        path = Path(self.temp.name) / "legacy.sqlite3"
        with sqlite3.connect(path) as db:
            db.executescript("""
                CREATE TABLE sessions (id TEXT PRIMARY KEY, label TEXT, created_at TEXT);
                CREATE TABLE decisions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT,
                    created_at TEXT, title TEXT, options TEXT, choice TEXT, reasoning TEXT
                );
                INSERT INTO sessions VALUES ('old', 'legacy', '2026-01-01');
                INSERT INTO decisions (session_id, created_at, title, options, choice, reasoning)
                VALUES ('old', '2026-01-01', 'Original', '["A"]', 'A', 'Original rationale');
            """)
        path.chmod(0o600)
        before = path.read_bytes()
        shown = self.run_log("--db", str(path), "show", "--session", "old")
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertEqual(path.read_bytes(), before)
        decision = json.loads(shown.stdout)["decisions"][0]
        self.assertEqual(decision["timing"], "unknown")
        self.assertEqual(decision["changes"], [])
        added = self.run_log("--db", str(path), "add", "--session", "old", data={
            "title": "Next", "options": ["B"], "choice": "B", "reasoning": "New choice",
        })
        self.assertEqual(added.returncode, 0, added.stderr)
        shown = self.run_log("--db", str(path), "show", "--session", "old")
        decisions = json.loads(shown.stdout)["decisions"]
        self.assertEqual([row["timing"] for row in decisions], ["unknown", "contemporaneous"])

    def test_bundled_script_runs_outside_checkout(self):
        installed = Path(self.temp.name) / "installed" / "decision_log.py"
        installed.parent.mkdir()
        shutil.copyfile(BUNDLED_SCRIPT, installed)
        result = subprocess.run(
            [sys.executable, str(installed), "start"],
            input='{"label": "portable"}', capture_output=True, text=True,
            cwd=self.temp.name, env=self.env,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["label"], "portable")

    def test_clear_requires_confirmation_and_preserves_other_sessions(self):
        first = self.start("first")
        second = self.start("second")
        data = {"title": "Choice", "options": ["A"], "choice": "A", "reasoning": "Required"}
        for session in (first, second):
            added = self.run_log("add", "--session", session, data=data)
            self.assertEqual(added.returncode, 0, added.stderr)
        unconfirmed = self.run_log("clear", "--session", first)
        self.assertNotEqual(unconfirmed.returncode, 0)
        self.assertEqual(len(json.loads(self.run_log("sessions").stdout)), 2)
        cleared = self.run_log("clear", "--session", first, "--confirm")
        self.assertEqual(cleared.returncode, 0, cleared.stderr)
        self.assertEqual(json.loads(cleared.stdout), {
            "session_id": first, "cleared_decisions": 1, "cleared": True,
        })
        shown = self.run_log("show", "--session", first)
        self.assertNotEqual(shown.returncode, 0)
        self.assertIn("session not found", shown.stderr)
        self.assertEqual([row["id"] for row in json.loads(self.run_log("sessions").stdout)], [second])
        self.assertEqual(len(json.loads(self.run_log("show", "--session", second).stdout)["decisions"]), 1)
        database = Path(self.temp.name) / "agent-bob" / "decisions.sqlite3"
        with sqlite3.connect(database) as db:
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM decisions WHERE session_id = ?", (first,)
            ).fetchone()[0], 0)
        repeated = self.run_log("clear", "--session", first, "--confirm")
        self.assertNotEqual(repeated.returncode, 0)
        self.assertIn("session not found", repeated.stderr)

    def test_clear_missing_database_does_not_create_it(self):
        result = self.run_log("clear", "--session", "missing", "--confirm")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((Path(self.temp.name) / "agent-bob").exists())

    def test_clear_empty_session(self):
        session = self.start("empty")
        result = self.run_log("clear", "--session", session, "--confirm")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["cleared_decisions"], 0)
        self.assertEqual(json.loads(self.run_log("sessions").stdout), [])

    def test_clear_rolls_back_if_session_deletion_fails(self):
        session = self.start("rollback")
        self.run_log("add", "--session", session, data={
            "title": "Keep", "options": ["A"], "choice": "A", "reasoning": "Required",
        })
        database = Path(self.temp.name) / "agent-bob" / "decisions.sqlite3"
        with sqlite3.connect(database) as db:
            db.executescript("""
                CREATE TRIGGER prevent_session_delete BEFORE DELETE ON sessions
                BEGIN SELECT RAISE(ABORT, 'blocked deletion'); END;
            """)
        result = self.run_log("clear", "--session", session, "--confirm")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("blocked deletion", result.stderr)
        shown = self.run_log("show", "--session", session)
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertEqual(len(json.loads(shown.stdout)["decisions"]), 1)

    def test_reset_requires_confirmation_and_clears_only_selected_database(self):
        sessions = [self.start("first"), self.start("second")]
        for session in sessions:
            added = self.run_log("add", "--session", session, data={
                "title": "Choice", "options": ["A"], "choice": "A", "reasoning": "Required",
            })
            self.assertEqual(added.returncode, 0, added.stderr)
        other = Path(self.temp.name) / "other.sqlite3"
        started = self.run_log("--db", str(other), "start", data={"label": "unrelated database"})
        self.assertEqual(started.returncode, 0, started.stderr)
        unconfirmed = self.run_log("reset")
        self.assertNotEqual(unconfirmed.returncode, 0)
        self.assertEqual(len(json.loads(self.run_log("sessions").stdout)), 2)
        result = self.run_log("reset", "--confirm")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "reset": True, "cleared_sessions": 2, "cleared_decisions": 2,
        })
        self.assertEqual(json.loads(self.run_log("sessions").stdout), [])
        self.assertEqual(len(json.loads(self.run_log("--db", str(other), "sessions").stdout)), 1)
        database = Path(self.temp.name) / "agent-bob" / "decisions.sqlite3"
        with sqlite3.connect(database) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM decisions").fetchone()[0], 0)
        self.start("reusable")
        self.assertEqual(len(json.loads(self.run_log("sessions").stdout)), 1)

    def test_reset_missing_database_does_not_create_it(self):
        result = self.run_log("reset", "--confirm")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((Path(self.temp.name) / "agent-bob").exists())


if __name__ == "__main__":
    unittest.main()
