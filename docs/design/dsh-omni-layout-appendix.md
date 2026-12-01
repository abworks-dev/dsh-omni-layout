# 附录 A：调研与源码事实

> 配套文档：[dsh-omni-layout.md](./dsh-omni-layout.md)、[region-map.md](./region-map.md)  
> 数据截止：2026-11-30（Asia/Shanghai）  
> 说明：本附录只记录**可复核的事实**，设计结论在主文档；数字来源为 GitHub API、npm registry/downloads API、`dsh-plugin-catalog` 的 `plugins.json` 与本机安装包。

---

## A.1 竞品全景（按与「布局管家」的相关度排序）

| 插件 | 作者 / 仓库 | Stars | npm 月下载 | 最后更新 | 覆盖范围 | 与本设计的关系 |
| --- | --- | ---: | ---: | --- | --- | --- |
| **dsh-ui-hub** | `dsh-ui-hub` | 4 | —（无 npm） | 2026-10-02 | 任意 `[data-slot]` 元素 + loose 元素；三态；nudge/float/resize；collision；30 步撤销；JSON 导入导出 | **直接参考**：发现算法、稳定键、撤销、导入导出、诊断；不采用任意浮动/缩放 |
| **dsh-sidebar-manager** | `zuojinxin/dsh-sidebar-manager` | 7 | 2,809 | 2026-11-16 | `sidebar.panellist` + `conversation.view` 的排序/隐藏；分组；编辑态；v3 状态 | **直接参考**：260ms 长按、原地重排、稳定 id、迁移、MutationObserver；扩展到五区 |
| **dsh-sidebar-organizer** | `TLEWA/dsh-sidebar-organizer` | 3 | 6,639 | 2026-11-22 | 7 处入口排序/收纳；JSON v4；host API | 参考其「区域=一组行」与导入导出；它不覆盖 footer/header/rightbar |
| **dsh-ui-controller** | `MeruSu/dsh-ui-controller` | 1 | 2,448 | 2026-11-19 | slot 注册表盘点、风险分级、隐藏/视觉顺序 | 参考「先盘点再操作」；不移动条目 |
| **dsh-ui-harmonizer** | `Physicolor/dsh-ui-harmonizer` | 11 | 2,364 | 2026-11-12 | 设计 token、官方 UI 规范化、插件视觉协调、只读审计 | 视觉层互补；不做布局 |
| **dsh-layout** | `LINGTIAN303/dsh-layout` | 1 | 1,014 | 2026-11-10 | 宿主三栏结构/槽位/白板/5 预设/区域搬移 | 功能最全但发布当日停更；不做第三方任意组件 |
| **dsh-layout-customizer** | `3453252480/dsh-layout-customizer` | 0 | — | 2026-10-06 | 左侧栏/设置面板控件显隐/拖拽/跨容器 | 已停更；只做控件级 |
| **dsh-layout** | `zhangxiang1993621/dsh-layout` | 0 | — | 2026-08-17 | VSCode 式三栏布局预设/插件分配/分割线 | 已停更；依赖子槽注册 |
| **dsh-workbench-layout** | `lsq-dsh-plugins/dsh-workbench-layout` | 4 | 661 | 2026-09-10 | IDE 式三栏工作台 | 工作台形态，不是管家 |
| **dsh-vscode-layout** | `anoslide/dsh-vscode-layout` | 110 | — | 2026-08-16 | VS Code 式 IDE | 星数最高但停更；不是管家 |
| **widget-dock** | `MorGogh/widget-dock` | 6 | — | 2026-08-15 | 对话两侧空白区可拖动卡片工作台，28 个自有小组件 | 只管理自有卡片，不支持第三方注册 |
| **dsh-better-sidebar** | `omdsh-dev/DSH-better-sidebar` | 5,382 | —（v0.33.0 本机安装） | 2026-11-29 | 右侧栏 + 底部工作台，6 内置 tab，5 扩展点 | 右栏宿主；`registerTab` 有 order/hidden，无运行时 setter |

> `dsh-ui-hub` 的 4★/0 fork/13 commits 说明：概念完整但社区极小；`dsh-sidebar-manager` 7★/2,809 月下载说明「入口编排」有真实用户但仍属小众。

## A.2 入口管理红海（只列有 npm 数据的）

