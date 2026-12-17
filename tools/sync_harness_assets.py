#!/usr/bin/env python3
"""Materialize portable assets for both harnesses; --check reports drift."""

import argparse
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]


def expected_assets(root):
    assets = {}
    for agent, skill, sections in (
        ("cloudflare_worker", "cloudflare-worker", "cloudflare"),
        ("typescript_linting", "typescript-linting", "ts-lint"),
    ):
        source = (root / "copilot" / f"{agent}.agent.md").read_text()
        source = source.replace(f"sections/{sections}/", "references/")
        source = source.replace(
            "This parent document now references section files.",
            "Read the relevant references below before implementing the task.",
        )
        assets[Path("claude") / skill / "SKILL.md"] = source.encode()
        for path in sorted((root / "copilot" / "sections" / sections).rglob("*")):
            if path.is_file():
                target = (
                    Path("claude") / skill / "references"
                    / path.relative_to(root / "copilot" / "sections" / sections)
                )
                assets[target] = path.read_bytes()

    for name in (
        "decision-log", "humanize-writing", "review-of-work", "technical-writer",
        "write-like-bob", "cloudflare-worker", "typescript-linting",
    ):
        source = Path("claude") / name
        generated = name in ("cloudflare-worker", "typescript-linting")
        files = {
            path.relative_to(root): path.read_bytes()
            for path in ([] if generated else sorted((root / source).rglob("*")))
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
        }
        files.update({path: content for path, content in assets.items() if path.is_relative_to(source)})
        for path, content in files.items():
            assets[Path("copilot/skills") / path.relative_to("claude")] = content

    tutor = (root / "claude/agents/socratic-tutor.md").read_text()
    tutor = tutor.replace("tools: Read, Grep, Glob\n", 'tools: ["read", "search"]\n')
    tutor = tutor.replace("model: inherit\n", "")
    assets[Path("copilot/socratic-tutor.agent.md")] = tutor.encode()
    assets[Path("claude/persistent-memory.md")] = (root / "copilot/persistent-memory.md").read_bytes()
    workflow = (root / "copilot/sections/pr-update/01-workflow.md").read_text()
    agent = (root / "claude/agents/update-pr.md").read_text()
    header = agent.split("---", 2)[1]
    assets[Path("claude/agents/update-pr.md")] = (
        "---" + header + "---\n\n" + workflow.replace("# PR Update Workflow", "# Update a PR from main", 1)
    ).encode()
    for harness in ("claude", "copilot"):
        assets[Path(harness) / "tools/find_related_tests.py"] = (
            root / "tools/find_related_tests.py"
        ).read_bytes()
    return assets


def sync(root, check=False):
    assets = expected_assets(root)
    mismatches = [
        path for path, content in assets.items()
        if not (root / path).is_file() or (root / path).read_bytes() != content
    ]
    if not check:
        for path in mismatches:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(assets[path])
    return mismatches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if generated assets differ")
    args = parser.parse_args()
    try:
        mismatches = sync(ROOT, check=args.check)
    except OSError as error:
        print(f"sync_harness_assets: {error}", file=sys.stderr)
        return 1
    if args.check and mismatches:
        print("Harness assets need synchronization:\n" + "\n".join(map(str, mismatches)), file=sys.stderr)
        return 1
    print(f"Harness assets {'checked' if args.check else 'synchronized'}; {len(mismatches)} differing files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
