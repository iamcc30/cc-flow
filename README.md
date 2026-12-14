# CC Flow

CC Flow 是一个面向 Codex 的开源研发流程 Skill，把项目上下文、任务计划、独立测试、代码评审和文档同步变成可审计的仓库工作流。

```text
UNDERSTAND → PLAN → APPROVE → IMPLEMENT → TEST → REVIEW → DOCUMENT → DONE
```

## 使用场景与解决的问题

CC Flow 适合需要实际修改软件并保留可审计过程的研发工作。

| 使用场景 | 常见问题 | CC Flow 如何处理 |
|---|---|---|
| 新增、修改或优化功能 | 一句话需求直接变成代码，目标、用户价值和成功标准不清楚。 | 在 `UNDERSTAND` 中补足产品意图，区分真实需求与用户提出的实现方案。 |
| 修复 Bug | 只修表面现象，没有复现、根因、回归测试或失败路径验证。 | 记录现状与根因，制定修复计划，独立执行测试并评审实际差异。 |
| 重构与技术演进 | 修改范围不断扩大、重复造轮子、过度设计或破坏兼容性。 | 约束范围和架构边界，优先复用现有能力，比较第三方库与自定义实现。 |
| 数据、权限、支付、基础设施等高风险变更 | 缺少审批、迁移策略、专项测试和可执行回滚方案。 | 提升任务门槛，在实现前明确风险、批准条件、验证与回滚。 |
| 前端、后端、App 等多仓库功能 | 各仓库目标和接口不一致，遗漏依赖或难以追踪整体进度。 | 用工作区配置、父任务和仓库子任务协调，同时保留各仓库自己的事实与证据。 |
| 团队协作和长期维护 | 上下文散落在聊天中，人员切换后不了解历史决策、进度和验证结果。 | 将项目事实、规范、决策、进度和任务证据保存在版本库的 `.ai/` 中。 |
| 适合拆分的复杂任务 | 多个 Agent 重复工作、修改冲突，或主任务失去集成责任。 | 只对边界清晰的工作流进行轻量委派，由主 Agent 负责审批、集成和最终验证。 |

同一套仓库规范可供 Codex、Claude Code、Cursor 和 GitHub Copilot 使用。

## 代价与边界

开工先 fetch 并核对上游和目标集成分支，明确同步决定后编码。同一任务连续迭代可复用有效基线，恢复工作、引用变化或出现意外差异时重新核验。关键方案以代码、测试或测量为依据。文档按风险分级，事实只记录一次，日志使用链接，历史按需读取。

CC Flow 把一部分原本隐藏在返工、沟通和事故中的成本，提前转化为可见的计划、测试与文档成本。项目越复杂、协作越多，这种交换通常越划算；任务越简单，流程成本越需要控制。

| 代价或风险 | 具体表现 | 当前控制方式 |
|---|---|---|
| 启动速度下降 | 复杂任务需要先理解、计划和审批，不能立即编码。 | 简单任务走轻量路径；明确需求不做形式化产品访谈。 |
| 上下文与 Token 增加 | AI 需要读取项目、架构、业务、规范和任务文件。 | 只对开发修改触发，并只读取当前任务需要的资料。 |
| 持续维护成本 | `.ai/` 内容过期后可能反过来误导 AI。 | 行为变化时同步文档，但内容真实性仍依赖团队维护。 |
| 仓库噪音与冲突 | 任务记录持续增长，共享进度或决策文件可能产生合并冲突。 | 任务按日期和时间独立存放；目前不自动清理或归档历史记录。 |
| 流程僵化 | AI 可能机械填模板、过度提问或为合规产生无价值文字。 | 限制自动触发和提问数量，并按任务风险选择流程强度。 |
| 升级与平台成本 | 插件升级后，已有项目还要单独刷新；项目脚本依赖 POSIX `sh`。 | 保持向后兼容，Windows 建议使用 WSL。 |
| 敏感信息进入 Git | 任务证据写入版本历史后不容易彻底清除。 | 禁止记录密钥、隐私数据和生产数据，提交前仍需检查。 |
| 虚假安全感 | 有 Plan、Test、Review 文件不等于实现一定正确。 | 校验脚本只验证结构与证据，不能代替真实测试、专业评审和人工负责。 |