| 插件 | Stars | npm 月下载 | 覆盖 |
| --- | ---: | ---: | --- |
| `dsh-sidebar-fold`（drscrewdriver） | — | 16,816 | 把面板行收进宿主 More |
| `dsh-sidebar-suite`（YONAN1269） | 3 | 7,690 | 侧栏标签页/浮层/默认三布局 |
| `dsh-sidebar-organizer`（TLEWA） | 3 | 6,639 | 7 处入口排序/收纳/JSON |
| `dsh-panel-control`（QIUZAIYOU） | 1 | 4,747 | 侧栏顶部全局面板排序/隐藏/分组 |
| `dsh-sidebar-manager`（zuojinxin） | 7 | 2,809 | 面板列表 + View tab |
| `dsh-panel-layout`（devome） | 1 | 2,324 | 面板菜单行/列表/行数/More |
| `dsh-plugin-layout-organizer`（var-lin） | 1 | 1,913 | 五处按钮排序/分隔线/收纳 |
| `dsh-settings-nav-manager`（ZIye1208） | 2 | 1,732 | 设置导航排序/显隐/抽屉 |
| `dsh-panel-tidy`（SternChiri） | 1 | 1,284 | 左侧栏拖动排序/More |
| `dsh-railkeeper`（lcy362） | 2 | 1,269 | 左栏面板排序/图标/分组 |
| `dsh-panel-compact`（yingqi-studio） | 1 | 1,103 | 只留三个入口，其余 More |
| `dsh-panellist`（qwq1999） | 2 | 1,101 | 左轨道页签排序/改名/隐藏 |

**结论**：入口级「排序/显隐/收纳」已是红海；本插件不靠「再做一个侧栏排序器」取胜，而靠**五区统一 + 布局文档 + 契约 + 上游提案**。

## A.3 官方底座（不是竞品，但划边界）

| 包 | 版本 | 描述 |
| --- | --- | --- |
| `@deepseek-ai/dsh-client-ui-entry-customization` | 0.2.1-rc.3 | Customize plugin entries in the left sidebar, conversation views, and right sidebar, and quickly create new plugins |
| `@deepseek-ai/dsh-client-ui-dockkit` | 0.1.5-alpha.1 | Docking layout kit: split-tree engine with invertible operations, and the React components that render and drive it (zero cordis) |
| `@deepseek-ai/dsh-client-ui-layout` | 0.0.1-rc.1 | Shell plugin: three-column AppFrame with drag handles, `ctx.layout` viewing-state service |

→ 宿主正在把「入口显隐/排序 + 分栏拖拽」原生化；第三方插件的差异化必须往「跨插件组件统一/布局编排/预设共享」走，而不是重复造宿主已有的拖拽分栏。

## A.4 dsh-ui-hub 源码事实

仓库：`dsh-ui-hub`，MIT，JavaScript 为主，`lib/client.js` 3,327 行，`package.json` v0.1.0。

关键常量：

```js
STORAGE_KEY = "dsh-ui-hub:layout:v1";
STYLE_ID = "dsh-ui-hub/client.css";
GAP = 12;
MARGIN = 16;
FLOAT_Z_DEFAULT = 25;
LAUNCH_Z = 80;
PANEL_Z = 85;
HANDLE_Z = 86;
HOTKEY = { ctrl: true, meta: false, alt: false, shift: true, code: "KeyU" };
DISCOVER_MS = 320;
```

发现算法：

1. 遍历所有 `[data-slot]` 锚点，取其**直接可见元素子节点**为 slot roots（跳过嵌套 `[data-slot]` 与 `[data-slot-error]`）；
2. key 为 `slot:<slot>@<index>`；
3. 再发现 slot 外的 loose/floating roots（`MARKER_PREFIXES`/`MARKER_PLUGINS`/`CLASS_PLUGINS`/`SLOT_GROUPS`）；
4. `identityOf` 依次看 `data-uihub-id`/`data-plugin-id`/`id`/`data-testid`/`data-action`/`name`；
5. `assignStableKeys` 用 token→稳定 key 注册表迁移旧键；
6. `collectChildren` 收集根下可独立管理的按钮/图标/图表/字段。

状态与交互：

- 三态 `shown/hidden/removed`，兼容旧 `on:false`→removed；
- `checkpoint`/`travelHistory` 30 步；
- `exportLayout`/`importLayout` 导入前校验，失败不改当前；
- 拖拽 `trackGesture`；slot-mounted 用 nudge（`--uihub-dx/dy`），loose 用 float（`position:fixed` + `--uihub-x/y/z/w/h`）；
- `solveCollisions` off/smart/strict；`arrangeNow` 右对齐竖列；
- `window.dshUiHub` API：`undo/redo/exportLayout/importLayout/items/setConfig/setRevealShortcut/getRevealShortcut/arrange/collisionMode/dragMode/open/close/reset`。

