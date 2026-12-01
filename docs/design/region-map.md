# 区域地图：用户说的位置在 DSH 里叫什么

> 依据：DSH 桌面端 0.2.3-alpha.2（2026-11-30）的 `cordis_inspect` 客户端 Slots 树、本机已安装插件与用户提供的四张截图。
> 目的：把用户最初描述的四个位置翻译成稳定的区域 ID 和宿主槽位，作为 `dsh-omni-layout` 与社区约定 §50 的共同输入。

## 0. 一句话结论

| 用户说法 | 推荐区域 ID | 是不是一个单独的宿主槽位？ |
|---|---|---|
| 侧栏顶部：sidebar header | `sidebar.top` | **不是**。由品牌、新会话、`sidebar.workspaces`、`sidebar.panellist` 等多个槽位共同组成，没有 `sidebar.header` 这个槽位。 |
| 侧栏底部：sidebar footer | `sidebar.footer` | **不是单个槽位**。由 `sidebar.footer.action`（动作行）+ `sidebar.settings`（设置/头像座位）共同组成。 |
| 右上角：工具条 | `conversation.header` 的 `utilities` + `corner` | **不是右侧栏**。是会话头部右对齐工具区 + 最右 corner 座位；右侧栏是第三栏 `rightbar`。 |
| 标题右侧按钮 + 下侧 tabbar | 标题行属于 `conversation.header`；tabbar 属于 `conversation.viewtabs` | tabbar **不是独立槽位**，是 `conversation.view` 注册表的投影。 |
| 右侧栏 | `rightbar` | 是 Root 的 single 占用者，内部有 keyed 的 `sidebar.right.pane.tab`。 |

---

## 1. 侧栏顶部（`sidebar.top`）

### 1.1 实际结构（按视觉顺序）

```text
sidebar（single，整左列）
├── sidebar.brand.mark（single，品牌标记；展开时 28px 标记 + 品牌字标）
├── sidebar.brand.name（single，仅 expanded，品牌名）
├── sidebar.session.action（hoc，新会话行内容）
├── sidebar.panellist（面板入口，如「免费搜索」「更多」；紧接新会话、位于工作区上方；界面上没有独立分组标题）
│   └── factory: sidebar.panel.icon（每个面板的图标）
├── sidebar.panellist.actions（list，面板入口「更多」菜单行）
└── sidebar.workspaces（single，工作区/会话浏览区；固定区，含
    sidebar.workspaces.session.row.action、sidebar.session.row.leading/trailing/hover）
```

### 1.2 截图里看到什么

从上到下：

1. DeepSeek Harness 品牌行；
2. 「新会话」整行按钮；
3. 「免费搜索」：`sidebar.panellist` 的第一个面板入口，无分组标题；
4. 「更多」：`sidebar.panellist.actions` 的菜单行，同样紧接在新会话下方；
5. 工作区列表（`sidebar.workspaces`，固定区），位于面板入口之后。

### 1.3 命名结论

- 口语叫 **sidebar header** 没问题，但在 DSH 里不要把它当成一个可注册的 header 容器。
- 社区约定和插件代码里统一用 **`sidebar.top`**。
- 可编排的只有 `sidebar.panellist` 的面板条目（如「免费搜索」「更多」）；品牌、品牌名、新会话、`sidebar.workspaces`（工作区列表）是固定锚点。
- **插件入口图标不在 `sidebar.top`**：头像上方的插件图标属于 `sidebar.footer.action`，见下一节。
- 侧栏顶部的「更多」是宿主自己的收纳入口，不是插件的「已隐藏」列表。布局管理器可以把自己的隐藏项放在自己的管理器面板里，不要和宿主 More 混在一起。

### 1.4 本机 `sidebar.panellist` 注册条目

> 下表是注册表中的面板条目；实际是否显示、显示在 `sidebar.panellist` 还是收进「更多」，由宿主状态和用户设置决定。

