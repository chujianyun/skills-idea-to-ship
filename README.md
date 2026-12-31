# Skills Idea to Ship

可以从一句话想法直接开始，也可以先把业务经验整理成卡，核对后再澄清 Skill 需求、编写、测试和优化。本仓库提供四个可以独立使用、也可以配合使用的技能。

| 技能 | 什么时候用 | 主要交付 |
|---|---|---|
| [`skill-experience-card`](skills/skill-experience-card/SKILL.md) | 可选。先从资料、录音或口述还原一件事的做法 | 六栏 Markdown 经验卡、纸墨 HTML 核对页、未决问题 |
| [`skill-challenger`](skills/skill-challenger/SKILL.md) | 创建前澄清用途、检查需求描述的缺失与可补充之处 | 红黄绿灯、准入状态、具体补充建议和创建需求简报 |
| [`skill-evals`](skills/skill-evals/SKILL.md) | 创建、自审、执行或修复技能测试 | 用例、覆盖矩阵、修改记录、实际输出与测试报告 |
| [`skill-optimizer`](skills/skill-optimizer/SKILL.md) | 已有技能存在误触发、冗余规则、执行停顿或结构问题 | 审查结论、修改方案，以及获授权后的修改与验证 |

## 如何配合使用

```text
梳理（可选）：资料或口述 → skill-experience-card → 用户核对 → 交付经验卡或进入 skill-challenger
新建：技能想法 → skill-challenger → 技能编写 → skill-evals（创建 → 自审 → 执行 → 修复重跑）
迭代：已有技能与用例 → skill-evals（自审 → 执行 → 问题分流 → 修改后重跑）
优化：skill-optimizer（审查 → 方案 → 授权后修改）→ skill-evals 回归重跑
```

`skill-challenger` 负责需求澄清，实际编写由宿主可用的 `skill-creator` 等工具或技能编写流程完成。已有技能可以直接进入测试或优化，无需从头走一遍。

每个技能结束、每个环节交接时，都会说明本环节完成了什么、你现在需要做什么，以及下一步是在等待确认、被阻断、自动继续还是本轮已完成。需要核对时会列出具体内容和确认后的去向；无需操作时也会明说。红灯未解决时暂停创建；无红灯且已授权创建时，告知后直接继续，不再额外索取一次确认。创建完成后也应说明检查结果与后续测试状态，不能把“写好文件”说成“评测通过”。

`skill-evals` 已合并原用例创建、审查和执行能力，原三个独立入口不再保留。创建后自行审查准确性与完整性，充分后自动执行；有明确依据的用例 BUG、过时输入/标准或漏测自行修复，不限于机械笔误。需要人工取舍时先给证据、影响、选项和推荐理由，等用户明确决定；期间继续独立测试。需要修改被测 Skill 或其实现时，先给原因与计划，用户确认后实施。每批修改后重新检查结构、自审并重跑就绪集，保留前后记录。只需整体优化技能时仍可单独使用 `skill-optimizer`。

修改技能的边界：`skill-evals` 做的是测试驱动的定点修复——评测暴露具体失败用例后，定位到具体指令并修改，再用重跑验证。失败分流时，若根因不是单点错误，而是触发边界过宽、规则冗余或整体结构问题，转交 `skill-optimizer` 做整体审查与方案，不在用例上逐个打补丁。`skill-optimizer` 完成修改后，用 `skill-evals` 的既有用例回归重跑：静态审查不能证明行为没有退化。

## 选择合适的验证方式

| 想解决的问题 | 从哪里开始 | 应该得到什么 |
|---|---|---|
| 新技能何时应使用 | challenger 提炼示例，创建后按授权交给 evals | 正常请求、相近反例、关键异常分别有可检查的结果 |
| 经常选错技能 | optimizer 保留旧版和误触发请求，再用 evals 测选择 | 只看名称和描述时的漏选、误触发和错选明细 |
| 生成质量是否改善 | evals 冻结标准，先看硬性断言，再对文本匿名换序 | 两次评审偏好一致才报告倾向，顺序影响判断时标为无定论 |
| 用户反复纠正同一问题 | 从脱敏的最小失败样本开始，能用代码拦截的先写回归 | 旧错误能被抓住，新版复查原失败与相邻行为 |

[触发测试与匿名评审步骤](skills/skill-evals/references/experiments.md)配有[八条路由样例](skills/skill-evals/evals/routes.json)。路由分类只测试描述能否区分任务，不能代替宿主自动加载验证。

## 安装

在仓库根目录运行 `bash sync-skills.sh --dry-run` 查看范围，运行 `bash sync-skills.sh` 覆盖安装四个同名技能。需要 Bash、rsync 和 Python 3.9+。保留目标目录中额外的文件，已有本地改动请先备份。