**可借鉴**：稳定键、三态、撤销、导入导出校验、诊断面板、快捷键。
**不采用**：任意 `position:fixed` 浮动、resize、collision——会脱离区域语义与 §20/§25 的容量判定。

## A.5 dsh-sidebar-manager 源码事实

仓库：`zuojinxin/dsh-sidebar-manager`，v0.12.1，`lib/client.js` 2,901 行。

- `STATE_VERSION = 3`；`STORAGE_KEY = 'dsh-sidebar-nav-collapse:state'`；旧 key `dsh-sidebar-nav-collapse:hidden`/`:folded`/`:views` 用于迁移。
- `GROUP_NAME = '扩展管理'`；`emptyState()` 在 `:948`；`commit()` 在 `:1066-1075`；`liftLabelsToIds()` 在 `:1026-1059`。
- 状态字段：`folded`、`hidden[]`、`views[]`、`actions[]`、`order[]`、`orderViews[]`、`pins[]`。
- 绝不 re-parent 宿主节点（v0.11.0 的 wrapper 方案导致 issue #3 `NotFoundError` 白屏）；把组行作为 `nav[class*="panelList"]` 的第一个子节点插入。
- DOM 定位：主面板列表 `nav[class*="panelList"]`，会话视图标签 `div[data-conversation-tabs] > button[role="tab"]`，视图 More 菜单 `[class*="viewsMoreMenu"]`。
- 260ms 长按拖动；`data-snc-editing`/`data-snc-hidden`/`data-snc-unit`/`data-snc-drop`；`applyOrder` 原地重排；`paintShell/paintRail` 适配折叠栏；`replayPins` 重放宿主图钉；`pruneRecords` 只在启动/进编辑/页面重新可见三个时点清理。
- 限制：依赖宿主哈希类名；「对话」标签与当前标签不可隐藏。

**可借鉴**：原地重排、长按阈值、稳定 id、版本迁移、MutationObserver。
**需补**：五区适配器、布局文档、导入导出、诊断、上游提案。

## A.6 本机 DSH 槽位（0.2.3-alpha.2）

### sidebar

| 槽位 | 类型 | 说明 |
| --- | --- | --- |
| `sidebar.brand.mark` | single | 品牌标记，宽/窄态 |
| `sidebar.brand.name` | single | 品牌名，仅 expanded |
| `sidebar.session.action` | hoc | 新会话行内容 |
| `sidebar.panellist` | list | 面板列表 More 菜单行（第三方 panel 注册处） |
| `sidebar.panellist.actions` | list | More 菜单行 |
| `sidebar.footer.action` | list | Settings 旁可选动作 |
| `sidebar.settings` | single | settings 座位，含 `settings.trigger/launcher/notice/action` |
| `sidebar.workspaces` | single | 工作区/会话浏览区 |
| `sidebar.toggle.badge` | single | 折叠按钮角标 |

### rightbar

| 槽位 | 类型 | 说明 |
| --- | --- | --- |
| `rightbar` | single | 右栏根，ownerProps `{width, viewportWidth, canShow}` |
| `rightbar.session` | single | 会话右栏 |
| `sidebar.right.pane.tab` | keyed | 每个 tab body，key 由 owner 分发 |
| `sidebar.right.pane.tab.title` | keyed | tab 标题 chip/浮动面板 header |

> 没有公开的「右栏 tab 条 list 槽」；顺序/显隐只能通过 keyed 注册 + DOM `role=tab` 发现，并与 `dsh-better-sidebar` 协作。

### conversation.header

| 槽位 | 类型 | 说明 |
| --- | --- | --- |
| `conversation.header` | single | 常驻导航容器（session-maybe） |
| `conversation.header.leading` | single | Session 标题前全局导航，可无 Session 用 |
| `conversation.session.header` | single | 严格 per-Session 标题/动作/View 导航 |
| `conversation.session.header.actions` | list | 标题旁动作，升序，溢出裁切/淡出，浮层必须 portal |
| `conversation.session.header.utilities` | list | 右对齐工具，升序 |
| `conversation.session.header.corner` | single | 最右角，仅一个控件 |
| `conversation.session.header.lineage` | single | 替换面包屑标题 |
| `conversation.session.header.views.actions` | list | View tab 行 More 菜单 |

### conversation.view

| 注册 id | order | 来源 |
| --- | ---: | --- |
| `chat` | 0 | 宿主 |
| `trajectory` | 10 | 宿主 |
| `context` | 20 | `dsh-context` |
| `gallery` | 20 | 宿主 |
| `bili-context` | 30 | 宿主 |
| `fleet` | 30 | `dsh-context` |
| `stats` | 40 | 宿主 |

