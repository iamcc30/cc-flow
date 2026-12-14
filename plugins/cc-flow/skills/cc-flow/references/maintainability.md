# 可维护性检查

在 Git 工作区运行。使用 uv 和 Python 3.11 以上版本，首次运行会在 uv 缓存中准备脚本声明的 Tree-sitter 依赖。文件和函数分析均在本地完成，无需运行产品或上传代码。项目已安装脚本时使用下列路径；旧项目可直接把脚本路径换成技能目录下的 `assets/repository-template/.ai/scripts/ai-maintainability.py`，用 `--repo <工作区>` 指定目标。

```sh
# 比较 HEAD 与当前工作区，包括已暂存、未暂存及 Git 未忽略的新文件
uv run --no-project --script .ai/scripts/ai-maintainability.py
# 只检查即将提交的内容
uv run --no-project --script .ai/scripts/ai-maintainability.py --staged
# 比较固定版本。分支评审时，先确定共同祖先和待审提交
uv run --no-project --script .ai/scripts/ai-maintainability.py --base <起点> --target <终点> --json
# 只读盘点固定版本，按优先级、近 90 天改动次数、超限比例排序
uv run --no-project --script .ai/scripts/ai-maintainability.py --inventory --target HEAD --days 90 --top 20
```

可在命令末尾加 `-- <仓库相对文件路径> ...` 限定文件。省略 `--target` 的盘点读取工作区。对每个子仓独立选择基线和目标，按项目约定检查 gitlink。评审已提交的更改时必须给出正确的比较区间，默认工作区模式只看 HEAD 之后的差异。缺少基线时明确改用存量盘点或补齐版本，不能把存量归到本次提交。

CI 在完整 Git 检出和可用的 uv 环境中运行 `sh .ai/scripts/ci-maintainability.sh`。多提交推送传入推送前的 `CI_BASE_SHA` 和目标 `CI_HEAD_SHA`。GitHub PR 用基础提交与合并预览提交，云效单代码源支持 `CI_COMMIT_SHA`。未提供起点时只比较第一父提交并在日志注明，浅克隆缺失父提交时检查失败。全零起点或根提交标记为存量盘点。指标超限只提示，执行错误由 CI 报告。

| 指标 | 关注 | 优先评审 |
|---|---:|---:|
| 文件物理行数 | 301–500 | ≥501 |
| 函数跨度 | 51–80 | ≥81 |
| 控制流最大嵌套 | 4 | ≥5 |
| 形参数 | 6–7 | ≥8 |
| 圈复杂度估计 | 11–15 | ≥16 |

行数包含空行、注释和声明。按语法树识别函数、方法和常见闭包，内层函数独立计算。形参按声明统计，Go 同组命名参数分别计数。嵌套按条件、循环、选择、异常处理等控制结构统计，else if 与所属条件同层。复杂度从 1 开始，每个分支、循环、非默认选择分支、捕获、三元条件及逻辑短路操作递增。语言特有语法可能采用不同结构，数字只作为审查线索。

支持 Swift、Go、Python、Java、Kotlin、JavaScript、TypeScript、JSX、TSX、C、C++、Objective-C、Rust 和 C#。Vue、UVue 按整个文件计行，脚本块与 UTS 采用 TypeScript 兼容语法估算。排除常见依赖和构建目录、声明文件、压缩包产物、生成标记、二进制和符号链接。配置及未知扩展名默认跳过。以 `cc_metrics.py` 的映射和脚本中的排除规则为准。

增量模式按文件与作用域内函数名比对，先匹配数值相同的重载，再按相邻位置匹配。重命名、匿名函数、重载、条件编译和宏可能影响归属。遇到 `partial` 要核实原文，不能把部分解析解释为完整覆盖。`skipped` 统计排除项。命令失败应标明缺失检查；命令成功只表示扫描完成。阈值提示不改变退出码。频率按当前路径统计本地可见的非合并提交，不跨重命名追溯。

日常开发只对最终相关差异做一次增量检查，优先复用同一版本的结果。指标变差时结合职责、实际调用、缺陷和已有测试判断，说明保留理由或给出最小拆分及回归动作。仅为压低数字而拆函数、移动行或压缩排版均不算整改。存量由工程治理按风险和改动频率排期，现有项目的更严格门槛继续有效。
