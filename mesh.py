#!/usr/bin/env python3
"""Create portable role directories from public skills. No agent processes."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

SOURCES = {
    "agent-ops": "1da0444a55c760dc95f082e5af4566fe6b7fbb8b",
    "skills": "9ce085f2ba732f38548018acf56b9e78521e1fcd",
}
CLIENTS = {"codex": ".agents", "opencode": ".agents", "claude": ".claude"}
TEAMS = {
    "general": {
        "lead": "Clarify the brief and acceptance criteria. Review the evidence before sign-off.",
        "maker": "Produce the requested deliverable and record the exact checks you ran.",
        "reviewer": "Independently test the deliverable against the brief. Report gaps, do not edit it.",
    },
    "film": {
        "story-lead": "Own the treatment and coordinate the team. Bring creative choices, cost and release decisions to the human producer.",
        "staging": "Develop an independent interpretation of motivation, gesture and blocking. Mark the beats that change the story.",
        "reference-desk": "Study authorized references. Separate timecoded observations from interpretation and propose one experiment.",
        "voice": "Prepare vocal direction, takes and stem specifications. Use makucut-lyricist only for requested original Mandarin text work.",
        "score": "Plan instrumentation, pacing and mix priorities. Document which stems and versions the editor needs.",
        "boards": "Turn the treatment into a shot table and previsualization plan. Map approved shots with makucut-creator.",
        "assets": "Prepare a shot-specific visual asset list, continuity checks and provenance notes. Do not spend or render without approval.",
        "cut": "Design the cut and sound cues. Record durations, transitions, dialogue clarity and export checks.",
        "cover": "Develop poster, cover and title layout options from approved imagery. Check legibility at thumbnail size.",
        "audience": "Review only the supplied review package. Record the first viewing and specific evidence before reading any rationale. Do not edit the candidate.",
    },
    "studio": {
        "producer": "Set the audience, duration and review criteria. Confirm the storyboard before production.",
        "director": "Draft a timed shot list with subject, action, framing and transitions. Use makucut-director.",
        "creator": "Use makucut-creator to map approved shots to a draft. List missing inputs before any upload.",
        "critic": "Check timing, continuity and readability independently. Separate script feedback from observed playback.",
    },
}
BRIEFS = {
    "general": "Write a one-page volunteer onboarding guide. Include first-day steps, a contact placeholder and a checklist.",
    "film": "Human producer: commission a 30-second vertical short about a returned umbrella. Offer a silent cut and an optional original vocal concept. Deliver a treatment, six shots, sound plan, cover layout and independent review. Text only.",
    "studio": "Plan a silent 30-second vertical short about a city after rain. Six shots, one recurring umbrella. Deliver a shot table and review notes. No uploads or generation.",
}
EXTRA = {
    "director": "makucut-director", "creator": "makucut-creator",
    "story-lead": "makucut-director", "boards": "makucut-creator",
    "voice": "makucut-lyricist",
}


def required(role, lead):
    names = ["agent-ops", "agent-dispatch" if role == lead else "agent-worker"]
    if role in EXTRA:
        names.append(EXTRA[role])
    return names


def export(repo, cache, dest):
    source = str(cache.resolve() / repo) if cache else f"https://github.com/makucut/{repo}.git"
    rev = SOURCES[repo]
    if cache and not (cache / repo).is_dir():
        raise SystemExit(f"Missing local clone: {cache / repo}")
    # Avoid inheriting a caller's repository or staging area inside the temporary checkout.
    env = os.environ.copy()
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES"):
        env.pop(key, None)
    env["GIT_TERMINAL_PROMPT"] = "0"

    def git(*args):
        subprocess.run(["git", "-C", str(dest), *args], check=True,
                       env=env)

    dest.mkdir()
    git("init", "-q")
    git("fetch", "-q", "--no-tags", "--depth=1", source, rev)
    names = ["agent-ops", "agent-worker", "agent-dispatch"] if repo == "agent-ops" else sorted(set(EXTRA.values()))
    git("checkout", rev, "--", "LICENSE", *["skills/" + n for n in names])


def write(path, text):
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def init(root, team, brief, cache, client):
    if root.exists() or root.is_symlink():
        raise SystemExit("Destination exists. Select a new directory to preserve edits.")
    if brief is not None and not brief.strip():
        raise SystemExit("Provide a non-empty brief or omit --brief for an example.")
    roles = TEAMS[team]
    lead = next(iter(roles))
    repos = ["agent-ops"] + (["skills"] if team in ("studio", "film") else [])
    with tempfile.TemporaryDirectory() as tmp:
        sources = Path(tmp)
        for repo in repos:
            export(repo, cache, sources / repo)
        destination = root
        with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".mesh-") as staging:
            root = Path(staging) / "workspace"
            root.mkdir(mode=0o700)
            (root / "licenses").mkdir()
            (root / "work").mkdir()
            # Preserve the empty deliverables directory across a Git round trip.
            (root / "work" / ".gitkeep").touch()
            for repo in repos:
                shutil.copyfile(sources / repo / "LICENSE", root / "licenses" / (repo + ".txt"))
            write(root / "BRIEF.md", brief or BRIEFS[team])
            write(root / "AGENTS.md", f"""# Team instructions
