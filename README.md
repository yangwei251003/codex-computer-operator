# Codex Computer Operator

为 Codex 的电脑操作任务提供统一入口、能力检查、协作锁、停止标记和检查点。它把“已安装”与“当前会话能实际操作”分开记录，帮助任务在换软件或中断后保留可核实的状态。

![源码结构示意](docs/architecture.svg)

> 上图根据本仓库实际文件生成，是结构示意图，不是运行界面截图。

## 功能与适用场景

- 在当前宿主中先发现并实测原生桌面或浏览器能力。
- 协作锁与每次动作前 guard；停止标记和结构化检查点。
- 部署器只合并自己归属的 AGENTS 标记块，保留其他规则并备份被修改文件。
- 现有隔离测试验证并发互斥、错误所有者、停止/恢复、检查点白名单和部署幂等。

## 技术栈

Markdown Skill + Python 3.11 及以上。部署与状态脚本只使用 Python 标准库；真实桌面操作另依赖宿主提供的电脑控制工具。

## 快速上手

### 1. 获取源码

```powershell
git clone https://github.com/yangwei251003/codex-computer-operator.git
cd codex-computer-operator
python --version
```

也可以下载 GitHub 的 Code → Download ZIP 后解压。

### 2. 先运行独立示例

```powershell
python scripts/operator_state.py diagnose
```

该命令只做只读预检，不安装或驱动任何软件。

### 3. 作为 Skill 使用

把整个仓库目录复制为 `~/.agents/skills/codex-computer-operator/`，或你的 AI Agent 实际支持的用户 Skill 目录。确保该目录内直接包含 `SKILL.md`。在新任务中明确要求 Agent 读取本技能；自动发现方式以宿主当前文档为准。

普通电脑用户可以直接使用上面的独立命令；完整 Agent 工作流需要支持 Skill 的 AI 编程工具。

### 可选的全局路由安装

先将仓库复制到自己的 Skill 目录，再运行：

```powershell
python scripts/deploy.py status
python scripts/deploy.py install
```

`install` 会修改当前用户的有效 AGENTS 文件并保存备份；建议先使用 `--home <测试目录> --state-dir <测试状态目录>` 验证。它不会改宿主认证或安装驱动。撤销用 `python scripts/deploy.py uninstall`，会停用本 Skill 的发现入口而保留源码。

协作状态命令见 [session.md](references/session.md)。使用测试状态目录时把 `--state-dir` 放在子命令前。`tests/fresh_sessions.py` 会启动额外 Codex CLI 会话，未列入自动测试，也未在此次迁移中执行。

## 目录结构

```text
SKILL.md         工作流入口
scripts/         Python/辅助脚本
references/      按需阅读的专项文档
tests/           已有测试或验收材料
docs/            文档配图
LICENSE          自有部分的 MIT 许可
```

## 验证

```powershell
python -X utf8 -m unittest discover -s tests -p "test_*.py" -v
```

当前验证结果与边界见 [VALIDATION.md](VALIDATION.md)。测试使用临时目录，不控制真实桌面，也不更改真实字体或其他系统设置。

## 限制

此仓库不是桌面驱动，也不会授予宿主原本没有的电脑控制权限。stop 是协作停止标记，不能撤回已发出的点击或阻止不遵循协议的工具。浏览器、应用认证、真实桌面端到端操作必须在目标宿主逐项验证。

## 更新与规划

见 [CHANGELOG.md](CHANGELOG.md)。这是整理后的开源版本，保留后续维护；不将“测试通过”写成所有宿主都已实测。

## 来源与许可

自有代码与文档采用 [MIT](LICENSE)，外部方法和工具来源见 [PROVENANCE.md](PROVENANCE.md)。不包含私人配置、账号、密钥或依赖缓存。

## 使用与边界 · 接管挑战

下载后打开 `examples/takeover.html`，先故意误选，再回看五步现场与纠正理由。仅在页面内演练，刷新清空，不控制电脑。
