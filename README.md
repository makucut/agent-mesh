# Agent Mesh

[简体中文](README.zh-CN.md) · [MIT license](LICENSE)

Turn a brief into a portable workspace for a team of AI agents. Start with a lead, a maker and a reviewer, or try a small creative studio or a ten-role film crew. Each role gets its own instructions, handoff notes and skills. You decide which sessions to open.

## Read a complete example

[The umbrella](examples/umbrella/README.md) follows a human producer and three agents from a brief to a reviewed six-shot storyboard. Try the first cut before reading the review. See how changing just five seconds resolves the story. The example is bilingual and needs no installation.

## First workspace

Use Python 3.10+ and Git on Linux or macOS. The generator uses the Python standard library and downloads pinned public Git revisions. It needs no model key or paid service.

```sh
git clone https://github.com/makucut/agent-mesh.git
cd agent-mesh
python3 mesh.py init ../field-team --brief "Plan a weekend book fair. Include a rain plan and a volunteer checklist."
python3 mesh.py verify ../field-team
```

Open `../field-team/roles/lead` in your agent client and try this prompt:

> Read AGENTS.md and the team brief. Define three acceptance criteria, list questions for me, and write a handoff for the maker. Use files only.

Open `roles/maker` in a new session. Ask it to read the lead's handoff and save its deliverable under the team's `work/` directory. Have the reviewer check it against the brief, then return to the lead for a decision. To resume, reopen the same role and read its handoff. The generator never starts an agent.

## Templates

| Team | Roles | Start in | Example |
| --- | ---: | --- | --- |
| general (default) | 3 | lead | Any brief, from a field guide to a code review |
| studio | 4 | producer | [Storyboard a silent short](docs/studio.md) |
| film | 10 | story-lead | [Work with a human producer](docs/film.md) |

```sh
python3 mesh.py init ../studio --team studio --client opencode
python3 mesh.py init ../crew --team film --client claude
```

The two creative exercises are in Chinese. Both use selected [Makucut Skills](https://github.com/makucut/skills). The general template uses only [Agent Ops](https://github.com/makucut/agent-ops) skills. All templates work as file handoffs before you connect any services.

## What you get

- `BRIEF.md`, shared instructions and a `work/` folder for deliverables. The film critic gets a separate `REVIEW.md` to avoid revealing the director's intentions. This is an instruction boundary, not filesystem isolation.
- `roles/<name>/` with AGENTS.md, HANDOFF.md and selected skills in `.agents/skills` (Codex or OpenCode) or `.claude/skills` (Claude). If discovery differs in your client, ask it to read the files directly.
- `workspace.json` with relative paths, preferred client and source revisions. Move the whole folder, including hidden files. Run verify with the same generator revision to check the structure offline. It does not check model access or hash user edits.

Use a new destination under an existing parent. Existing paths are left untouched. For offline creation, pass `--cache /path/to/clones` with local Git clones named `agent-ops` and, for creative teams, `skills`. Each must contain the revision listed in mesh.py. Generated workspaces do not auto-update. Keep credentials out of the workspace.

## Add live coordination when ready

1. Follow the [Agent Ops installation guide](https://github.com/makucut/agent-ops/blob/main/INSTALL.md) for your authority or client. Read the role's agent-ops skill before using the board. Check existing contacts before declaring any role. A new declaration replaces its current contact.
2. Try [one real handoff](https://github.com/makucut/agent-ops/blob/main/FIRST_RUN.md) on a test board. Reopen the task in a fresh client and check its latest state. The board owns live task state.
3. With [Agent Health](https://github.com/makucut/agent-health) installed, run `ah --registry workspace.json --json skills` from the generated root. It can also include roles from existing routes and the configured AO authority. A directory inventory does not prove a skill was invoked.

## Keep a team across machines

Mesh copies pinned public skills into a new workspace. Its workspace.json supports inventory. For shared private skills and role links, use the [AH 0.2.1 two-repository guide](https://github.com/makucut/agent-health/blob/main/docs/team-setup.md) in a separate root. Map the roles you want to keep and review their instructions before copying them. AH restore expects its own index and prepared sources. It does not convert Mesh copies or replace existing directories. The guide targets .agents/skills, while the Claude template uses .claude/skills.

## Development

Run `python3 tests/smoke.py` or `python3 tests/smoke.py /path/to/clones`. Tests create disposable workspaces and exercise relocation, missing files and overwrite protection. They do not exercise live agent sessions. See [acceptance criteria](docs/product/requirements/workspace.md).