> `conversation.view` 是 list，渲染为下侧 tabbar；没有独立 tabbar 容器槽，排序/隐藏只能修改注册顺序或 DOM 重排。

### sidebar.footer.action 实测条目

`cordis-panel`、`ds-harness-remote-workspace`、`cost-meter`（含 peak-alert/display-onboarding/codex-compat）、`magpie-usage` order10、`chat-import` order20、`dsh-mobile` order40、`omni-hub-seat` order40。

### sidebar.panellist 实测条目

`dsh-market/plugins` order0、`dsh-market/dsh-market` order1、`schedules` order10、`dsh-context` order20、`forge-review` order20、`dsh-free-search` order30；`zE/plugins` inactive priority-1。

## A.7 dsh-better-sidebar（右栏宿主）

`C:/Users/ASUS/.dsh/profiles/desktop/node_modules/dsh-better-sidebar`，v0.33.0，MIT，`engines.dsh: ">=0.2.2-rc.3 <0.3.0"`，`dsh.client.platform: "web"`。

`TabDescriptor`（`lib/types/client/service.d.ts:162-181`）字段：

```ts
{
  id: string;
  title: string;
  description?: string;
  icon?: ...;
  order?: number;   // + menu sort order (ascending); default 100
  hidden?: boolean; // Hide from the + menu
  dedupeKey?: string;
  createTab?: ...;
  badge?: ...;
  settings?: ...;
}
```

`BetterSidebarService`（`:760-790`）方法：

```ts
registerTab(descriptor: TabDescriptor): () => void;
getTabs(): readonly TabDescriptor[];
registerFileViewer(...): () => void;
registerFileIcon(...): () => void;
registerFileAction(...): () => void;
registerTabAction(...): () => void;
getTabActions(...): ...;
```

**没有** `setTabOrder` / `setTabHidden` / `updateTab`。→ 首次注册可声明顺序/隐藏；运行时调整只能 DOM 覆盖或上游 PR。

## A.8 社区约定关键数值

- §20：文字态 42px、图标态 36×36、圆角 `var(--dsw-radius-md,12px)`、`required(count)=count×112+(count−1)×4+16`、count≤2 且 rowWidth≥required 才文字、count>2 恒图标、order 档 0–19/20–39/40+、焦点环 `2px solid var(--dsw-focus-ring-color, var(--dsw-alias-state-business-primary))`。
- §25：宽态自然高度>48px 或多行为卡片；A 有邻居降 36×36 图标+浮层，B 独占一行，C 移出 footer；`count>1` 禁止 `width:100%`；禁止改宿主；必须 36×36 兜底；卡片不计入 §20 容量。
- §50：五区 I1–I5；稳定键 `<owner>/<plugin>#<entry>`；`dsh.layout/v1`；单写者；上游提案 8 条礼仪。

## A.9 数据源与口径

- GitHub Stars / forks / issues / pushes：GitHub REST/GraphQL API，2026-11-30。
- npm 下载：`api.npmjs.org/downloads/point/last-month/<pkg>`，统计窗口 2026-10-31→2026-11-29。
- 插件目录：`dsh-plugin-catalog` 的 `plugins.json`（13,927 条），字段含 `stars/downloads/version/added/category`。
- 本机：DSH 0.2.3-alpha.2 桌面端；`cordis_inspect` 的客户端 `Slots` 树；`C:/Users/ASUS/.dsh/profiles/desktop/node_modules/` 下已安装插件源码。

## A.10 未采用/已排除的候选

- `dsh-ui-tweaks`：17★/3,786 月下载，开关单项功能、字体、表格、对话框、timeline、git，不做布局。
- `dsh-ui-appearance`：6,005 月下载，主题/背景/透明度/模糊。
- `dsh-ui-ux-pro-max`：5,674 月下载，设计知识库/`design_*` 工具。
- `dsh-ui-alt`：5,034 月下载，紧凑化/小圆角，不改布局顺序。
- `dsh-theme-studio`：1,241 月下载，主题 token/density。
- `@moonsand/dsh-ui-optimize`：4,027 月下载，全局 UI 开关。
- `dsh-plugin-core`：27,695 月下载，设计 token/控件基座（共享库，不是布局管理器）。
- `dsh-genui`：1,076★/57,666 月下载，回复内交互 UI 渲染，不是布局管理器。

> 这些说明「UI 相关」很热，但绝大多数是**视觉/主题/组件库**，不是**布局编排**；本插件与它们的边界清晰。
