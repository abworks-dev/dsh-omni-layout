# dsh-omni-layout

> DSH 应用布局的席位编排器，管理基础布局与扩展布局中的席位顺序、显隐和预设。

`dsh-omni-layout` 是 [dsh-plugin-ui-conventions](https://github.com/abworks-dev/dsh-plugin-ui-conventions) 社区约定 §50 的第一个参考实现。它管理的是**布局席位（layout seat）**，不是整页任意 DOM：每个区域只允许约定内的操作，区域边界、固定锚点和宿主容器都不被改造。

## 管理范围

### 基础布局区域（Base Regions，v1）

| 区域 ID | 用户看到的位置 | 典型内容 |
| --- | --- | --- |
| `sidebar.top` | 左侧栏顶部（口语中的 sidebar header） | 品牌、新会话、面板入口（免费搜索/更多，位于新会话与工作区之间）、工作区列表 |
| `sidebar.footer` | 左侧栏底部 | 插件入口图标（`sidebar.footer.action`）、设置旁动作、账号/头像 |
| `rightbar` | 右侧栏 | 右栏页签顺序、默认页签、展开/关闭 |
| `conversation.header` | 会话标题行及右上角 | 标题旁动作、右对齐工具、最右角控件 |
| `conversation.viewtabs` | 会话标题下方的 tabbar | 对话、轨迹、上下文、画廊、编队、统计等 View |

固定锚点不参与编辑：品牌、设置入口、当前会话标签、右栏开关本身、宿主 Modal 和输入框都不允许被隐藏或搬走。`sidebar.top` 的面板入口（如「免费搜索」「更多」）直接位于「新会话」下方、「工作区」上方，界面上没有独立的「面板列表」分组标题；它们不是插件入口图标，插件入口图标在 `sidebar.footer` 的 `sidebar.footer.action`，位于头像上方。

### 扩展布局区域（Extension Regions，v0.2）

| 区域 ID | 位置 | 优先级 | 可管理内容 |
| --- | --- | --- | --- |
| `conversation.composer` | 输入框工具行与卡片下方 | P1 | 左右控件、`dock` 条目的排序/显隐 |
| `conversation.message-actions` | 单条消息动作与 Turn 尾部 | P1 | 消息动作的排序/显隐 |
| `conversation.session-panel` | 右上角「环境」卡片 | P1/P2 | 整卡显隐与在 utilities 中的相对位置；隐藏需二次确认并保留恢复入口；项目行/检出行/本地变更行/连接行只读且不可拆 |
| `settings` | 设置页导航与头部 | P2 | 图标/头部动作的排序/显隐 |
| `sidebar.workspaces` 行内动作 | 侧栏会话行 | P2/P3 | 行内按钮的排序/显隐；工作区列表固定 |
| `shell.bottom` | 三栏下方全宽条 | P3 | 整条显隐 |
| `conversation.hero.options` | New Session 行右侧 | P3 | 选项排序/显隐 |

七个扩展布局区域与五个基础布局区域同属**管理范围**，使用同一套编辑器、布局文档、撤销与导入导出；区别是兼容等级为 **Extension（适配器级）**，不是次要功能。扩展布局区域晋升为 Base 的条件见[设计稿 §5A.6](docs/design/dsh-omni-layout.md#5a6-基础布局区域与扩展布局区域不是永久等级)；环境卡片的受保护字段见[设计稿 §5A.5](docs/design/dsh-omni-layout.md#5a5-环境卡片的受保护字段)。

## 设计文档

- [设计稿：多区域布局管理器](docs/design/dsh-omni-layout.md)
- [区域地图：截图 → 槽位](docs/design/region-map.md)
- [附录 A：竞品调研与源码事实](docs/design/dsh-omni-layout-appendix.md)
- [社区约定 §50：多区域布局扩展（草案）](https://github.com/abworks-dev/dsh-plugin-ui-conventions/blob/main/conventions/50-layout-regions.md)

## 设计图

> 以下除标注为「真实渲染」的图外，均为按 DSH 桌面端界面结构重建的示意图，不是真实截图；界面内容全部为示例。

![基础布局区域总览](docs/design/assets/regions-overview.png)

*基础布局区域总览（实机渲染 + 区域标注）：`sidebar.top`、`sidebar.footer`、`conversation.header`、`conversation.viewtabs`、`rightbar`；底图为实际聊天界面（右栏打开），只叠加彩色虚线框。*

![扩展布局区域](docs/design/assets/regions-extended.png)

*v0.2 扩展布局区域与基础区域参照（实机渲染 + 区域标注）：彩色虚线为五个基础区域；橙色虚线为 P1 `conversation.composer` / `conversation.message-actions` / `conversation.session-panel`、P2 `sidebar.workspaces` 行内动作；P3 `shell.bottom` 当前为空占位（高度 0），图中不画框。`settings` 不在聊天视图，`conversation.hero.options` 见下一张 New Session 图。底图为 DSH 0.2.3-alpha.2 Web profile 的实际聊天界面（右栏打开、会话面板展开），只叠加区域框。*

![New Session 区域](docs/design/assets/regions-new-session.png)

*New Session（实机渲染 + 区域标注）：居中 hero、工作区行与输入卡片；`conversation.hero.options`（P3）在工作区行右端，`conversation.composer`（P1）覆盖整张输入卡片。截图来自 DSH 0.2.3-alpha.2 Web profile，只叠加虚线区域框，没有重绘界面。*

![New Session 真实渲染](docs/design/assets/new-session-render.png)

*真实渲染：DSH 0.2.3-alpha.2 Web 前端空 profile、1718×1390、深色主题下的实际截图，用于校对上方区域框的位置；空 profile 的插件/模型状态与已配置的桌面端不同。*

## 当前状态

**0.1.0 脚手架阶段。** 仓库已建立插件骨架、设计稿和烟测；运行时区域适配器与编辑面板尚未实现。安装后暂时只暴露一个只读的 `window.__dshOmniLayout`，不会改动现有界面。

## 版本与阶段

v1 先实现五个基础布局区域；v0.2 按上表把七个扩展布局区域分批接入。每个区域先通过 §50 的准入条件和 dry-run 验收，详见[设计稿 §5A](docs/design/dsh-omni-layout.md#5a-设计渲染与-v02-管理范围)。

## 开发

```bash
npm test
```

测试使用 Node.js 内置 test runner；插件本身没有构建步骤，`lib/client.js` 直接作为浏览器端 ESM 加载。

## 设计原则

1. **不改造宿主容器**：不写 `flex-wrap`、`flex-direction`、`gap`、`padding` 或 `:has()` 反选。
2. **区域受限**：每个区域声明允许的操作；跨区域搬运默认禁止。
3. **隐藏不等于卸载**：只隐藏 DOM，不注销插件注册，不改变插件生命周期。
4. **可逆**：任何修改都可撤销，并保留接管前快照。
5. **可诊断**：每个被管理元素有稳定键和 `data-dsh-layout-*` 标记，方便导入导出和上游提案。

## License

MIT