CC Flow 不能替代产品判断、架构经验、真实 CI/测试环境、安全审计或最终人工决策。选择 `enterprise` 或 `ddd` 只会提高对应要求，不会自动产生企业级代码或正确的领域模型。

文档按本次变更维护：核对相关代码、配置和测试，替换过时事实，已有正式文档只链接、不复制；进度只保留当前里程碑快照，历史任务不当作当前说明。Full 的文档同步也只写实际变化或一句无变化原因，不强制刷新进度或逐项填表。

`.ai/` 保存流程资源、简短上下文和 Markdown 任务证据。产品测试/夹具回项目测试目录，日志、截图、构建包等放 `.ai/` 外的既有制品位置；任务保留命令、结果和链接。校验器拒绝所选任务目录中的非 Markdown 文件，不自动删除历史内容；文档真实性和伪装成 Markdown 的杂物仍由评审检查。

## 轻量配置

每个项目只需要维护 `.ai/profile.md` 中的两个字段：

```yaml
delivery_level: standard
architecture_style: existing
```

交付级别可选 `prototype / standard / enterprise`，架构风格可选 `existing / layered / clean / hexagonal / ddd`。

默认 `standard + existing` 适合大多数项目。选择 `enterprise` 会增加生产质量证据，选择 `ddd` 才会启用领域边界、聚合不变量、仓储和领域事件等要求。配置不会自动授权架构迁移或无关重构。

## 自动触发范围

CC Flow 保持自动触发，但只用于可能修改软件的任务：新增、修改或优化功能，修复 Bug，重构代码，以及测试、配置、数据结构、依赖、构建或部署配置的变更。已有 CC Flow 任务的后续测试、评审和文档阶段也继续使用原任务记录。

只读问答、代码或架构解释、仓库探索、调研、报告、总结、状态查询和独立文档生成默认不触发，也不会创建或更新 `.ai/tasks/`、`.ai/progress.md` 等流程记录。显式输入 `$cc-flow` 时始终触发；只读请求后来转为修改任务时，从修改开始前进入流程。

已审查代码的常规 merge/rebase/cherry-pick、打标签、发布，以及按既有运行手册部署已审查制品也不触发 CC Flow。若合并冲突或部署失败需要修改软件语义、代码或配置，则从修改前重新进入流程。排除这些操作只是不生成 CC Flow 记录，不代表自动获得远程写入、发布或生产权限。

## 轻量产品意图检查

CC Flow 不新增产品调研阶段，而是在 `UNDERSTAND` 内先从项目证据确认用户目标、用户场景和成功标准。信息足够就直接继续；只有缺失内容会实质改变范围、用户价值或验收时，才询问最多 1～3 个问题。

用户提出的界面或技术实现默认作为候选方案，而不直接等同于需求；`task.md` 分开记录目标、场景、成功标准和用户原始方案，`plan.md` 再比较可选方案并说明推荐与取舍。明确 Bug、机械修改和已批准方案不会被强制进行产品访谈。

## 保护已有界面

Light、Compact 和 Full 都要求按用户明确授权的范围修改已有 UI。「接入订单 API」可以更新数据逻辑，现有布局、样式、文案和交互应保留。「在订单页加导出按钮」授权在该页面接入导出入口，其他界面仍按原有行为运行。

确需额外调整时，先说明影响并等用户确认。收尾检查实际差异，包含共享组件、样式和路由对其他页面的影响。这项限制依赖 AI 遵守项目规则和差异评审。新版初始化会带上规则，已有项目通过下文的项目刷新合入。

## 复用优先

编码前按顺序评估：项目已有实现与惯例、标准库/框架、已有依赖、成熟第三方库，最后才自定义实现。能正确复用时复用，但不会为了复用而混淆语义、破坏边界或制造不合理耦合。

新增第三方库需要说明现有选项为何不足，并检查兼容性、维护状态、安全、许可证、体积/运行或运维成本和可测试性。几行清晰代码可以解决的问题，不会仅为“少写代码”引入沉重依赖。

各模式涉及新增或替换实现时，先说明已有入口和参考实现、复用什么、为何仍需新增、影响哪些调用方；默认沿用项目现有分层和写法。能力入口直接维护在已有 `architecture.md` 模块表，任务判断写在现有方案里，Light 只需工作摘要，不增加文档或审批阶段。

