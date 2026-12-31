# Agent Mesh

[English](README.md) · [MIT 许可证](LICENSE)

在一台普通 Linux VPS 或个人电脑上，把一个目标交给一支小团队。Mesh 生成角色目录、技能与交接文件。你可以用一个客户端依次切换目录，也可以让几个人各开一个会话。已有的 AO 负责任务状态，AH 用于检查角色目录里的能力。

## 先看一个完整案例

[一把归还的伞](examples/umbrella/README.md) 展示人类制片人怎样带三个岗位完成一次交付。从六镜初稿开始，先猜伞在谁手里，再看评审为什么要求改最后五秒。中英文对照，直接阅读无需安装。

## 从一个真实问题开始

在本仓根目录运行。需要 Python 3.10+、Git、可访问公开 GitHub 仓库的网络，以及你选择的 Agent 客户端。生成器只使用 Python 标准库。目标父目录应已存在。

```bash
git clone https://github.com/makucut/agent-mesh.git
cd agent-mesh
python3 mesh.py init ~/field-team --brief "为社区图书馆设计一次周末活动，交付流程、人员分工和雨天预案"
python3 mesh.py verify ~/field-team
cd ~/field-team/roles/lead
```

在这里打开客户端，发送下面这句话。

> 读本目录 AGENTS.md 和团队简报。先列验收条件和仍需我决定的事项，再把制作要求写进自己的 HANDOFF.md。先用文件交接，不连接任务板。

进入 maker 目录，让执行者读 lead 的交接并将成品放入团队的 work/。随后从 reviewer 目录独立复核，反馈写在 reviewer/HANDOFF.md。回到 lead 核对成果。每次都可以更换客户端、模型和领域。重新打开时读原目录即可，无需重新初始化。

## 创作团队

```bash
python3 mesh.py init ~/studio --team studio --client opencode
python3 mesh.py verify ~/studio
```

按 [雨后城市练习](docs/studio.md) 交付一份可评审的分镜。通用模板只使用 [Agent Ops](https://github.com/makucut/agent-ops) 的公开技能。studio 另选 [Makucut Skills](https://github.com/makucut/skills) 里的导演与创作技能。三种模板都不需要业务仓库。

### 完整片组

```bash
python3 mesh.py init ~/film-team --team film
python3 mesh.py verify ~/film-team
```

[十岗创作团队](docs/film.md) 由人类制片人把关，先从 roles/story-lead 进入。按作品需要选用其余岗位。导演、分镜与人声岗位分别带导演、创作和中文作词技能。脚手架不附带专业软件、付费服务、作品或真实团队记录。

## 目录与工具

- `--client codex`（默认）和 `--client opencode` 使用角色下的 .agents/skills，`--client claude` 使用 .claude/skills。未自动发现时按角色说明直接读取对应 SKILL.md。目录存在不代表客户端已调用。
- workspace.json 记录模板、来源提交和相对路径。复制整个目录即可迁移，包含隐藏目录。verify 离线检查角色入口和技能正文是否存在，不检查身份、在线状态或文件内容是否被改动。
- 无网络时传 `--cache /path/to/clones`。其下应有 agent-ops Git 检出，studio 和 film 还需要 skills 检出，均需包含 mesh.py 中选定的提交。版本由维护者按批次选取。生成后不自动同步。换版先生成到新目录并比较差异。
- 初始化不安装 CLI、创建任务库、启动模型或覆盖已有目录。正式运行需要自行准备可用客户端和模型访问权。不要把凭据放入工作区。

## 接通 AO 与 AH

1. 按 [AO 安装说明](https://github.com/makucut/agent-ops/blob/main/INSTALL.md) 选择独立权威端或已有客户端。每个参与者先完整阅读本目录的 agent-ops 技能。只读执行 `ao role list --compact` 验证连接。示例名与已有路由冲突时先解决重名问题，声明会替换当前联系人。
2. 获得授权后由各真实会话按协议声明。按 [首次协作](https://github.com/makucut/agent-ops/blob/main/FIRST_RUN.md) 用一张测试单走完认领、制作、提交证据与复核。重新打开客户端后用 `ao task show <id> --detail` 读回最新状态。目录交接仅记录背景和证据位置。
3. 安装 [Agent Health](https://github.com/makucut/agent-health) 后，在**生成的团队根目录**运行 `ah --registry workspace.json --json skills`。此命令用于盘点。AH 也会读取现有路由和 AO 角色，个人环境的总数可能更大。要单独核对一个角色，在命令末尾追加 `--role director` 等选项。

## 长期维护团队

Mesh 生成目录时复制固定版本的公开技能，workspace.json 用于盘点。若要共用私有技能并按角色恢复软链接，请在新目录按 [AH 0.2.1 双私仓指南](https://github.com/makucut/agent-health/blob/main/docs/team-setup.md) 建立索引，选择保留的角色并审阅迁移的说明。AH restore 需要自己的索引和已备好的来源，不会把 Mesh 副本自动转换成软链接，也不会替换已有目录。指南使用 .agents/skills，Claude 模板使用 .claude/skills。

[验收范围](docs/product/requirements/workspace.md) · [脚手架测试](tests/smoke.py)。真实多客户端交接仍待独立测试。