| 条目 | 稳定键建议 | 默认 order |
|---|---|---|
| 插件 | `dsh-market/dsh-market#plugins` | 0 |
| 插件市场 | `dsh-market/dsh-market#market` | 1 |
| 自动化任务 | `host/schedules#schedules` | 10 |
| 上下文洞察 | `dsh-context/dsh-context#panel` | 20 |
| 代码评审 | `forge-review/forge-review#review` | 20 |
| 免费搜索 | `dsh-free-search/dsh-free-search#search` | 30 |

---

## 2. 侧栏底部（`sidebar.footer`）

### 2.1 实际结构

```text
sidebar（single）
├── sidebar.footer.action（list，头像/设置上方的插件入口图标）
└── sidebar.settings（single，设置/账号/头像座位）
    ├── settings.trigger（打开设置）
    ├── settings.launcher（外部设置页）
    ├── settings.notice（通知/角标）
    └── settings.action（list，设置旁动作）
```

宿主渲染结构（来自 §20）：

```jsx
<div class="footArea">
  <div class="footerActions">{renderSlot("sidebar.footer.action", { wide })}</div>
  <div class="settingsArea">{renderSlot("sidebar.settings", { wide })}</div>
</div>
```

### 2.2 截图里看到什么

- 工作区下面、头像上方是一排插件入口图标；
- 左下角是示例用户头像（带在线状态点）；
- 这一排对应 `sidebar.footer.action`，头像/设置对应 `sidebar.settings`。

### 2.3 命名结论

- 统一用 **`sidebar.footer`**。
- 可编排的是 `sidebar.footer.action` 里的插件入口图标和动作；`sidebar.settings` 是固定锚点，不能移动、不能隐藏、不能改 order。
- 排序不得改变 §20 的 42/36 几何和容量公式。管理器只改顺序/可见性，不能因为「用户排了序」就绕过 `required(count)`。

### 2.4 本机实测条目

| 条目 | 稳定键建议 | 默认 order |
|---|---|---|
| Cordis 面板 | `cordis-panel/cordis-panel#footer` | 10 |
| Remote 工作区 | `ds-harness-remote/ds-harness-remote#workspace` | 0 |
| 费用明细 | `dsh-cost-meter/dsh-cost-meter#main` | 20 |
| Magpie 用量 | `magpie-usage/magpie-usage#footer` | 10 |
| 导入会话 | `dsh-chat-import/dsh-chat-import#footer` | 20 |
| 移动访问 | `dsh-mobile/dsh-mobile#footer` | 40 |
| Omni 座位 | `omni-hub/omni-hub#seat` | 40 |

> 本机 7 个条目时，§20 的 `count > 2` 规则会让所有按钮恒为图标态。管理器应在容量提示里写「当前 7 个入口，按 §20 全部图标态；隐藏到 2 个以内才可能出现文字态」。

---

## 3. 右上角工具条（`conversation.header` 的 `utilities` + `corner`）

### 3.1 实际结构

```text
main（keyed）
└── main.conversation（single，session-maybe）
    └── conversation.header（single，常驻导航容器）
        ├── conversation.header.leading（single，root，Session 标题前的全局导航）
        └── conversation.session.header（single，session）
            ├── conversation.session.header.actions（list，标题旁动作，升序）
            ├── conversation.session.header.utilities（list，右对齐工具，升序）
            ├── conversation.session.header.corner（single，最右角，仅一个控件）
            ├── conversation.session.header.lineage（single，可选替换面包屑）
            └── conversation.session.header.views.actions（list，View tab 行 More 菜单）
```

### 3.2 截图里看到什么

右上角的 5 个按钮，从左到右大致是：

1. 深色圆角方块内三横线 —— 宿主 `session-panel`（会话面板/侧栏面板入口，order -10）；
2. 方框面板 —— 宿主 `schedule-catalog`（自动化任务目录，order -5）；
3. 下载图标 —— `dsh-better-sidebar:bottom-toggle`（order 10）；
4. 省略号 —— `dsh-better-sidebar:context-diagnostics`（order 20）；
5. 最右「右栏」切换 —— `conversation.session.header.corner` 的宿主控件。

因此：