替换实现要处理调用方和废弃路径；确需并存则写明原因、负责人和退出条件。评审拦住无理由的重复、绕过统一入口和缺少迁移/退出安排，测试覆盖受影响的已有调用方。可机械判断的边界优先用项目已有 lint、测试或 CI 拦新增违规，语义重复仍靠实际代码审查；历史问题按本次涉及范围逐步收口。

## 增量可维护性检查

在项目根目录运行 `uv run --no-project --script .ai/scripts/ai-maintainability.py`，默认只报告本轮新增或变差的超限项。按职责和实际影响判断是否重构。存量盘点加 `--inventory --days 90 --top 20`，优先查看高风险且频繁变更的代码。支持暂存区、工作树和指定提交之间的比较，详见[指标及用法](references/maintainability.md)。

## 安装与升级

### Codex 插件市场（推荐）

适用于 Codex App、Windows、WSL、macOS 和 Linux：

```bash
codex plugin marketplace add iamcc30/cc-flow --ref main
codex plugin add cc-flow@cc-flow
```

第一条命令添加 CC Flow 的 GitHub 市场，第二条命令安装其中的插件。完成后新建一个 Codex 任务，使插件提供的 Skill 进入新任务上下文。

CC Flow 的项目内辅助脚本使用 POSIX `sh`；Windows 原生环境建议通过 WSL 运行项目工作流。

### 独立 Skill

可以让 Codex 使用 Skill Installer 从本仓库安装：

```text
$skill-installer 从 https://github.com/iamcc30/cc-flow 安装 cc-flow
```

也可以在 macOS、Linux 或 WSL 中手动克隆到个人 Skills 目录：

```bash
git clone https://github.com/iamcc30/cc-flow.git "${CODEX_HOME:-$HOME/.codex}/skills/cc-flow"
```

新建一个 Codex 任务后即可使用。

### 升级已安装版本

插件市场安装：

```bash
codex plugin marketplace upgrade cc-flow
codex plugin add cc-flow@cc-flow
codex plugin list
```

`plugin list` 应显示新的 CC Flow 版本。升级完成后新建 Codex 任务，已有任务不会重新加载新的 Skill。

如果 `upgrade` 报错 `marketplace 'cc-flow' is not configured as a Git marketplace`，说明早期版本把它配置成了本地市场。不要继续执行后续安装命令，先进行一次迁移：

```bash
codex plugin marketplace remove cc-flow
codex plugin marketplace add iamcc30/cc-flow --ref main
codex plugin add cc-flow@cc-flow
codex plugin list
```

命令中的插件名应写成 `cc-flow@cc-flow`，不需要在 `@` 前添加反斜杠。迁移只替换 marketplace 来源，不会修改业务仓库的 `.ai/` 或历史任务。

