# The umbrella · 一把归还的伞

Can you tell whether the stranger kept the umbrella? [Read the six shots first](work/v1.md). Then compare your answer with the [reviewer's notes](roles/audience/HANDOFF.md).

陌生人把伞据为己有了吗？先只看[第一版六镜](work/v1.md)，再对照[评审记录](roles/audience/HANDOFF.md)。

This is a fictional paper exercise. The files illustrate a handoff. No live task, model invocation, rendering or production approval is implied. All the collaborators below use the same workspace.

这是模拟的文字分镜练习。交接记录为示例，未调用模型、制作成片或操作真实任务。人类制片人只需要三个岗位就能完成本轮。

| Step · 步骤 | Read · 输入 | Output · 交付 |
| --- | --- | --- |
| 1. Human producer · 制片人 | [Brief · 创作要求](BRIEF.md) | [Lead's decision · 导演选择](roles/story-lead/HANDOFF.md) |
| 2. Boards · 分镜 | Director's choice · 导演选择 | [Six shots · 初稿](work/v1.md) |
| 3. Audience · 评审 | [Review brief · 独立题面](REVIEW.md) + v1 only | [Finding · 问题定位](roles/audience/HANDOFF.md) |
| 4. Boards · 分镜 | [Revision scope · 修改范围](roles/boards/HANDOFF.md) | [Revised table · 二稿](work/v2.md) |
| 5. Human producer · 制片人 | Compare shots 1–5 and recheck 6 · 对照前五镜并复核末镜 | [Decision · 验收与接续](DECISION.md) |

## Try it yourself · 自己试一次

From the repository root, create a fresh team. The second command copies only the two prompts. Keep the example answers outside the new workspace.

在仓库根目录执行。只带走两份题面，样例答案留在仓库里。

```sh
python3 mesh.py init ../umbrella --team film
cp examples/umbrella/BRIEF.md examples/umbrella/REVIEW.md ../umbrella/
python3 mesh.py verify ../umbrella
```

Open one role directory per session. Start each prompt with “Read AGENTS.md and use files only.” The human moves the work between sessions. For a blind read, give the reviewer only the review brief and the candidate in a separate session. A shared directory does not enforce isolation.

每个岗位用一个新会话。先说“读 AGENTS.md，只做文件交接”。由人逐步转交。盲评请另开会话，只提供评审题面和送审稿，目录说明本身不隔离文件。

1. **story-lead** — Pick when to reveal the stranger's intent. Write the choice and constraints in HANDOFF.md. 决定何时揭晓动机，写下限制和理由。
2. **boards** — Read the lead's note. Write six shots in work/v1.md without explaining the ending. 读导演交接，写六镜，不解释结局。
3. **audience** — Read REVIEW.md and work/v1.md only. Which frame supports your reading? 只看评审题面和初稿，指出证据在哪一镜。
4. **boards** — Keep the first draft. Change one shot in work/v2.md to resolve the ambiguity. 保留初稿，另写二稿，只改一镜。
5. **Producer** — Decide what to keep. Record what remains unverified and where to resume. 制片人记录采用范围、未验证项和下次入口。
