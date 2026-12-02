from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import deck


class DeckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.agents_md = self.root / "AGENTS.md"
        self.agents_md.write_text("# Global Agent Instructions\n", encoding="utf-8")
        self.manifest = self.root / "skills.json"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _write_manifest(self, data: dict) -> None:
        self.manifest.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def test_validate_manifest_enforces_max_skills(self) -> None:
        data = {
            "version": 2,
            "max_skills": 1,
            "skills": [
                {"name": "design-suji", "source": "local", "role": "local"},
                {
                    "name": "animate",
                    "source": "github",
                    "repository": "emilkowalski/skills",
                    "path": "skills/animate",
                    "revision": "0f2e23b1234567890",
                    "role": "motion",
                },
            ],
        }
        errors = deck.validate_manifest(data)
        self.assertTrue(any("exceeds max_skills" in e for e in errors))

    def test_doctor_passes_when_symlinks_and_skills_exist(self) -> None:
        self._write_manifest(
            {
                "version": 2,
                "max_skills": 20,
                "skills": [{"name": "design-suji", "source": "local", "role": "local"}],
            }
        )
        deck.ensure_symlinks(self.home, self.agents_md)
        skill_dir = self.home / ".agents" / "skills" / "design-suji"
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text("# design-suji\n", encoding="utf-8")

        ok, report = deck.doctor(self.manifest, self.agents_md, self.home)
        self.assertTrue(ok, "\n".join(report))

    def test_ensure_symlinks_refuses_to_overwrite_regular_file(self) -> None:
        codex_agents = self.home / ".codex" / "AGENTS.md"
        codex_agents.parent.mkdir(parents=True)
        codex_agents.write_text("manual file", encoding="utf-8")

        with self.assertRaises(RuntimeError):
            deck.ensure_symlinks(self.home, self.agents_md)

    def test_sync_copies_github_skill_preserves_local_cleans_orphans_and_syncs_antigravity(self) -> None:
        self._write_manifest(
            {
                "version": 2,
                "max_skills": 20,
                "skills": [
                    {"name": "design-suji", "source": "local", "role": "local"},
                    {
                        "name": "learn-taste",
                        "source": "github",
                        "repository": "emilkowalski/skills",
                        "path": "skills/learn-taste",
                        "revision": "abcdef1234567890",
                        "allow_model_invocation": True,
                        "role": "taste",
                    },
                ],
            }
        )
        local_dir = self.home / ".agents" / "skills" / "design-suji"
        local_dir.mkdir(parents=True)
        (local_dir / "SKILL.md").write_text("# keep me\n", encoding="utf-8")

        orphan_dir = self.home / ".agents" / "skills" / "old-hub"
        orphan_dir.mkdir(parents=True)
        (orphan_dir / "SKILL.md").write_text("# delete me\n", encoding="utf-8")

        ag_cfg = self.home / ".gemini" / "config" / "skills.json"
        ag_cfg.parent.mkdir(parents=True)
        ag_cfg.write_text(
            json.dumps(
                {"entries": [{"path": "~/.agents/skills", "include_only": ["old-hub"]}]}
            ),
            encoding="utf-8",
        )

        def fake_run_cmd(args: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
            if "clone" in args:
                clone_dir = Path(args[-1])
                skill_src = clone_dir / "skills" / "learn-taste"
                skill_src.mkdir(parents=True)
                (clone_dir / "LICENSE").write_text("MIT\n", encoding="utf-8")
                (skill_src / "SKILL.md").write_text(
                    "---\nname: learn-taste\ndisable-model-invocation: true\n---\n# learn-taste\n",
                    encoding="utf-8",
                )
            return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

        deck.sync(
            self.manifest,
            self.agents_md,
            self.home,
            link=True,
            clean=True,
            run_cmd=fake_run_cmd,
        )

        synced_md = self.home / ".agents" / "skills" / "learn-taste" / "SKILL.md"
        self.assertTrue(synced_md.exists())
        self.assertNotIn("disable-model-invocation: true", synced_md.read_text(encoding="utf-8"))
        self.assertTrue((self.home / ".agents" / "skills" / "learn-taste" / "LICENSE").exists())
        self.assertEqual((local_dir / "SKILL.md").read_text(encoding="utf-8"), "# keep me\n")
        self.assertFalse(orphan_dir.exists())

        updated_cfg = json.loads(ag_cfg.read_text(encoding="utf-8"))
        self.assertEqual(updated_cfg["entries"][0]["include_only"], ["design-suji", "learn-taste"])

        ok, report = deck.doctor(self.manifest, self.agents_md, self.home)
        self.assertTrue(ok, "\n".join(report))

    def test_check_updates_reports_diff(self) -> None:
        self._write_manifest(
            {
                "version": 2,
                "max_skills": 20,
                "skills": [
                    {
                        "name": "grilling",
                        "source": "github",
                        "repository": "mattpocock/skills",
                        "path": "skills/productivity/grilling",
                        "revision": "1111111aaaaaaaa",
                        "role": "planning",
                    }
                ],
            }
        )

        def fake_run_cmd(args: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
            return subprocess.CompletedProcess(
                args, 0, stdout="2222222bbbbbbbb\tHEAD\n", stderr=""
            )

        rows = deck.check_updates(self.manifest, run_cmd=fake_run_cmd)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "update-available")
        self.assertEqual(rows[0]["pinned"], "1111111")
        self.assertEqual(rows[0]["latest"], "2222222")


if __name__ == "__main__":
    unittest.main()
