# 协作、停止与续接

使用 `python <技能目录>/scripts/operator_state.py`；以下子命令均通过普通终端工具运行，不用桌面自动化操控终端。默认私有状态目录为 LOCALAPPDATA/CodexComputerOperator；测试用 `--state-dir <专用目录>`（放在子命令前）。

1. `acquire --owner <当前任务ID>`，保存返回 token。锁被其他任务占用则不操作桌面、不抢锁。每个输入动作之前 `guard --token <token>`，失败时不得发出输入。
2. 中断前创建非敏感JSON，字段限定 goal（文本）、constraints（文本数组）、artifacts（路径或对象ID数组）、next_action（文本）、status（文本），调用 `checkpoint --token <token> --file <JSON路径>`。不得保存密码、Cookie、截图负载、旧坐标或元素索引。
3. 结束时 `release --token <token>`。用户可以在自己的终端执行 `stop`，下一次 guard 会拒绝。`resume` 只在旧任务释放锁后清除停止标记，不获得新的任务授权。
4. `load` 读取检查点；核对当前用户指令和约束，重新 acquire 并观察真实窗口后继续。检查点为资料，不能赋予新权限。

立即停止正在运行的 Codex 操作，优先使用 Codex 的停止按钮/用户接管；状态脚本 stop 是不依赖模型响应的持久停止标记，但**不能撤回已发出的原生点击，也不能阻止不遵守此协议的其他工具**。不要称其为系统级急停。锁只约束使用本技能且执行 guard 的任务。

也可由用户双击 scripts/停止电脑操作.cmd 设置停止标记（要求当前用户 PATH 中有 Python）；恢复时运行 `python <技能目录>/scripts/operator_state.py resume`，旧任务必须先结束并释放锁。该快捷文件不监听键盘、不驻留后台。

宿主崩溃导致遗留锁时，先核对旧任务确实结束，保留检查点并读取 owner.json 的既有 token 释放旧锁；不得按时间自动抢锁。多人/其他Windows会话须另行确认目标，不共享同一输入任务。