Read the brief named in your own role instructions. Start with {lead}. Save deliverables under work/.
Team roster (specialists join as needed): {', '.join(roles)}. Work within the user's scope. Ask before spending, publishing or uploading.
For live coordination, read agent-ops fully, use the configured ao authority and check the current task.
Do not register an existing role automatically. In offline practice, hand files to the next person manually.
An offline handoff is not a live task update. Never put credentials or session IDs in files.""")
            if client == "claude":
                write(root / "CLAUDE.md", "@AGENTS.md")
            if team == "film":
                write(root / "REVIEW.md", "Review the supplied candidate without reading the treatment. Identify when the story became clear. If no candidate is supplied, request it.")
            inventory = []
            for role, purpose in roles.items():
                folder = root / "roles" / role
                skills = folder / CLIENTS[client] / "skills"
                skills.mkdir(parents=True)
                names = required(role, lead)
                for name in names:
                    repo = "skills" if name in EXTRA.values() else "agent-ops"
                    shutil.copytree(sources / repo / "skills" / name, skills / name)
                brief_file = "REVIEW.md" if role == "audience" else "BRIEF.md"
                write(folder / "AGENTS.md", f"""# {role}
Read ../../AGENTS.md, ../../{brief_file} and HANDOFF.md first.
{purpose}
Read relevant {CLIENTS[client]}/skills/<name>/SKILL.md files: {', '.join(names)}.
Record inputs, files, checks, open questions and the next step in HANDOFF.md. Do not overwrite earlier decisions.""")
                if client == "claude":
                    write(folder / "CLAUDE.md", "@AGENTS.md")
                write(folder / "HANDOFF.md", f"# {role} handoff\n\nNo work recorded yet.")
                inventory.append({"role": role, "dir": f"roles/{role}", "skills": names, "client_pref": [client]})
            write(root / "workspace.json", json.dumps({
                "template": team, "client": client, "sources": {r: SOURCES[r] for r in repos},
                "roles": inventory, "tools": [],
            }, indent=2))
            verify(root)
            if destination.exists() or destination.is_symlink():
                raise SystemExit("Destination appeared during setup. Existing files left untouched.")
            root.rename(destination)
        root = destination
    print(f"Open {root / 'roles' / lead} in your client. No agents started.")


def verify(root):
    data = json.loads((root / "workspace.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("client"), str) or not isinstance(data.get("template"), str):
        raise SystemExit("Expected a workspace.json with client and template names")
    client = data["client"]
    if client not in CLIENTS or data["template"] not in TEAMS:
        raise SystemExit("Unrecognized template or client")
    roles = TEAMS[data["template"]]
    if not (root / "work").is_dir():
        raise SystemExit("Missing work/ directory. Check your original deliverables before continuing.")
    expected = ["BRIEF.md", "AGENTS.md"]
    if data["template"] == "film":
        expected.append("REVIEW.md")
    sources = ["agent-ops"] + ([] if data["template"] == "general" else ["skills"])
    if data.get("sources") != {name: SOURCES[name] for name in sources}:
        raise SystemExit("Source revisions differ. Verify with the original Mesh revision.")
    expected.extend(f"licenses/{name}.txt" for name in sources)
    if client == "claude":
        expected.append("CLAUDE.md")
    inventory = []
    for role in roles:
        base = f"roles/{role}"
        names = required(role, next(iter(roles)))
        inventory.append({"role": role, "dir": base, "skills": names, "client_pref": [client]})
        if client == "claude":
            expected.append(base + "/CLAUDE.md")
        expected.extend([base + "/AGENTS.md", base + "/HANDOFF.md"])
        expected.extend(f"{base}/{CLIENTS[client]}/skills/{name}/SKILL.md" for name in names)
    if data["roles"] != inventory:
        raise SystemExit("Inventory differs from template")
    missing = [p for p in expected if not (root / p).is_file() or not (root / p).stat().st_size]
    if missing:
        raise SystemExit("Missing or empty: " + ", ".join(missing))
    print(f"Verified {len(roles)} role folders and {sum(len(r['skills']) for r in inventory)} skill entries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("init")
    create.add_argument("directory", type=Path)
    create.add_argument("--team", choices=TEAMS, default="general")
    create.add_argument("--client", choices=CLIENTS, default="codex")
    create.add_argument("--brief")
    create.add_argument("--cache", type=Path, help="Directory containing local Git clones of public repos")
    commands.add_parser("verify").add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "init":
            init(args.directory, args.team, args.brief, args.cache, args.client)
        else:
            verify(args.directory)
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as err:
        parser.exit(1, f"Mesh: {err}\n")