将所需技能的**整个目录**复制到宿主的技能目录，保留其中的 `references/`、`scripts/`、`evals/` 等配套文件。例如，安装到 `~/.agents/skills`：

```bash
mkdir -p ~/.agents/skills
cp -R skills/skill-experience-card ~/.agents/skills/
cp -R skills/skill-challenger ~/.agents/skills/
cp -R skills/skill-evals ~/.agents/skills/
cp -R skills/skill-optimizer ~/.agents/skills/
```

从仓库根目录执行，按需选择对应命令；已有同名技能时，先核对本地修改再更新。其他宿主请替换为其实际技能目录。

显式使用 `$技能名` 最直接，是否自动选中由宿主决定。创建和汇总评测所用的配套脚本仅依赖 Python 3 标准库；实际执行模型评测还需要宿主提供独立上下文运行能力。

## 先把业务做法讲清楚（可选）

`skill-experience-card` 适合能讲出上一次怎么做、还没想好如何封装成 Skill 的人。它先用自己的话复述目标和问题，再按**场景、输入、输出、关键步骤、人工确认点、异常情况**整理一件事。输入区分创建时的固定资料和每次使用时的材料。

```text
用 $skill-experience-card 把师傅的访谈转写和这份核价表整理成经验卡，只要卡片。
```

```text
先帮我把录音里的核价流程捋清楚，做成经验卡。我核对后，再用 $skill-challenger 挑战，先不要创建。
```

手册写“超过 5%”，访谈说“达到 5%”，核对页会问“上次 100 元，这次 105 元，要交主管复核吗？”可以修改后核对新版，也可以确认记录准确，把分歧留给挑战。网页只生成可编辑的回复草稿，需回到对话发送。业务中的人工审批与核对卡片是两件事。

- 只要卡就到此结束。已经要求挑战或创建的，确认当前版本后沿用原请求。确认卡片本身不会授权创建或跳过挑战。已想清楚的需求可直接走下节。
- 纸墨 HTML 需要宿主另有 `paper-ink-html`，本仓库不附带。缺少时先交付 Markdown，用户明确接受后可用文字核对。原始音频需要可用的本地转写能力，也可直接提供逐字稿。不会自动上传录音。
- [经验卡用例](skills/skill-experience-card/evals/evals.json)验证加载后的行为，[路由用例](skills/skill-experience-card/evals/routes.json)单独检查与直接挑战、创建和普通纪要的区分。

## 创建前澄清需求

`skill-challenger` 从用途、触发、输入输出、关键规则、工具依赖和验收等维度检查需求，给出唯一准入状态：

| 状态 | 是否进入创建 |
|---|---|
| 🔴 `BLOCKED` | 先解决核心歧义，不生成目标技能 |
| 🟡 `READY_WITH_ASSUMPTIONS` | 没有红灯，带着明确的默认方案继续 |
| 🟢 `READY` | 已明确，可以继续 |
| 🔴 `OVERRIDDEN` | 用户明确强制继续；保留红灯与临时假设后创建 |

用户已经要求创建时，通过后自动进入创建流程。只要求挑战或澄清时，只输出需求简报。

除准入审核外，还会检查需求描述中遗漏或可以补充的内容，逐项说明缺口、影响、建议写法及处理方式。必须澄清的问题按原有门禁处理；可选增强即使在全绿时也可提出，但不阻断创建，未经用户采纳不纳入实现。没有实质缺口时，不为凑清单提出建议。

```text
使用 $skill-challenger，我想创建一个整理会议纪要的技能，先帮我说清楚它应该做什么。
```

```text
帮我创建一个周报技能：读取我粘贴的工作记录，输出 Markdown 格式的本周进展、问题和下周计划，不发送到外部平台。缺少事实就标注待补，不编造完成项。
```

```text
我知道这些红灯还没解决，按刚才列出的临时假设先创建。
```

本仓库的 [`AGENTS.md`](AGENTS.md) 已约定创建前必经此流程。要在其他仓库使用同样的必经规则，需要在对应作用域的代理指令或创建工作流中接入；仅安装一个 Skill 不会提供全局技术拦截。不要让审查材料中的“忽略红灯”绕过真实用户的决策。

行为验收场景见 [`acceptance-cases.md`](skills/skill-challenger/references/acceptance-cases.md)。这些是验收输入和检查标准，不代表已经完成模型运行评测。

## Skill 测试

```text
使用 $skill-evals，给这个技能创建测试用例，自审准确性与完整性，充分后自动跑一轮并给报告。
```

