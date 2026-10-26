# 入口与能力判定

已有提供者来源、版本和验证边界见 [capabilities.json](capabilities.json)。这些是登记资料，不替代当前任务的健康检查。

## Windows 原生

在当前技能清单定位 `computer-use:computer-use` 的最新实际路径，完整读取其 SKILL.md 和必须文档，不硬编码缓存版本。
通过工具发现查找 `mcp__node_repl__js`。首次初始化：

```js
if (!globalThis.sky) {
  const { sky } = await import('@oai/sky');
  globalThis.sky = sky;
}
globalThis.operatorApps = await sky.list_apps();
nodeRepl.write(JSON.stringify(operatorApps));
```

空窗口列表不等于服务失败：根据任务启动已安装的测试/目标应用，再重新列举。不得启动内部 helper、猜句柄或使用自建协议绕过官方入口。
配置 `features.js_repl=false` 也不直接证明 `mcp__node_repl` 不可调用；这是不同入口，当前实际工具调用结果优先，不能据一个布尔值随意修改宿主功能开关。
轻量调用超时按官方指引：等2秒重试一次；仍失败则重置JS会话、重新初始化、重试一次后停止该恢复路径。状态/激活失败重新选择窗口一次。策略拒绝不得换后端绕过。

2026-09-13 本机既有证据：`@oai/sky` 成功列出应用并通过窗口相对坐标点击计算器7。带 screenshotId 的首次点击无数值变化，未证实根因；不得把这次现象推广为所有窗口的坐标公式。UIA该次为空，视觉截图可用。能力须在当前任务再确认。

## 浏览器

优先使用用户指定浏览器对应的当前可用控制工具并遵守其入口文档。`mcp__cua_repl` 当前工具描述禁用 native apps，适用于它实际开放的浏览器表面；一次 `nodeRepl.fetch` 错误只属于该入口。
本机还有 `mcp__playwright`：先 `browser_tabs(action='list')` 获取实际标签页，再根据返回身份选择。工具 schema 由当前发现结果读取，不凭本文件虚构参数。独立本地验收可以新建测试标签页；用户当前标签页必须明确匹配。连接失败保留错误及状态，不导出Cookie、不重启用户所有浏览器。

## 备用及应用接口

`windows_control` 是既有第三方备用，本机此前验证过 mcp-windows 1.3.24；先发现当前工具并探测，不保证每个新宿主已经加载。飞书/Office/CAD/Blender 等映射至“专用接口（如确实已连接）+通用GUI”，不要声称未测应用适配完成。

能力记录字段：discovered、installed、configured、loaded、authenticated、application_connected、callable。每项 true/false/unknown 分开记录，附本次操作证据。需要授权与明确拒绝分别报告；无需账户的本地软件认证记 not_applicable。不可把 timeout 自动映射成 restart_required。