- **这不是右侧栏**，是**会话头部右上角**；
- 前 4 个属于 `conversation.session.header.utilities`（右对齐工具列表）；
- 最右 1 个属于 `conversation.session.header.corner`（single，只能有一个控件）；
- `conversation.session.header.actions` 是标题旁的动作（例如「标准模式」「费用明细」），和右上角不是同一个 lane。

### 3.3 命名结论

- 统一叫 **`conversation.header`**，内部再分 `actions` / `utilities` / `corner` 三条 lane。
- 「右上角」= `utilities` + `corner`，不要叫「右侧栏」。
- 管理器可以排序/隐藏 `utilities` 里的插件条目，但 `.corner` 的宿主控件固定；不能把 `utilities` 的按钮移到 `.corner`。
- `actions` 和 `utilities` 之间不允许跨 lane 拖动。用户如果想把「费用明细」放到最右，只能通过上游提案让插件改注册 lane，而不是运行时搬家。
- 点开第 1 个按钮出现的「环境」卡片，是宿主 `session-panel` 的「环境」分栏，不是独立插件，也不是 `dsh-better-sidebar` 的诊断浮层。它适合作为 **`conversation.session-panel`** 受保护卡片管理：允许整卡显隐和在 `utilities` 内的相对位置；卡内 **项目行、检出行、本地变更行、连接行** 是 P0 事实字段，固定顺序为 项目 → 检出 → 本地变更 → 连接，不拆开、不改名、不重排、不单独隐藏。整卡隐藏需二次确认并保留恢复入口。

---

## 4. 标题右侧按钮 + 下侧 tabbar

### 4.1 标题行

```text
conversation.session.header（single，session）
├── conversation.session.header.actions（list，标题旁，升序）
│   ├── 小图标（会话身份/状态）
│   ├── 「标准模式」chip
│   ├── 「费用明细」按钮（dsh-cost-meter 等）
│   └── 打印机图标（导出/打印）
└── conversation.session.header.utilities（list，右对齐）
    └── 右上角的四个工具
```

### 4.2 tabbar

```text
conversation.view（list，session；注册项 {id, order, label}）
  occupants:
    chat           order 0   （宿主，固定第一）
    trajectory     order 10  （宿主）
    context        order 20  （dsh-context）
    gallery        order 20  （宿主）
    bili-context   order 30  （宿主）
    fleet          order 30  （dsh-context）
    stats          order 40  （宿主）
```

**tabbar 不是独立槽位。** 它是 `conversation.view` 注册表按 order 渲染出来的结果；`conversation.session.header.views.actions` 是 tab 行右侧「更多」菜单里的行。

### 4.3 命名结论

- 统一叫 **`conversation.viewtabs`**。
- 可编排的是 `conversation.view` 的已注册 View；`chat` 固定第一，当前激活的 View 不可隐藏。
- 截图里出现两个「上下文」：一个是 `dsh-context` 的 `context`，一个是 `bili-context` 的 `bili-context`。这正说明**不能用文案当稳定键**；必须用 `id` / `data-dsh-layout-key`。
- 排序只能改 `conversation.view` 的投影顺序；不能改宿主的注册表本身。若插件作者希望默认顺序不同，应改注册时的 `order`，或给上游提 issue。

---

## 5. 右侧栏（`rightbar`）

### 5.1 实际结构

```text
rightbar（single，root；ownerProps { width, viewportWidth, canShow }）
└── rightbar.session（single，session）
    ├── sidebar.right.pane.tab（keyed，session；tab body，key 由 owner 分发）
    └── sidebar.right.pane.tab.title（keyed，session；tab 标题 chip/浮动面板 header，同一 key）
```

右栏内部还挂：

- `sidebar.right.tab.guide.actions` / `guide.entry` / `guide`
- `sidebar.right.tab.document` / `document.actions` / `document.unpreviewable` / `document.action`
- `sidebar.right.tab.files.actions`
- `sidebar.chat.conversation`
- `forge.changes.toolbar` / `forge.changes.file.menu` / `forge.diff.line.annotation` / `forge.diff.comment.actions`

### 5.2 本机实现

本机右栏是 **dsh-better-sidebar v0.33.0**：

