from pathlib import Path
import runpy
import tempfile
import unittest


SYNC = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools/sync_harness_assets.py"))["sync"]


class SyncHarnessAssetsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for agent, section in (("cloudflare_worker", "cloudflare"), ("typescript_linting", "ts-lint")):
            self.write(f"copilot/{agent}.agent.md", f"---\nname: test\n---\n[Guide](sections/{section}/01.md)\n")
            self.write(f"copilot/sections/{section}/01.md", "Source guidance\n")
        self.write("copilot/persistent-memory.md", "Shared guidance\n")
        self.write("copilot/sections/pr-update/01-workflow.md", "# PR Update Workflow\nShared workflow\n")
        self.write("claude/agents/update-pr.md", "---\nname: update-pr\nmodel: inherit\n---\nOld workflow\n")
        self.write("claude/agents/socratic-tutor.md", "---\nname: tutor\ntools: Read, Grep, Glob\nmodel: inherit\n---\nTutor\n")
        self.write("claude/decision-log/SKILL.md", "[Script](scripts/decision_log.py)\n")
        self.write("claude/decision-log/scripts/decision_log.py", "print('portable')\n")
        self.write("tools/find_related_tests.py", "print('shared helper')\n")

    def write(self, path, content):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)

    def test_materializes_native_assets_and_is_idempotent(self):
        self.assertTrue(SYNC(self.root))
        self.assertEqual(SYNC(self.root), [])
        skill = self.root / "claude/cloudflare-worker/SKILL.md"
        self.assertIn("[Guide](references/01.md)", skill.read_text())
        self.assertTrue((skill.parent / "references/01.md").is_file())
        self.assertEqual(
            (self.root / "copilot/skills/cloudflare-worker/SKILL.md").read_text(),
            skill.read_text(),
        )
        self.assertTrue((self.root / "copilot/skills/decision-log/scripts/decision_log.py").is_file())
        tutor = (self.root / "copilot/socratic-tutor.agent.md").read_text()
        self.assertNotIn("model: inherit", tutor)
        self.assertIn('tools: ["read", "search"]', tutor)

    def test_check_detects_drift_without_overwriting(self):
        SYNC(self.root)
        target = "copilot/skills/decision-log/scripts/decision_log.py"
        self.write(target, "changed copy\n")
        self.assertIn(Path(target), SYNC(self.root, check=True))
        self.assertEqual((self.root / target).read_text(), "changed copy\n")
        self.write("claude/decision-log/scripts/decision_log.py", "print('updated source')\n")
        SYNC(self.root)
        self.assertEqual((self.root / target).read_text(), "print('updated source')\n")


if __name__ == "__main__":
    unittest.main()