版本变化与兼容说明见 [GitHub Releases](https://github.com/iamcc30/cc-flow/releases)。

通过 `git clone` 安装的独立 Skill：

```bash
git -C "${CODEX_HOME:-$HOME/.codex}/skills/cc-flow" pull --ff-only
```

如果独立 Skill 是由 Skill Installer 下载而不是 Git 克隆，建议改用插件市场管理后续升级。

### 刷新已有项目

升级插件或 Skill 只更新 CC Flow 本体，不会自动覆盖业务仓库中已经生成并定制过的 `.ai/` 文件。需要采用新版脚本或模板时，在目标仓库的新 Codex 任务中执行：

```text
升级当前项目的 cc-flow
```

这句话默认授权合并当前已安装版本的流程、模板和脚本，保留项目配置、业务事实、定制规则及历史任务，不额外备份、不强制覆盖、不搬迁历史。只同步项目实际使用的 AI 入口与 CI，完成后验证并报告结果；无法安全解决的冲突才询问。无需重新初始化，也无需重复附加这些要求。

这是升级当前项目内的规范；升级本机 Skill 本体仍按上一节操作。新初始化的项目无需额外刷新。

## 使用

```text
$cc-flow 初始化当前项目
$cc-flow 分析并补齐项目上下文
$cc-flow 创建任务：增加订单退款
$cc-flow 按 Plan、Implement、Test、Review 执行当前任务
$cc-flow 测试当前任务
$cc-flow 评审并检查当前任务
```

也可以直接使用自然语言，例如：

```text
给这个项目初始化 AI 研发规范。
按完整研发流程执行这个需求。
检查当前任务的测试证据和完成条件。
增加 App 住户登记功能。
```

## 多仓库工作区

当前后端、Web、App 等代码分布在多个仓库时，先分别初始化 CC Flow，再在产品协调仓库执行一次：

```text
$cc-flow 初始化多仓库工作区，识别当前工作区中的产品、后端、Web 和 App 仓库。
```

CC Flow 用 `.ai/workspace.yaml` 定位涉及的仓库。只改一个端时按该仓风险分级，查阅另一仓的接口也可以沿用本地流程。确需多仓一起改动时，在协调仓和相关子仓用 `CC_FLOW_TASK_MODE=full` 建立关联任务，各自核对审批。任务委派仅传递已获得的授权。

## 轻量多 Agent

CC Flow 不按文件数量机械拆分，也不会给每个 Subagent 创建一套任务文档。Plan 默认选择 `single`；只有至少两个工作流可以独立交付、依赖明确、写入边界不重叠，并行确实有收益时才选择 `parallel`。调查、测试和评审优先并行；共享接口或文件尚未稳定时使用 `coordinated` 顺序执行。主 Agent 始终负责审批、集成、任务状态、测试结论和文档。

## 轻量使用

- 小范围低风险修改：不建任务目录，仍需验证与差异自查。
- 连续调整同一界面时，沿用原任务和预览，每轮只验证受影响部分。比如改设置图标，检查显示、点击和无障碍语义。满足目标和项目必需检查即可反馈。
- Orca 派工时复用已核实的范围、基线和验收条件，后续只补变化和缺口。分支、依赖、运行环境或验收点变化时，重新核对受影响证据。
- 普通功能：只维护一个 task.md，不固定读取全部上下文或阶段提示词。
- 复杂、跨仓库或高风险任务：才使用完整五文件流程；高风险审批不省略。
- 只更新发生变化的项目事实，默认只校验当前任务，不扫描历史，不为流程开启额外 agent。
- 新任务按年/月/日分组，例如 `.ai/tasks/2026/09/21/143000-resident-registration/task.md`。旧任务不自动搬迁，ID 保持原格式。
- 升级 skill 后，对已有项目说：“升级当前项目的 cc-flow”。默认保留配置、定制规则和历史，不额外备份；仅升级 skill 不会自动替换项目中的旧入口和脚本。

减负不保证固定 token 降幅；实际收益需用相近任务测量。

## 项目中生成的结构

```text
.
├── AGENTS.md
├── CLAUDE.md
├── .ai/
│   ├── README.md
│   ├── project.md
│   ├── profile.md
│   ├── workspace.yaml  # 多仓库项目可选
│   ├── architecture.md
│   ├── business.md
│   ├── conventions.md
│   ├── decisions.md
│   ├── progress.md
│   ├── prompts/            # 五个研发阶段的提示模板
│   ├── scripts/            # 任务创建与校验工具
│   ├── templates/         # compact-task.md 与 Full 的 task/ 模板
│   └── tasks/YYYY/MM/DD/HHMMSS-short-slug/
├── .cursor/rules/
└── .github/
```

### `.ai/` 文件用途

项目上下文与长期规范：

| 文件 | 用途 |
|---|---|
| `.ai/README.md` | `.ai/` 目录索引、维护原则和敏感信息边界。 |
| `.ai/project.md` | 项目目标、用户、范围、非目标和约束。 |
| `.ai/profile.md` | 交付级别和架构风格。 |
| `.ai/workspace.yaml` | 多仓库项目的仓库路径、角色和职责；单仓库可不创建。 |
| `.ai/architecture.md` | 系统边界、模块、依赖、数据、接口和部署约束。 |
| `.ai/business.md` | 业务术语、权限、规则、流程、状态和异常处理。 |
| `.ai/conventions.md` | 任务分级、审批、测试和完成标准等研发协议。 |
| `.ai/decisions.md` | 需要长期追溯的重要决策及其取舍。 |
| `.ai/progress.md` | 当前阶段、已完成、进行中、风险和下一步。 |

工作流资源：

| 目录/文件 | 用途 |
|---|---|
| `.ai/prompts/understand.md` | 指导 AI 从一句需求和仓库证据中形成明确任务，不提前修改代码。 |
| `.ai/prompts/plan.md` | 指导 AI 调查现状、分析影响、制定测试与回滚方案，并选择是否拆分工作流。 |
| `.ai/prompts/implement.md` | 指导 AI 在批准范围内实现、记录偏差，并在完成后进入测试阶段。 |
| `.ai/prompts/test.md` | 指导 AI 独立执行测试，记录真实命令、结果、未运行项和残余风险。 |
| `.ai/prompts/review.md` | 指导 AI 根据实际差异和测试证据进行独立评审并形成结论。 |
| `.ai/scripts/ai-task-start.sh` | 默认只生成 compact task.md；设置 CC_FLOW_TASK_MODE=full 才生成五文件。 |
| `.ai/scripts/ai-task-check.sh` | 校验项目上下文、任务状态、必需文件、测试结论和完成条件，检查所选任务目录中的非 Markdown 文件；支持单任务及全量检查。 |
| `.ai/scripts/ai-doc-sync.sh` | 检查 Full 的文档变化摘要或无变化原因；Compact 沿用 task.md 校验，不要求逐文档清单。 |
| `.ai/templates/task/` | 保存任务文件的空白结构，只作为创建任务时的模板，不记录真实任务进度。 |
| `.ai/tasks/YYYY/MM/DD/HHMMSS-<slug>/` | 保存某个真实任务从定义、计划、实现、测试到评审的完整可审计证据；时间前缀让同日任务按创建顺序排列。 |

普通任务只有 `task.md`，集中记录目标、方案、验证和结果。以下五文件职责仅适用于 Full：

| 文件 | 用途 |
|---|---|
| `task.md` | 任务来源、用户目标、用户场景、成功标准、用户原始方案、约束、风险、状态和审批信息。 |
| `plan.md` | 需求与方案区分、现状与根因、复用与依赖评估、推荐方案、修改范围、影响分析、测试和回滚方案。 |
| `result.md` | 实际代码变更、与计划的偏差、实现阶段自检、文档同步和已知限制。 |
| `test.md` | 独立测试范围、实际执行命令、验收覆盖、失败回归、未运行项和测试结论。 |
| `review.md` | 对实际差异与测试证据的评审发现、严重度、处理状态、残余风险和最终结论。 |

`prompts/` 回答“AI 在每个阶段应该怎么工作”，`templates/` 回答“任务记录应该采用什么结构”，`tasks/` 则保存“某次真实任务实际发生了什么”。

Skill 负责安装和执行通用流程；项目仓库中的 `.ai/` 文件负责保存该项目的真实上下文、约束、决策和任务证据。

Skill 包自身的 `scripts/` 是安装和自检工具；复制到业务仓库的任务脚本放在 `.ai/scripts/`，不会占用或混入项目自己的根目录 `scripts/`。

## 安全与兼容

- 初始化脚本默认拒绝覆盖任何同名文件。
- 升级旧版项目时不会自动删除根目录中的旧脚本；确认它们未被项目修改后再清理。
- `--force` 只应在明确检查冲突并授权覆盖后使用。
- 初始化上下文时不修改产品代码。
- 不在 `.ai/` 中保存密钥、凭据、个人敏感数据或生产数据。
- 新任务按 `.ai/tasks/YYYY/MM/DD/HHMMSS-<slug>/` 归档，任务 ID 为 `YYYY-MM-DD-HHMMSS-<slug>`；时间表示创建顺序，不表示优先级。
- 旧版日期目录下无时间前缀的任务和更早的扁平任务目录仍可校验，升级时不会自动搬迁历史记录；Compact 使用协议 v5；Full 使用 v4，历史 v1–v4 继续支持。

## 开发与验证

根目录是独立 Skill 的源码，`plugins/cc-flow/skills/cc-flow/` 是插件市场发布副本。修改 Skill 后先同步这五项，再运行验证：

```bash
rsync -a SKILL.md plugins/cc-flow/skills/cc-flow/SKILL.md
rsync -a --delete agents/ plugins/cc-flow/skills/cc-flow/agents/
rsync -a --delete assets/ plugins/cc-flow/skills/cc-flow/assets/
rsync -a --delete references/ plugins/cc-flow/skills/cc-flow/references/
rsync -a --delete scripts/ plugins/cc-flow/skills/cc-flow/scripts/
./scripts/verify.sh
```

验证脚本会检查 Shell 语法、初始化一个隔离项目、创建示例任务，并确认独立测试文件和任务校验流程可用。

## License

[MIT](LICENSE)
