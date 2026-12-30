"""Run with Python 3.10+. Pass an optional local Git cache as the only argument."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

mesh = Path(__file__).resolve().parents[1] / "mesh.py"
cache = ["--cache", sys.argv[1]] if len(sys.argv) > 1 else []


def run(*args, fail=False):
    result = subprocess.run([sys.executable, mesh, *args], capture_output=True, text=True)
    if (result.returncode != 0) != fail:
        raise RuntimeError(result.stdout + result.stderr)


with tempfile.TemporaryDirectory() as tmp:
    absent = Path(tmp) / "absent"
    run("init", absent, "--cache", Path(tmp) / "empty-cache", fail=True)
    assert not absent.exists()
    for team, client, count in [('general', 'codex', 3), ('studio', 'opencode', 4), ('studio', 'claude', 4), ('film', 'codex', 10)]:
        root = Path(tmp) / (team + "-" + client)
        run("init", root, "--team", team, "--client", client, "--brief", "交付活动方案", *cache)
        manifest = json.loads((root / "workspace.json").read_text())
        assert len(manifest["roles"]) == count
        assert ("skills" in manifest["sources"]) == (team != "general")
        assert (root / "BRIEF.md").read_text().strip() == "交付活动方案"
        if team == "film":
            critic = (root / "roles/audience/AGENTS.md").read_text()
            assert "REVIEW.md" in critic and "BRIEF.md" not in critic
            assert "交付活动方案" not in (root / "REVIEW.md").read_text()
            assert sum(len(r["skills"]) for r in manifest["roles"]) == 23
        if client == "claude":
            assert len(list(root.glob("roles/*/CLAUDE.md"))) == count
        original = (root / "workspace.json").read_text()
        for invalid in ([], {"client": ["codex"]}, {**manifest, "sources": {}}):
            (root / "workspace.json").write_text(json.dumps(invalid))
            run("verify", root, fail=True)
        (root / "workspace.json").write_text(original)
        note = next(root.glob("roles/*/HANDOFF.md"))
        note.write_text("Keep me")
        run("init", root, fail=True)
        assert note.read_text() == "Keep me"
        moved = root.rename(root.with_name(root.name + " moved"))
        run("verify", moved)
        location = ".claude" if client == "claude" else ".agents"
        next(moved.glob(f"roles/*/{location}/skills/agent-ops/SKILL.md")).unlink()
        run("verify", moved, fail=True)
        print(team, client, "passed")