- 它通过 `ctx.layout.openRightbar(track, fullscreen)` 打开右栏；
- tab 用 `ctx.betterSidebar.registerTab(descriptor)` 注册；
- `TabDescriptor` 有 `order?: number`（默认 100）和 `hidden?: boolean`（从 + 菜单隐藏），所以**插件作者可以在注册时声明默认顺序/隐藏**；
- 但 service 只暴露 `getTabs()`，没有运行时 `setTabOrder` / `setTabHidden`，所以用户运行时调整只能：
  1. DOM 层覆盖（读 `role=tab`，重排/隐藏，MutationObserver 重放）；
  2. 给 dsh-better-sidebar 上游提 PR，增加运行时偏好 API。
- 右侧栏宽度由宿主 frame 控制；管理器只能记住「打开/关闭」偏好，不能直接改像素宽度。

### 5.3 命名结论

- 统一叫 **`rightbar`**。
- 右上角的「右栏」按钮是 `conversation.session.header.corner` 的右栏开关，不是 `rightbar` 本身。
- `rightbar` 的 tab 顺序/隐藏要和 dsh-better-sidebar 协商，不能和它的拖拽/固定逻辑抢写。

---

## 6. 槽位树速查

```text
root
├── shell.overlay（list，帧级浮层）
├── shell.leading（single，窗口 chrome 左上角）
├── shell.bottom（single，三列下方全宽）
├── sidebar（single，左列）
│   ├── sidebar.brand.mark / brand.name
│   ├── sidebar.session.action
│   ├── sidebar.panellist
│   ├── sidebar.panellist.actions
│   ├── sidebar.footer.action
│   ├── sidebar.settings
│   ├── sidebar.workspaces
│   └── sidebar.toggle.badge
├── main（keyed，中心面板）
│   └── main.conversation
│       ├── conversation.header
│       │   ├── conversation.header.leading
│       │   └── conversation.session.header
│       │       ├── actions
│       │       ├── utilities
│       │       ├── corner
│       │       ├── lineage
│       │       └── views.actions
│       ├── conversation.view（list）
│       └── conversation.composer.bar
└── rightbar（single，右列）
    └── rightbar.session
        ├── sidebar.right.pane.tab（keyed）
        └── sidebar.right.pane.tab.title（keyed）
```

---

## 7. 区域适配器类型

| 区域 | 适配器类型 | 发现方式 | 排序方式 |
|---|---|---|---|
| `sidebar.top` | 垂直列表 | `sidebar.panellist` 的面板列表 DOM + 槽位注册表 | 同父节点 `insertBefore`；折叠态保持顺序 |
| `sidebar.footer` | 水平行 | `[data-slot="sidebar.footer.action"]` 的直接子项（插件入口图标） | 同父节点 `insertBefore`；不碰 `sidebar.settings` |
| `rightbar` | keyed tab 条 | `role=tab` + `sidebar.right.pane.tab` 的 key；better-sidebar `getTabs()` 辅助 | DOM 顺序 + 观察器重放；宽度交给宿主 |
| `conversation.header` | 双 lane 列表 | `[data-slot="conversation.session.header.actions"]` / `.utilities` 的直接子项 | 分 lane 同父重排；`.corner` 不动 |
| `conversation.viewtabs` | 水平 tab 条 | `role=tab` + `conversation.view` 注册表；`views.actions` 菜单行 | DOM 顺序 + More 菜单同步 |

---

## 8. 待确认

1. `conversation.session.header.actions` 与 `utilities` 在折叠/窄屏下是否合并成同一行？需要在 0.2.3 的窄屏布局里实测。
2. `rightbar` 的 `sidebar.right.pane.tab.title` 在浮动面板模式下是否和 tab 条分离？dsh-better-sidebar 的浮动模式需要单独适配。
3. `sidebar.panellist` 的 `factory: sidebar.panel.icon` 是否总能拿到稳定的 panel id？如果拿不到，必须依赖 `data-dsh-layout-key`。
4. `conversation.view` 的 `order` 是注册时固定还是可运行时改？当前 `cordis_inspect` 只列出注册项，没有改 order 的 API；倾向 DOM 投影排序。