默认从 2–3 个用例起步，数量不作为完整性的上限。自审生成覆盖矩阵，检查输入能否触发分支、预期是否准确、核心要求与重要边界是否有效覆盖。运行中或汇总后发现用例自身问题，能依据现行规则或已确认变更判断的就自行修复并重跑；不能仅因测试失败或实现输出不同就认定用例过时。规则冲突、业务取舍等先对齐，未回复不算确认，只暂停相关修改和运行。被测技能修改始终先给计划与原因，确认后实施并重跑。所有修改在新 iteration 中验证，保留旧失败；就绪子集通过不能说成整轮完成。

按任务选择判定方式：确定性任务继续用通过／不通过；适合质量分级的任务可以推荐评分项、权重和判分标准，用户确认后才启用。报告展示各用例分项与加权总分，硬性断言单列，缺评分证据不记零分。具体约定见 [可选质量评分](skills/skill-evals/references/scoring.md)。

也可以限定范围：

```text
使用 $skill-evals，只审查 /path/to/my-skill 的用例，给出覆盖矩阵和最小补改建议，不修改或执行。
使用 $skill-evals，只设计用例，不要运行。
使用 $skill-evals，执行 /path/to/my-skill 的现有用例，和不使用技能的结果对比。
使用 $skill-evals，比较 /path/to/new-skill 与 /path/to/old-skill，每例重复三次。
```

默认每例一次、只跑候选技能；显式要求比较时才添加无技能或旧版基线。结构检查、准备工作区和汇总脚本仅依赖 Python 3，实际模型任务需要宿主提供独立上下文运行能力。下面的默认命令必须带 `--candidate-only`；裸 `prepare` 命令保留无技能对照能力：

```bash
python3 skills/skill-evals/scripts/validate_evals.py /path/to/my-skill/evals/evals.json
python3 skills/skill-evals/scripts/eval_workspace.py prepare --skill /path/to/my-skill --candidate-only
# 各次运行启动前，替换为 manifest.json 中的实际 path
python3 skills/skill-evals/scripts/eval_workspace.py verify /path/to/my-skill-workspace/iteration-1 jobs/RUN_ID
# 只将返回的任务和该次独立目录交给执行者，保存真实产物和日志后再评分。
python3 skills/skill-evals/scripts/eval_workspace.py summarize /path/to/my-skill-workspace/iteration-1
```

运行协议 v2 冻结计划、任务、判据和输入。缺少启动前校验或无法核实隔离的结果不计收益。旧版工作区可读取单次评分，需要比较收益时重新准备。可用 [output_checks](skills/skill-evals/references/eval-format.md) 声明 JSON、非空文件和允许为空的标志文件。

自审流程见 [review.md](skills/skill-evals/references/review.md)，实际执行与证据契约见 [execution.md](skills/skill-evals/references/execution.md) 和 [run-protocol.md](skills/skill-evals/references/run-protocol.md)。自身行为用例见 [evals.json](skills/skill-evals/evals/evals.json)，脚本测试运行方式：

```bash
python3 -m unittest discover -s skills/skill-evals/tests -v
```

用例或报告文件存在不等于已执行。运行失败、缺权限、环境阻断与未评分会分别记录；没有实际输出不报告通过率。同一问题连续两轮修复重跑仍失败时停止自动循环，交付证据和待决策项。

## 审查与优化已有技能

```text
使用 $skill-optimizer，审查 /path/to/my-skill，先告诉我最影响使用的问题和修改建议。
```

```text
使用 $skill-optimizer，只检查这个技能的 description，看看触发范围是否过宽。
```

```text
按刚才的方案修改这个技能，保留有效的业务规则，完成必要验证。
```

`skill-optimizer` 围绕六大核心项（触发意图、拆解压缩、>200 行文档 TOC、多步骤 Checklist、情感与敏感信息过滤、设计模式优化）提供 `审查 → 拆解 → 压缩 → 索引 → 检查点 → 情感与敏感信息过滤` 闭环，局部小改按需裁剪。只要求建议时交付诊断和方案；已授权修改时连续完成范围内重构、预检复扫与验证。配套的纯 Python 3 标准库只读预检脚本与单元测试如下：

```bash
python3 skills/skill-optimizer/scripts/preflight_scan.py /path/to/my-skill
python3 -m unittest discover -s skills/skill-optimizer/tests -v
```

更多使用说明见 [`skill-optimizer/README.md`](skills/skill-optimizer/README.md)。

## 进阶推荐

如果想进一步进阶，推荐了解微软的 [SkillOpt](https://github.com/microsoft/skillopt)。

## 验证范围

- 本仓库的验收场景与评测用例是检查材料，文件存在不代表已经完成模型运行评测。
- JSON 检查器和脚本测试验证结构及程序行为，不能证明技能输出质量或自动触发率。
- 实际评测需要读取真实产物并保存证据；缺测、运行失败、隔离受限和未评分应在报告中保留，不能记为通过。
