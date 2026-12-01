# dsh-omni-layout — DSH 多区域布局管家（设计稿 v0.1）

> 状态：设计草案，2026-11-30  
> 目标读者：本插件实现者、社区约定维护者、愿意接入的上游插件作者  
> 关联文档：[社区约定 §50](https://github.com/abworks-dev/dsh-plugin-ui-conventions/blob/main/conventions/50-layout-regions.md)、[区域地图](./region-map.md)、[附录 A：调研与源码事实](./dsh-omni-layout-appendix.md)  
> 设计对象：`dsh-ui-hub`（布局自由派参考）与 `zuojinxin/dsh-sidebar-manager`（入口编排派参考）

---

## 1. 结论先行

### 1.1 一句话

**做「多区域布局管家」，不做「第二个 UI Hub」，也不做「第二个 sidebar-manager」。**

它把 DSH 中**用户能感知的六个位置**抽象成五个有边界的区域，提供统一的排序、隐藏/恢复、分组、预设、导入导出和诊断；默认只做**区域内的顺序与显隐**，不把任意 DOM 元素拖到任意坐标，不修改宿主容器的 `flex`/`gap`/`padding`，不接管插件生命周期。

### 1.2 为什么不是另一个 dsh-sidebar-manager

`dsh-sidebar-manager` 解决了「一条侧栏列表 + 一排 View 标签」的排序/隐藏，是一个很克制的**入口管理器**：

- 只覆盖 `sidebar.panellist`（左侧栏面板入口）与 `conversation.view` 的 tab（下侧视图标签）；
- `lib/client.js` 2,901 行，状态 `dsh-sidebar-nav-collapse:state` v3，字段 `folded/hidden/views/actions/order/orderViews/pins`；
- 用 260ms 长按拖动、编辑态复选框、`data-snc-*` 标记、原地重排，**绝不 re-parent**；
- 没有 footer、header、右侧栏，也没有 JSON 导入导出、预设、跨区域编排。

本插件保留它「原地、可逆、不改宿主结构」的工程哲学，把同一套交互扩展到五个区域，并补上布局文档、诊断与上游提案。

### 1.3 为什么不是第二个 dsh-ui-hub

`dsh-ui-hub` 是**任意元素布局自由派**：

- `lib/client.js` 3,327 行，发现所有 `[data-slot]` 的直接可见子节点 + slot 外的 loose/floating 元素；
- 三态 `shown/hidden/removed`，`nudge`（微调）与 `float`（固定定位）双模式，可拖拽、可改大小、可碰撞避让，`Ctrl+Shift+U` 打开面板，30 步撤销，JSON 导入导出；
- 但它依赖 DOM 结构与 `data-uihub-*` 标记，`position: fixed` 会受 `transform` 祖先影响，任意元素浮动会脱离原区域的语义与宿主布局约束。

本插件**吸收**它的发现算法、稳定键、撤销/导入导出与诊断思路；**不采用**任意坐标浮动。原因是 DSH 的 UI 是「区域 + 槽位 + 条目」结构，第三方插件需要的是**在正确区域里被正确编排**，不是把按钮搬到屏幕任意位置。

### 1.4 「统一」的三层含义

| 层 | 现在做 | 未来做 |
| --- | --- | --- |
| **运行时布局统一** | 五个区域统一排序/显隐/分组/预设 | 跨区域布局方案一键切换 |
| **契约统一** | 用 §50 的稳定键、声明属性、order 档位、容量规则约束插件 | 把 §50 从草案推进到 v1.x 实践 |
| **上游统一** | 检测不合规插件，生成有证据的 issue/PR 提案，经用户同意后提交 | 推动上游插件声明 `data-dsh-layout-*`，最终由宿主原生支持 |

这三层是同一件事的三个阶段：**先在运行时把不一致收拢，再把规则写进契约，最后把契约推回上游**。

---

## 2. 用户与场景

### 2.1 目标用户

1. **桌面端多插件重度用户**：装了 10+ 个 DSH 插件，左侧栏、底部、右侧栏、标题行被不同插件各塞一个按钮；需要「把同类放一起、把不用的收起来」。
2. **插件作者**：自己的入口被用户排到不合理的位置，希望有默认 order、分组和「被隐藏时仍可发现」的兜底。
3. **社区维护者**：想把「插件 UI 应该长什么样」变成可执行约定，而不是每次在 issue 里重复解释。

### 2.2 典型任务（JTBD）

- 当我安装一个新插件时，我希望它的入口出现在**合理的默认位置**，而不是随机插到最前面。
- 当我有两个功能重复的按钮时，我希望**隐藏其中一个**，但随时能找回来，而不是卸载插件。
- 当我换电脑/换 profile 时，我希望**整套布局跟着我走**，而不是重新拖一遍。
- 当某个插件明显不符合社区约定时，我希望**一键生成有证据的 issue**，而不是手写一段容易被忽略的抱怨。
- 当我误操作时，我希望**一步撤销**，并且能恢复到「上次已知良好布局」。

### 2.3 非目标

- 不做任意 DOM 的「自由画布」；
- 不做插件的启用/禁用/卸载（那是 `plugin_manager` / 宿主能力）；
- 不做主题、字体、配色（那是 `dsh-ui-harmonizer` / 主题插件的领域）；
- 不替代 `dsh-sidebar-manager` 的既有用户数据，而是提供迁移；
- 不自动向上游发 issue/PR（必须经用户明确同意）。

---

## 3. 参考对象与取舍

| 参考 | 事实（2026-11-30） | 吸收 | 不吸收 |
| --- | --- | --- | --- |
| `dsh-sidebar-manager` v0.12.1 | 2,901 行客户端；`sidebar.panellist` + `conversation.view`；260ms 长按；状态 v3；`data-snc-*`；原地重排 | 长按拖动、编辑态复选框、原地排序、稳定 id、启动迁移、MutationObserver 重绘 | 只覆盖两处；无布局文档；无上游提案 |
| `dsh-ui-hub` v0.1.0 | 3,327 行客户端；所有 `[data-slot]` 直接子节点 + loose；三态；nudge/float/resize；30 步撤销；JSON | 发现算法、稳定键、撤销、导出/导入、诊断面板、快捷键 | 任意 `position: fixed` 浮动、改大小、碰撞避让 |
| `dsh-sidebar-organizer` | 7 处入口排序/收纳/导入导出；6,639 下载/月 | 「区域=一组行」的模型、More 收纳、JSON v4 迁移思路 | 只操作既有入口行；无 footer/header/rightbar |
| `dsh-ui-controller` | slot 注册表盘点、风险分级、隐藏/视觉顺序；2,448 下载/月 | 「先盘点、再操作」、风险分级、DOM 绑定诊断 | 不移动条目；不处理真实布局语义 |
| `dsh-ui-harmonizer` | 设计 token、插件视觉协调、只读审计；11★、2,364/月 | 「审计 + 协调 + 不越界」的定位 | 不做布局编排 |
| `LINGTIAN303/dsh-layout` | 宿主结构/槽位/白板/5 预设；1★、1,014/月 | 区域/槽位/预设的命名与白板可视化 | 宿主结构重排、fixed 投影、依赖 React fiber |
| `dsh-better-sidebar` v0.33.0 | 右侧栏 + 底部工作台；`registerTab` / `TabDescriptor.order` / `hidden` | 右栏 tab 的声明式扩展点 | 无运行时 `setTabOrder`，需 DOM 覆盖或上游 PR |

**结论**：本插件是「入口编排派」与「布局自由派」之间的第三条路——**区域受限的布局引擎 + 契约运行时**。

---

## 4. 六个用户位置 → 五个区域

### 4.1 命名澄清

用户所说的「sidebar header」并不是一个宿主槽位名。DSH 的侧栏顶部由品牌、新会话、面板入口（`sidebar.panellist` 对应的无标题入口行，如「免费搜索」「更多」，位于新会话与工作区之间）和工作区列表组成，本设计称为 **`sidebar.top`（侧栏顶部区）**，口语可以叫「sidebar header」，但代码与文档统一用 `sidebar.top`。注意：插件入口图标不在 `sidebar.top`，它们在 `sidebar.footer` 的 `sidebar.footer.action`，位于头像/设置上方。

用户所说的右上角按钮，也不是一个单独命名的「右上角栏」。它由 `conversation.header` 下的 `conversation.session.header.utilities`（右对齐工具）和 `conversation.session.header.corner`（最右角唯一控件）组成；最右侧那个按钮是**右栏开关**。本设计统称 **`conversation.header`（会话头部区）**，其 `utilities` 子区是「右上角」。

### 4.2 区域表

| 区域 ID | 用户说法 | 宿主槽位 | 可编排条目 | 固定锚点 |
| --- | --- | --- | --- | --- |
| `sidebar.top` | sidebar header（口语） | `sidebar.brand.mark`、`sidebar.brand.name`、`sidebar.session.action`、`sidebar.workspaces`、`sidebar.panellist`（面板入口）、`sidebar.panellist.actions`（More 行） | 面板入口行（如「免费搜索」「更多」，位于新会话下方、工作区上方，无独立分组标题） | 品牌标记、品牌名、新会话行、工作区列表、面板入口的 More 触发器 |
| `sidebar.footer` | sidebar footer（口语） | `sidebar.footer.action`、`sidebar.settings` | 插件入口图标（`sidebar.footer.action`） | Settings 底座、头像/账号 |
| `rightbar` | 右侧栏 | `rightbar`、`rightbar.session`、`sidebar.right.pane.tab`、`sidebar.right.pane.tab.title` | 已注册 tab（keyed） | 当前 tab、关闭按钮、右栏开关 |
| `conversation.header` | 会话头部（含右上角工具） | `conversation.session.header.actions`、`conversation.session.header.utilities`、`conversation.session.header.corner` | `actions`、`utilities` 两段 list | 会话身份、当前模式、`corner` 的右栏开关 |
| `conversation.viewtabs` | 会话下侧 tabbar | `conversation.view`（注册表） + `conversation.session.header.views.actions`（More 行） | View tab 顺序与显隐 | 当前 View、宿主保留的 `chat` |

> 右侧栏的 tab 条没有公开 list 槽：`sidebar.right.pane.tab` 是 keyed，key 由右栏宿主（本机为 `dsh-better-sidebar`）分发。详见 [region-map.md](./region-map.md)。
>
> 以上是 v1 的五个**基础布局区域（Base Regions）**。v0.2 另外把 `conversation.composer`、`conversation.message-actions`、`conversation.session-panel`、`settings`、`sidebar.workspaces` 行内动作、`shell.bottom`、`conversation.hero.options` 七个**扩展布局区域（Extension Regions）**纳入**同一管理范围**：它们与基础布局区域使用同一套编辑器、布局文档、撤销与导入导出，但兼容等级是 Extension（适配器级），晋升条件见 [§5A.6](#5a6-基础布局区域与扩展布局区域不是永久等级)。完整清单、优先级和固定边界见 [§5A.4](#5a4-v02-管理范围从五区到更多区域)。

### 4.3 区域不是「任意容器」

每个区域有明确边界：只允许在同一父节点内移动条目，不允许跨区域搬运，不允许修改宿主容器的 `flex-wrap`/`flex-direction`/`gap`/`padding`，不允许 `:has()` 反选宿主。这是 §50 的 I1–I2 不变量，也是本插件与 dsh-ui-hub 的分水岭。

---

## 5. 能力模型

### 5.1 每个区域支持什么

| 能力 | `sidebar.top` | `sidebar.footer` | `rightbar` | `conversation.header` | `conversation.viewtabs` |
| --- | --- | --- | --- | --- | --- |
| 排序（drag / 键盘） | ✅ | ✅ | ✅（与右栏宿主协作） | ✅（actions / utilities 各自排序） | ✅ |
| 隐藏 / 恢复 | ✅ | ✅ | ✅（DOM 覆盖 + 上游协作） | ✅ | ✅ |
| 分组 / 分隔线 | ✅ | ✅（按 order 档） | ✅（分组 tab） | ✅（分隔线） | ❌（tabbar 不画分隔线） |
| 收纳 More | ✅ | ✅ | ✅ | ✅ | ✅（More 菜单） |
| 预设 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 布局文档导入导出 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 改尺寸 | ❌ | ❌ | ✅（右栏宽度，宿主 API） | ❌ | ❌ |
| 跨区域搬运 | ❌ | ❌ | ❌ | ❌ | ❌ |

### 5.2 为什么不做「任意组件缩放」

1. **布局语义**：宿主的每个区域都有既定 flex 规则，缩放一个按钮会破坏同排按钮的基线、触控热区和键盘顺序。
2. **可逆性**：`transform: scale` / `width` 覆盖在刷新后无法可靠恢复，且会与插件自己的响应式逻辑打架。
3. **社区约定**：§20/§25 的容量公式依赖 `count` 与 `rowWidth`，不是任意像素；缩放会直接破坏 `required(count)` 的判定。
4. **可访问性**：改尺寸会改变焦点环、命中区域与 `aria` 语义，无法保证 44px 触控目标。

因此本插件只提供**区域内的二维顺序**（一维 list 或 grid 顺序），以及右栏的**宿主宽度偏好**（通过 `ctx.layout.openRightbar` / 宿主布局服务，而不是自己改 DOM 宽度）。

### 5.3 两态与三态

`dsh-ui-hub` 用 `shown/hidden/removed` 三态。本插件用**两态 + 软删除**：

- `shown`：正常显示；
- `hidden`：`display:none!important` + `inert`，条目仍在注册表；
- `removed` 等价的语义由 `orphans`（找不到的 key）表达，不主动「移除」第三方条目。

原因：第三方条目的生命周期属于插件，管理器不应假装卸载它；「暂时不想看见」用 hidden 足够，「插件已卸载」用 orphan 记录，等用户确认后再清理。

### 5.4 分组与 order 档

每个区域有默认 order 档（§50.6）：

- `sidebar.top`：0–19 账号/身份，20–39 会话/数据，40+ 设备/连接；
- `sidebar.footer`：沿用 §20 的 0–19 / 20–39 / 40+；
- `conversation.header`：0–19 会话级、20–39 全局工具、40+ 插件扩展；
- `conversation.viewtabs`：0–19 基础视图、20–39 数据视图、40+ 插件视图；
- `rightbar`：0–19 文件/编辑、20–39 变更/任务、40+ 插件 tab。

用户拖动后的顺序是**绝对顺序**，优先于任何默认 order；新条目按「同档末尾」插入，不打断用户已排好的顺序。

### 5.5 预设

内置 3 个只读预设 + 用户自定义预设：

| 预设 | sidebar.top | sidebar.footer | conversation.header | viewtabs |
| --- | --- | --- | --- | --- |
| 标准 | 默认 order | 文字态优先 | 默认 | 默认 |
| 专注 | 只留新会话 + 当前插件 | 只留 2 个高频 | 只留 utilities 的右栏开关 | 只留当前 View |
| 极简 | 全部收 More | 全图标 | 全收 More | 全收 More |

预设只影响布局文档，不改变插件启用状态；应用预设前先 dry-run 预览，可撤销。

---

## 5A. 设计渲染与 v0.2 管理范围

> 以下图片除标注为「实机渲染」的图外，均按 DSH 桌面端 0.2.3-alpha.2 的界面结构重建，不是真实截图；实机渲染图的会话、工作区与文件内容仍为示例。品牌标识、账号头像、对话、插件、文件与项目名称均为示例。区域框按真实 DSH DOM 的实测边界绘制；实际主题、缩放与侧栏宽度会让间距略有差异。助手消息没有头像，也没有角色标签：每条回复以细分隔线开头，动作条是纯图标行（复制、赞、踩、扩展、分支），右侧显示用量与时间。

### 5A.1 基础布局区域总览

![基础布局区域总览](./assets/regions-overview.png)

*五个基础布局区域总览（实机渲染 + 区域标注）：蓝 `sidebar.top`、橙 `sidebar.footer`、绿 `conversation.header`、紫 `conversation.viewtabs`、粉 `rightbar`；底图为 DSH 0.2.3-alpha.2 Web profile 的实际聊天界面（右栏打开），只叠加彩色虚线框，界面没有重绘，会话内容为示例。`sidebar.top` 是槽位树意义上的顶部区，包含品牌、导航与工作区列表，视觉上延伸到 `sidebar.footer` 上方，不是只到工作区标题。*

### 5A.2 编辑模式

![侧栏顶部编辑模式](./assets/edit-mode.png)

*`sidebar.footer` 编辑态（插件入口）：左侧是拖拽手柄与显隐复选框；固定锚点（设置/头像、当前 tab）灰显上锁；隐藏项进入底部抽屉，拖完即保存、可撤销。*

### 5A.3 运行时架构

![运行时架构](./assets/runtime-architecture.png)

*运行时架构：发现层（声明属性 → 槽位注册表 → 右栏服务 → DOM 推断 → 人工登记）、五区域适配器、`dsh.layout/v1` 存储、编辑 UI 与上游提案助手。*

### 5A.4 扩展布局区域（v0.2）：从五区到更多区域

![扩展布局区域](./assets/regions-extended.png)

*v0.2 扩展布局区域与基础区域参照（实机渲染 + 区域标注）：底图为 DSH 0.2.3-alpha.2 Web profile 的实际聊天界面（1680×1240，深色主题，右栏打开、会话面板展开）。彩色虚线框标出五个基础布局区域作为参照；橙色虚线标出本视图可见的扩展区域，按「高频、低风险、可逆」筛出，只叠加区域框，没有重绘界面。橙色虚线只是当前版本的分期提示，不代表永久排除；每个区域都必须满足 §50 的准入条件。`shell.bottom` 是 `grid-template-rows` 的独立底行，当前为空占位、实测高度为 0，因此本图不画它的框；插入插件后它会占据三栏下方的整宽一行。图中右上角浮层「环境」卡片是 `conversation.session-panel`，只允许整卡显隐与相对位置，卡内事实行只读；`settings` 不在聊天视图内，`conversation.hero.options` 见 §5A.4.1 的 New Session 独立图。*

| 管理区域 | 宿主槽位 | 优先级 | 可管理内容 | 必须固定 | 主要风险 |
| --- | --- | --- | --- | --- | --- |
| `conversation.composer` | `conversation.composer.bar` → `conversation.input.left` / `right` / `dock` | **P1** | 输入工具行左右控件、输入卡片下方环境条目的排序/显隐 | 编辑器、发送、附件、权限、Plan | 输入区是高频操作，误隐藏会直接影响发消息；必须提供一键恢复 |
| `conversation.message-actions` | `conversation.chat.assistant-actions`、`conversation.chat.turnTail` | **P1** | 单条消息动作、Turn 尾部动作的排序/显隐；含 `deliverables.file.actions` | 复制、分支等宿主基础动作；赞/踩由 `message-feedback` 提供 | 每条消息重复渲染，需按「条目模板」而非单条消息保存 |
| `conversation.session-panel`（「环境」卡片） | 无公开 slot；宿主 `session-panel`（`conversation.session.header.utilities` 的 `session-panel` occupant）内部的「环境」分栏 | **P1/P2** | 整卡显隐与在 `utilities` 内的相对位置；隐藏需二次确认并保留恢复入口；卡内字段只读 | 项目行、检出行、本地变更行、连接行；卡内字段不拆开、不改名、不重排 | 不是独立 slot，只能发现宿主容器；拆内部字段会破坏环境感知，必须整卡管理 |
| `settings` | `settings.section.icon`、`settings.action` | P2 | 设置导航图标、设置内容列头部动作的排序/显隐 | Close、设置内容主体 | 设置分区主体不是 slot，不能整体重排分区 |
| `sidebar.workspaces` 行内动作 | `sidebar.workspaces.session.row.action`、`sidebar.session.row.trailing` | P2/P3 | 仅会话行 hover 按钮、行尾非交互图标的排序/显隐；工作区列表本身固定 | 会话标题、当前会话、工作区列表 | 每行重复、随会话列表动态变化，需虚拟化友好 |
| `shell.bottom` | `shell.bottom`（single） | P3 | 整条全局状态栏的显示/隐藏 | 无（但只有一个占位） | 单占位，多个插件需先有一个聚合者；不适合多条目排序 |
| `conversation.hero.options` | `conversation.hero.options`（list） | P3 | New Session 行右侧选项的排序/显隐 | 新建工作树（当前宿主唯一项） | 低频、条目少，收益有限 |

**不建议纳入**：

- `shell.leading`：窗口 chrome 左上角，含 macOS 红绿灯与宿主「重新打开侧栏」控件，属宿主窗口管理；
- `shell.overlay`：帧级浮层，任意插件都可注册，语义不是「布局」而是「临时覆盖」；
- `root` / `main`：宿主框架本身，不属于任何插件；
- `contextMenu` 等瞬态浮层：生命周期以毫秒计，无法形成稳定布局。

**管理原则**：先满足「同一父节点内可逆重排 + 有明确稳定键 + 有固定锚点兜底」三条，再增加区域。P1 先做 `conversation.composer`、`conversation.message-actions` 与 `conversation.session-panel`，P2 做 `settings` 与 `sidebar.workspaces` 行内动作，P3 只做只读展示或整条显隐。以上七个**扩展布局区域**是 v0.2 的管理内容，不再是纸面候选；实现顺序按 P1 → P2 → P3，但每个区域都必须先通过 §50 的 dry-run 验收。

#### 5A.4.1 New Session 视图

![New Session 区域](./assets/regions-new-session.png)

*New Session（实机渲染 + 区域标注）：宿主隐藏会话头、视图 tab 和会话内容，只保留居中的 hero（鲸鱼标记 +「探索未至之境」+「预览版」）、工作区行与输入卡片。`conversation.hero.options`（P3）位于工作区行右端、右对齐（空 profile 下该槽位为空，安装 Forge 后显示「新建工作树」）；`conversation.composer`（P1）覆盖整张输入卡片。截图来自 DSH 0.2.3-alpha.2 Web profile（空 profile，深色主题），图上只叠加虚线区域框，没有重绘界面。*

![New Session 真实渲染（局部）](./assets/new-session-render-detail.png)

*真实渲染（局部）：以上截图由本机 DSH 0.2.3-alpha.2 Web 前端以空 profile 启动后截取（1718×1390，深色主题；裁取 hero、工作区行与输入卡片），用于校对上方区域框的位置。空 profile 未安装 Forge 等插件，因此没有「新建工作树」；账号未配置模型时输入条右侧显示「请选择模型」。宿主骨架、鲸鱼 hero、工作区行与输入卡片同示意图一致。完整页面见 `new-session-render.png`。*

### 5A.5 环境卡片的受保护字段

`conversation.session-panel` 是宿主 `session-panel` 的「环境」分栏，不是独立插件。它允许整卡级别的显隐与位置管理，但卡片内部是**会话事实**，不是可编排按钮。字段按宿主「会话面板」文档与 `session-panel` 运行时结构确认如下：

| 字段 | 界面内容 | 数据性质 | 保护级别 | 允许操作 |
| --- | --- | --- | --- | --- |
| 项目行 | 当前会话所属项目/工作区：项目名，必要时带项目图标或路径 | 会话上下文 | **P0 事实行** | 始终显示，按宿主顺序；不隐藏、不改名、不搬家 |
| 检出行 | 当前检出分支；分离 HEAD 时为「不在分支上」+ 缩写提交；检出类型（分支 / 工作树等，按宿主枚举） | 会话上下文 | **P0 事实行** | 始终显示；不隐藏、不改名、不搬家 |
| 本地变更行 | 仅在 `branch` 范围有文件变更时出现：变更文件数、新增/删除行数；点击打开右侧栏「本地变更」 | 事实值 + 宿主动作 | **P0 事实行** | 出现时始终显示；点击行为不变；不拆成两个条目 |
| 连接行 | 面板流断开时在末尾出现：连接状态与重连入口（具体文案由宿主决定） | 可用性状态 | **P0 事实行** | 出现时始终显示；不隐藏、不搬到卡片顶部 |
| 「环境」标题与折叠箭头 | 卡片标题、展开/折叠控件 | 卡片外壳 | **P1 外壳** | 允许整卡折叠/展开；不允许改名 |

**统一规则**：

1. 卡内顺序固定为 **项目 → 检出 → 本地变更 → 连接**；不得重排、改名、起别名、拆分成独立条目、跨区搬运，也不得对单个字段使用 `display:none` / `inert`。
2. 受保护字段不是插件条目：不生成 stable key、不参与 order 档、不计入可编排条目数；布局文档只记录整卡的 `shown/hidden` 和它在 `utilities` 中的相对顺序。
3. **整卡隐藏是唯一允许的批量操作**，必须二次确认；隐藏后在 `session-panel` 恢复气泡或布局面板中保留「恢复环境卡片」入口。重新显示时按上述固定顺序恢复字段。
4. 宿主升级导致字段结构变化时，适配器先降级为只读并报告，不得按类名猜测隐藏或重排字段。
5. 如果未来宿主把「环境」拆成公开 slot，受保护字段表随之升级为条目级契约；在此之前，**整卡管理是上限**。

### 5A.6 基础布局区域与扩展布局区域不是永久等级

**可以。** 但需要把两个概念分开：

- **管理范围**：v1 的五个基础布局区域（Base Regions）和 v0.2 的七个扩展布局区域（Extension Regions）都是管理内容，使用同一套编辑器、布局文档、撤销/重做、预设与导入导出；扩展布局区域不是「次要功能」。
- **兼容等级**：基础布局区域（`tier: "base"`）是稳定性承诺，扩展布局区域（`tier: "extension"`）是适配器承诺。扩展布局区域的能力可以做到和基础布局区域一样完整，但宿主升级时允许先降级为只读或整区显隐，等适配器跟上后再恢复；基础布局区域不允许这种降级。

因此「基础布局区域」不是产品权重，而是**跨版本稳定性的契约**。扩展布局区域晋升为基础布局区域需要同时满足：

1. 有公开的 list/keyed 槽位或稳定注册 API，不能只靠 DOM 推断；
2. 同一父节点内可逆重排，所有可编排条目都有稳定键；
3. 固定锚点和恢复路径完整（隐藏可找回、撤销可用、无单点丢失）；
4. 连续两个 DSH 版本（桌面端 + Web）回归通过，且至少两个真实第三方插件共存；
5. 不是 single 单占位、per-row 重复结构或瞬态浮层。

| 区域 | 当前等级 | 晋升判断 | 主要缺口 |
| --- | --- | --- | --- |
| `conversation.composer` | `extension` | **`base` 候选** | 输入区是宿主私有组合结构，需要公开子列表与稳定键 |
| `conversation.message-actions` | `extension` | **`base` 候选** | 每条消息重复渲染，需要模板级稳定键 |
| `conversation.session-panel` | `extension` | 保持 `extension`（整卡） | 无公开 slot，只能 DOM 锚定 |
| `settings` | `extension` | 部分候选（导航/头部动作） | 设置主体不是 slot，不能整体重排 |
| `sidebar.workspaces` 行内动作 | `extension` | 保持 `extension`（行内） | 每行重复、随会话列表动态变化，需虚拟化友好 |
| `shell.bottom` | `extension`（整条） | 不晋升 | single 单占位，无法做多条目排序 |
| `conversation.hero.options` | `extension` | 低优先候选 | 条目少、需求弱，先只读 |

> 命名依据：官方 DSH 把布局叫「应用布局（App Layout）」，把区域里的可占位置叫「布局席位（layout seat）」。本设计用**基础布局区域（Base Regions）**和**扩展布局区域（Extension Regions）**描述管理范围，用 `tier: "base" | "extension"` 作为工程字段；`tier` 不是产品权重，也不影响两者使用同一套编辑器。

---

## 6. 交互设计

### 6.1 入口

- **命令面板**：`布局管家：打开`、`布局管家：编辑当前区域`、`布局管家：恢复上次布局`。
- **快捷键**：`Ctrl+Alt+L`（Windows/Linux）/ `Cmd+Alt+L`（macOS）打开面板；`Alt+L` 按住临时显示所有可编排条目的轮廓（松开恢复）。
- **区域齿轮**：每个区域右上角出现一个小齿轮（仅编辑态），点击进入该区域的「就地编辑」；不编辑时不显示，避免污染 UI。
- **不添加常驻按钮**：默认不往任何区域塞自己的入口，避免「管家自己变成被管理的噪音」。

### 6.2 首次运行向导

1. 扫描五个区域，列出「可管理条目 / 固定锚点 / 未知条目」三类；
2. 请求用户确认「是否接管」——默认 observe-only，只显示报告，不写 DOM；
3. 用户点「开始管理」后，写入 `data-dsh-layout-managed-by="dsh-omni-layout"`；
4. 自动备份当前布局到 `backups/first-run.json`。

### 6.3 编辑模式

- 进入方式：面板里的「编辑」按钮 / 区域齿轮 / `Ctrl+Alt+L` 后再按 `E`。
- 视觉：可拖动条目出现 6 点手柄和复选框；隐藏条目进入区域底部的「已隐藏」抽屉（虚线框）；固定锚点灰显并带锁图标。
- 拖动：长按 260ms 启动（吸收 dsh-sidebar-manager 的防误触），拖动时显示 ghost + 落点线；横向列表显示竖线，纵向列表显示横线，网格显示格子高亮。
- 键盘：`Alt+↑/↓` 在同区域内移动；`Space` 抓取/放下；`H` 隐藏/恢复；`Esc` 取消当前拖动。
- 保存：**即时保存**（拖完即写），不设「应用」按钮；面板顶部显示「已保存 · 可撤销」。
- 撤销：`Ctrl+Z` / `Ctrl+Shift+Z`，30 步（与 dsh-ui-hub 对齐）。

### 6.4 拖拽状态机

```text
idle
  → pointerdown on handle (260ms timer)
  → dragging (ghost, drop line, auto-scroll)
  → pointerup
      → same index? → idle
      → valid drop? → reorder → commit → idle
      → invalid (cross-region, on anchor) → animate back → idle
  → Escape during dragging → cancel → idle
```

- 只允许同区域、同父节点内的 drop；
- 固定锚点不可作为 drop target；
- 拖到区域外不触发任何跨区操作，只显示「不可跨区」提示。

### 6.5 隐藏与恢复

- 隐藏：复选框取消 / `H` / 右键菜单「隐藏」；
- 恢复：区域底部「已隐藏（N）」抽屉，点击条目或「全部恢复」；
- 隐藏条目仍参与「布局文档」的 `order`，只是 `hidden` 子集；导出时保留；
- 如果条目已被插件卸载：进入 `orphans`，显示「插件可能已卸载」并提供「清理」按钮（需二次确认）。

### 6.6 面板布局

```text
┌──────────────────────────────────────────────┐
│  布局管家                         [编辑] [×] │
│  当前方案：默认 ▾    已保存 · 可撤销          │
├──────────────────────────────────────────────┤
│  ▸ 侧栏顶部（6 项 · 2 隐藏）                  │
│     ⠿ 插件市场          [✓]  [👁]            │
│     ⠿ DSH Market        [✓]  [👁]            │
│     ⠿ 自动化任务        [✓]  [👁]            │
│     ⠿ 上下文洞察        [✓]  [👁]            │
│     ⠿ 代码评审          [✓]  [👁]            │
│     ⠿ 免费搜索          [ ]  [👁]  ← 已隐藏  │
│     ＋ 已隐藏（1）                          │
│  ▸ 侧栏底部（4 项 · 0 隐藏）                  │
│  ▸ 右侧栏（6 项 · 1 隐藏）                    │
│  ▸ 会话头部（3 项 · 0 隐藏）                  │
│  ▸ 视图标签（7 项 · 0 隐藏）                  │
├──────────────────────────────────────────────┤
│  [导入] [导出] [预设] [诊断] [恢复默认]       │
└──────────────────────────────────────────────┘
```

### 6.7 诊断面板

诊断不是日志，而是「给用户和插件作者看的证据」：

- 每个区域：条目数、可管理/固定/未知、稳定键缺失的条目；
- 每条目：owner、plugin、key、来源（声明/注册表/DOM 推断）、当前 order、是否 hidden；
- 冲突：同一区域被其他管理器接管（`data-uihub-*`、`data-snc-*`、`data-dsh-layout-managed-by`）；
- 异常：DOM 找不到注册表条目、key 重复、`hidden` 不在 `order`、布局文档 schema 错误；
- 一键复制诊断 JSON，供 issue 使用。

### 6.8 恢复与安全模式

- 启动时如果检测到「上次布局导致页面异常」（例如关键锚点丢失），自动进入 **safe mode**：只读、不写 DOM、显示恢复向导；
- 恢复入口：`Ctrl+Alt+Shift+L`（强制打开恢复面板）、URL hash `#dsh-omni-layout=reset`（桌面端可在设置里生成链接）；
- 自动备份：每次写入前保留上一版到 `backups/`，最多 10 份；
- 「恢复默认」只恢复本插件的布局文档，不动插件数据。

---

## 7. 运行时架构

### 7.1 包结构

```text
dsh-omni-layout/
  package.json
  cordis.patch.yml
  lib/
    index.js              # host half: 仅提供 storage API（可选）
    client.js             # 全部 UI/布局逻辑（浏览器 half）
    core/
      regions.js          # 区域定义与顺序
      discover.js         # 槽位/DOM/注册表发现
      key.js              # 稳定键、迁移、去重
      state.js            # 文档加载/保存/备份/校验
      apply.js            # 应用顺序/显隐/分组
      diagnose.js         # 诊断与冲突检测
      proposals.js        # 上游 issue/PR 生成
      adapters/
        sidebar-top.js
        sidebar-footer.js
        rightbar.js
        conversation-header.js
        conversation-viewtabs.js
    ui/
      panel.js            # 管理面板
      editor.js           # 就地编辑
      drag.js             # 拖拽状态机
      dialogs.js          # 导入/导出/诊断
  test/
```

### 7.2 加载与依赖

- `package.json`：
  - `type: "module"`，`main: "lib/index.js"`，`exports: { "./client": "./lib/client.js" }`
  - `dsh.client.platform: "web"`，`dsh.client.inject: ["@deepseek-ai/dsh-client-ui-slots", "@deepseek-ai/dsh-client-ui-sidebar", "@deepseek-ai/dsh-client-ui-conversation", "@deepseek-ai/dsh-client-ui-sidebar-right", "@deepseek-ai/dsh-client-locale"]`
  - `dsh.bundle.patch: "./cordis.patch.yml"`，`engines.dsh: ">=0.2.2-rc.3 <0.3.0"`（与 dsh-better-sidebar 对齐）
- `cordis.patch.yml` 只插入一个 `id: omni-layout` 条目，host half 不做任何事；所有 UI 在 client bundle 内。
- **不依赖** `dsh-better-sidebar` 或 `dsh-sidebar-manager` 的源码；只在运行时探测它们的 DOM 标记/服务，做协作或 observe-only。

### 7.3 适配器接口

每个区域实现同一个接口，差异全部收敛在适配器：

```js
/**
 * @typedef {Object} RegionAdapter
 * @property {string} id
 * @property {'base'|'extension'} tier  // 基础布局区域或扩展布局区域
 * @property {string[]} slots           // 该区域依赖的宿主槽位
 * @property {() => Entry[]} discover   // 返回可管理条目
 * @property {() => Anchor[]} anchors    // 固定锚点
 * @property {(order: string[]) => void} applyOrder
 * @property {(key: string, hidden: boolean) => void} applyHidden
 * @property {() => void} restore
 * @property {() => Diagnostic[]} diagnose
 */
```

`Entry` 至少包含：

```ts
type Entry = {
  key: string;             // 稳定键：<owner>/<plugin>#<entry>
  label: string;
  owner: 'host' | 'plugin';
  plugin?: string;
  region: RegionId;
  slot?: string;
  order: number;           // 默认 order
  hideable: boolean;
  anchor?: boolean;
  element?: HTMLElement;   // 仅运行时
  source: 'declared' | 'registry' | 'dom';
};
```

### 7.4 发现顺序（优先级从高到低）

1. **声明属性**：`[data-dsh-layout-key]`（插件作者明确声明）；
2. **槽位注册表**：`ctx.get('slots').entriesOfSlot(slot)`（适用于 list/keyed 槽）；
3. **右栏服务**：`ctx.betterSidebar.getTabs()`（若存在）；
4. **DOM 结构**：`[data-slot]` 锚点下的直接可见子节点 + 稳定的 `data-*`/`aria-label`/文本；
5. **人工登记**：用户/作者在 `omni-layout.registry.json` 里补的映射（仅本地）。

第 5 级是兜底，仍无法识别时进入 `unknown`，不强行管理。

### 7.5 应用管线

```text
read layout document
  → discover all regions
  → reconcile keys (declared > registry > dom > manual)
  → diff: order/hidden/orphans
  → plan (atomic, per-region)
  → apply in one animation frame
  → observe mutations, re-apply if DOM replaced
```

- **原子性**：一个区域内的所有排序在同一个 `requestAnimationFrame` 内完成，避免闪烁；
- **幂等**：重复 apply 不产生额外 DOM 变更；
- **可逆**：应用前保存每个父节点的原始 childNodes 顺序快照，restore 时按快照恢复。

### 7.6 与 React 共存

DSH 客户端是 React 渲染的，直接 `appendChild` 会被下一次 render 覆盖。策略：

1. 优先使用宿主槽位的 `order` 属性/注册顺序（真正影响 React 渲染）；
2. 对无法改注册顺序的槽位（如 `conversation.view`），在 DOM 层做**同父节点内重排**，并监听 `MutationObserver`；
3. 重排时保留 React 的 key 节点，不 clone、不 re-parent 到其他父节点；
4. 每次 render 后比较当前顺序与目标顺序，只有不同才重排，避免无限循环；
5. 对 `display: contents` 的槽外壳，测量其**父容器**而不是外壳本身。

### 7.7 多窗口与跨窗口

- 布局文档通过 host API 持久化（见 §8.4），所有窗口读同一份；
- 写入使用 `revision` 乐观锁：窗口 A 保存时若 revision 落后，提示「另一个窗口已修改，是否合并/覆盖」；
- 桌面端多开时，以 host 存储为准，`localStorage` 仅缓存；
- 不监听其他窗口的 DOM，只监听存储变更事件（若宿主提供）。

### 7.8 与其他布局管理器共存

- 启动扫描：`data-dsh-layout-managed-by`、`data-uihub-*`、`data-snc-*`、`data-dshl-*`；
- 如果某区域已被接管：本插件进入 **observe-only**，只显示「该区域由 X 管理」，不写 DOM；
- 用户可显式「强制接管」，此时先让另一个管理器 restore，再写自己的标记；
- 绝不和 dsh-sidebar-manager 同时写同一列表：若检测到 `dsh-sidebar-nav-collapse:state` 存在，提供「导入并停用对方」向导。

### 7.9 性能预算

- 首次发现：< 100ms（13k 目录无关；只扫描当前 DOM 的 5 个区域）；
- 每次 MutationObserver 回调：< 8ms，超过则合并到下一帧；
- 面板打开：< 50ms；
- 内存：布局文档 < 100KB，诊断 < 1MB；
- 不在 `requestAnimationFrame` 外做同步布局读取（避免 layout thrash）。

### 7.10 错误隔离

- 每个适配器包在 `try/catch` 中，一个区域失败不影响其他区域；
- 任何 DOM 操作失败 → 立即 restore 该区域并进入 observe-only；
- 全局 `window.onerror`/`unhandledrejection` 只记录诊断，不弹窗打扰；
- 提供「安全模式」启动参数（`?layoutSteward=safe`）。

---

## 8. 数据模型与持久化

### 8.1 布局文档

采用 [§50.8](https://github.com/abworks-dev/dsh-plugin-ui-conventions/blob/main/conventions/50-layout-regions.md) 的 `dsh.layout/v1`：

```json
{
  "schema": "dsh.layout/v1",
  "version": 1,
  "id": "profile-default",
  "name": "默认",
  "scope": "profile",
  "revision": 7,
  "updatedAt": "2026-11-30T10:00:00.000Z",
  "host": { "dsh": "0.2.3-alpha.2", "platform": "desktop" },
  "regions": {
    "sidebar.top": { "order": [], "hidden": [], "groups": [], "options": {} },
    "sidebar.footer": { "order": [], "hidden": [], "groups": [], "options": { "form": "auto" } },
    "rightbar": { "order": [], "hidden": [], "groups": [], "options": { "defaultTab": null } },
    "conversation.header": {
      "order": { "actions": [], "utilities": [] },
      "hidden": [], "groups": [], "options": {}
    },
    "conversation.viewtabs": { "order": [], "hidden": [], "groups": [], "options": {} }
  },
  "orphans": []
}
```

规则见 §50.8.2：`hidden` 必须是 `order` 子集；未知 key 进 `orphans`；`revision` 单调递增；导入先 dry-run；导出不含隐私字段。

### 8.2 运行时状态

```ts
type RuntimeState = {
  mode: 'observe' | 'managed';
  editing: boolean;
  activeRegion: RegionId | null;
  lastGood: LayoutDocument;   // 内存快照
  undoStack: LayoutDocument[]; // 最多 30
  redoStack: LayoutDocument[];
};
```

### 8.3 作用域

| scope | 存储位置 | 适用 |
| --- | --- | --- |
| `profile` | `$DSH_HOME/storages/dsh-omni-layout/profile.json` | 默认，所有会话共用 |
| `workspace` | `$DSH_HOME/storages/dsh-omni-layout/workspaces/<hash>.json` | 按工作区 |
| `session` | 内存 + `sessionStorage` | 临时试验，不持久化到磁盘 |

**默认 `profile`**，与 dsh-better-sidebar 的「按会话」不同：布局是用户习惯，不应该每个会话重来。

### 8.4 存储 API

Host half 暴露最小 API：

```http
GET  /api/dsh-omni-layout/layout?scope=profile
POST /api/dsh-omni-layout/layout
POST /api/dsh-omni-layout/backup
GET  /api/dsh-omni-layout/backups
POST /api/dsh-omni-layout/restore
```

- 仅本机 owner 可读写（与 dsh-sidebar-organizer 的 `/api/.../layout` 同思路）；
- 写入先写临时文件再原子 rename；
- 拒绝路径穿越、拒绝非 JSON、限制 1MB；
- `localStorage` 只作为启动缓存与降级，不作为权威源。

### 8.5 从 dsh-sidebar-manager 迁移

如果检测到 `dsh-sidebar-nav-collapse:state`（v3）：

| 旧字段 | 新位置 | 说明 |
| --- | --- | --- |
| `order` | `sidebar.top.order` | 面板行顺序，按 id 迁移 |
| `hidden` | `sidebar.top.hidden` | 面板行隐藏 |
| `orderViews` | `conversation.viewtabs.order` | View tab 顺序 |
| `views` | `conversation.viewtabs.hidden` | View tab 隐藏 |
| `actions` | `sidebar.panellist.actions` 的隐藏集合（诊断用） | 宿主 More 菜单行，不强行迁移 |
| `folded` | `sidebar.top.options.folded` | 侧栏顶部折叠态 |
| `pins` | 不迁移 | 宿主图钉状态，不归布局管家 |

迁移只在用户确认后进行，原 key 保留 7 天，可回滚。

### 8.6 备份与恢复

- 写入前自动备份：`backups/<timestamp>-<revision>.json`，最多 10 份；
- 恢复：选择备份 → dry-run → 确认 → 写入（revision+1）；
- 「恢复默认」生成一份空文档（仅 `schema/version/host`），不删除备份；
- 导入失败：不修改当前文档，显示失败原因与 diff。

### 8.7 隐私

布局文档只包含：区域 ID、稳定键、顺序、隐藏状态、分组名、order 档。不包含：会话内容、token、账号 ID、插件配置、DOM 文本。导出前用白名单过滤，避免把 `aria-label` 里的用户内容带出去。

---

## 9. 上游 issue/PR 助手

### 9.1 为什么放在插件里

用户明确要求：「经本机使用者的允许下，支持在遵守社区礼仪的前提下给插件上游提这类 UI 组件布局改进的 issue/PR」。这不是一个独立的 CLI 工具能解决的——**证据在运行时**（DOM 结构、实际宽度、同排邻居、插件注册项），只有布局管家能看到。因此助手必须是插件的内置能力，而不是外部脚本。

### 9.2 流程

```text
检测不合规
  → 收集证据（DOM 快照、区域、同排条目、宽度、截图可选）
  → 匹配插件（package.json / git remote / registry）
  → 查重（GitHub issue 搜索）
  → 生成 issue.md + preview.html + 可选 preview.png
  → 在面板中预览
  → 用户勾选「我确认这是事实、我愿意公开这些信息」
  → 用户选择：复制到剪贴板 / 打开 GitHub 新 issue 页面 / 由用户自己执行 gh
  → 记录已提交 URL（用户回填）
```

### 9.3 生成物

**issue.md** 结构：

```markdown
## 现象
在 DSH 0.2.3-alpha.2（desktop）中，`<plugin>` 的 `<entry>` 在 `sidebar.footer` 渲染为 42px 文字按钮，但与同排两个 36×36 图标按钮并列，导致基线不一致、右侧溢出 12px。

## 复现
1. 安装 `<plugin>@<version>` 与 `<other>@<version>`
2. 打开 DSH，侧栏宽度 240px
3. 观察 `sidebar.footer.action` 的第三个按钮

## 证据
- 区域：`sidebar.footer`
- 槽位：`sidebar.footer.action`
- 同排 count：3
- rowWidth：236px
- 当前渲染：42px 文字态
- 期望：按社区约定 §20.3，count>2 应使用 36×36 图标态
- DOM：`<button class="...">...</button>`（已脱敏）
- 截图：preview.png

## 建议
按 `dsh-plugin-ui-conventions` §20.3 的容量规则，在 `count>2` 时降级为图标态；或为该入口声明 `data-dsh-layout-order` 并移入 More。

## 环境
- DSH：0.2.3-alpha.2
- 插件：`<plugin>@<version>`
- 社区约定：v1.2（§20）/ v0.1-草案（§50）
```

**preview.html**：自包含、无外链、无脚本，用纯 CSS 画「当前 vs 建议」两栏，附实测像素；不引用用户截图，避免泄露。

### 9.4 同意闸门（硬性）

- 默认 **dry-run**：只生成、不提交；
- 提交前必须显示完整的 issue 正文与附件列表；
- 必须由用户勾选三项：
  1. 「我确认以上内容是事实，不是猜测」；
  2. 「我同意公开这些环境信息（DSH 版本、插件版本、DOM 片段）」；
  3. 「我遵守该仓库的 CONTRIBUTING / issue 模板 / 行为准则」；
- 用户未勾选时，「复制」「打开」按钮禁用；
- **本插件永不调用 `gh issue create` / `gh pr create` 自动提交**；最多打开浏览器的新 issue 页面，由用户自己点「Submit」；
- 如果用户选择「由我执行 gh」，只把命令复制到剪贴板，不执行。

### 9.5 仓库识别与查重

- 仓库识别顺序：`package.json.repository` → `git remote get-url origin` → npm `repository` 字段 → 插件注册表的 `url`；
- 查重：`gh issue list -R <repo> --search "dsh-plugin-ui-conventions" --state all`（若 gh 可用），或 GitHub Search API；
- 如果已有同题 issue：不重复创建，显示「已有 #123，是否补充证据？」；
- 遵守目标仓库的 issue 模板：若存在 `.github/ISSUE_TEMPLATE/*.yml`，生成对应字段；找不到就保持通用结构。

### 9.6 PR 模式（后续）

PR 比 issue 风险高，设计为 **M6 之后**：

- 只支持「一行式修复」：例如给入口加 `data-dsh-layout-key`、把 `width:100%` 改成 §20 的图标态；
- 生成 patch 前先 clone 到临时目录、跑目标仓库测试；
- 生成 `git diff` + 测试结果 + 截图；
- 仍然不自动 push；用户自己 fork/push/开 PR；
- 如果目标仓库没有测试或 CI，PR 模式默认禁用，只生成 issue。

### 9.7 审计日志

每次生成/复制/打开记录到 `$DSH_HOME/storages/dsh-omni-layout/proposals.jsonl`：

```json
{"ts":"2026-11-30T10:00:00Z","repo":"acme/dsh-weather","plugin":"dsh-weather@1.2.3","kind":"issue","action":"generated","hash":"sha256:..."}
```

不记录用户剪贴板内容，不记录 token。用户可一键清空。

### 9.8 红线

- 不伪造截图、不伪造 DOM、不夸大影响；
- 不把「我的审美偏好」写成「bug」；
- 不群发、不刷 issue、不 @ 维护者；
- 不在 issue 里放用户隐私、会话内容、token；
- 不绕过目标仓库的模板与行为准则；
- 用户拒绝后不再重复询问同一插件。

---

## 10. 安全、隐私、可访问性

### 10.1 安全

- 所有 DOM 操作只作用于 `data-dsh-layout-managed-by` 标记的区域内；
- 不执行插件提供的 HTML/JS；预览 HTML 用 `textContent` 构造，禁用 `innerHTML`；
- 导入的布局文档先 schema 校验，再白名单过滤 key；拒绝 `__proto__`/`constructor` 等原型污染键；
- host API 只监听 `127.0.0.1`，校验 `Origin`/`Sec-Fetch-Site`，拒绝跨站；
- 备份文件写前校验路径，禁止 `..`。

### 10.2 隐私

- 不上传任何数据；无遥测；
- 诊断 JSON 默认脱敏：去掉文本、href、账号名，只保留结构；
- 上游提案的截图只截目标区域，自动模糊头像/用户名（可选）。

### 10.3 可访问性

- 所有拖拽都有键盘等价操作；
- 隐藏条目设置 `inert`，Tab 不进入；
- 面板焦点陷阱 + `Esc` 关闭 + 焦点归还触发按钮；
- 拖拽时有 `aria-live` 播报「已移动到第 3 位，共 6 项」；
- 支持 `prefers-reduced-motion`：关闭 ghost 动画与自动滚动；
- 对比度遵循主题 token，不硬编码颜色。

---

## 11. 里程碑

| 阶段 | 范围 | 交付 | 验收 |
| --- | --- | --- | --- |
| **M0** | 发现与诊断（observe-only） | 五区域扫描、稳定键、诊断面板、冲突检测 | 在本机 10+ 插件环境完整列出 5 区域，无写 DOM |
| **M1** | `sidebar.top` 排序/隐藏/分组 | 就地编辑、拖拽、撤销、预设 | 与 dsh-sidebar-manager 功能对齐，支持导入其状态 |
| **M2** | `sidebar.footer` 排序/隐藏 + 表单模式 | 按 §20 容量自动切文字/图标；卡片型按 §25 | 10 个 footer 条目下无溢出、无基线错位 |
| **M3** | `conversation.header` + `conversation.viewtabs` | actions/utilities 两段排序；View tab 排序/隐藏 + More | 右上角与标题右侧的每个按钮都能识别并操作 |
| **M4** | `rightbar` | 与 dsh-better-sidebar 协作：tab 顺序/默认 tab/宽度偏好 | 内置 6 tab + 3 第三方 tab 下可排序，刷新保留 |
| **M5** | 布局文档/预设/导入导出/多窗口 | `dsh.layout/v1`、备份、合并 | 两台机器导入导出一致；冲突可解决 |
| **M6** | 上游提案助手 | issue 生成、预览、同意闸门、审计 | 对一个真实插件生成可提交 issue；不自动提交 |
| **M7** | 稳定性 | 宿主升级回归、性能、a11y、文档 | 通过 §50.11 验收清单 |

**MVP 建议**：M0 + M1 + M2 + M3 + M5 的导入导出。右侧栏放 M4，上游提案放 M6——因为它需要前四个区域的真实数据才有说服力。

---

## 12. 验收标准

### 12.1 功能

- [ ] 五个区域都能在诊断面板中列出条目，且能区分「可管理/固定/未知」；
- [ ] `sidebar.top` 的排序、隐藏、恢复、分组、撤销、刷新持久化全部通过；
- [ ] `sidebar.footer` 在 1/2/3/6/10 个条目下按 §20 的容量规则切换文字/图标，无溢出；
- [ ] `conversation.header` 的 actions/utilities 可分别排序，corner 不被移动；
- [ ] `conversation.viewtabs` 可排序/隐藏，当前 tab 不可隐藏，More 菜单同步；
- [ ] `rightbar` 在 dsh-better-sidebar 存在时可排序/设置默认 tab；不存在时优雅降级；
- [ ] 导入导出 `dsh.layout/v1` 往返一致，未知 key 进 orphans；
- [ ] 从 dsh-sidebar-manager v3 迁移后顺序/隐藏一致；
- [ ] 上游提案生成 issue.md + preview.html，未同意时不能提交。

### 12.2 非功能

- [ ] 首次发现 < 100ms；MutationObserver 回调 < 8ms；
- [ ] 无 `position: fixed` 的任意元素浮动；
- [ ] 不改宿主 `flex-wrap`/`flex-direction`/`gap`/`padding`；
- [ ] 所有拖拽有键盘等价；
- [ ] 隐藏条目 `inert`，Tab 不进入；
- [ ] 安全模式可恢复；
- [ ] 卸载后所有 `data-dsh-layout-*` 清除，原始顺序恢复。

### 12.3 社区约定

- [ ] §50 的 I1–I5 全部满足；
- [ ] 新条目按 order 档插入，不打断用户顺序；
- [ ] 单写者：同一区域不与 dsh-ui-hub/dsh-sidebar-manager 同时接管；
- [ ] 上游提案遵守 §50.10 的 8 条礼仪。

---

## 13. 开放问题

1. **右侧栏 tab 顺序**：`dsh-better-sidebar` 的 `registerTab` 有 `order`/`hidden`，但没有运行时 setter。是先做 DOM 覆盖，还是先给上游提 PR 加 `setTabOrder`/`setTabHidden`？本设计建议 **M4 先 DOM 覆盖 + observe-only 兜底，同时准备 PR**。
2. **`conversation.viewtabs` 的注册顺序**：`conversation.view` 是 list，但宿主是否允许运行时改 `order` 取决于 `slots` 服务是否暴露 `updateEntry`；需要实测（本机 `Slots` 服务 API 未见 setter）。若不可改，DOM 重排是唯一路径。
3. **`sidebar.top` 的「新会话」行**：`sidebar.session.action` 是 hoc，不是 list；它是否应该被视为固定锚点？本设计暂定固定，不参与排序。
4. **`sidebar.panellist.actions`**：这是 More 菜单的行，和 `sidebar.panellist` 不是同一列表；它的排序是否需要单独 UI？M1 先只读诊断，M3 再决定。
5. **多窗口**：DSH 桌面端是否支持多窗口同时打开同一 profile？若支持，host API 的 revision 锁必须实现；若不支持，可降级为单窗口锁。
6. **与 dsh-sidebar-organizer 的迁移**：它的 JSON v4 字段与本设计不同，是否值得做一键导入？优先级低于 dsh-sidebar-manager。
7. **插件作者声明属性的推广**：`data-dsh-layout-*` 需要上游插件配合；是先做「自动推断」让用户无感，还是先做「严格声明」让作者补？本设计选择 **自动推断 + 诊断提示**，避免一开始就要求作者改代码。

---

## 附录 A：关键源码事实

- `dsh-sidebar-manager/lib/client.js` 2,901 行；`STATE_VERSION = 3`；`emptyState()` 在 `:948`；`commit()` 在 `:1066-1075`；`liftLabelsToIds()` 在 `:1026-1059`；DOM 定位 `nav[class*="panelList"]`、`div[data-conversation-tabs] > button[role="tab"]`。
- `dsh-ui-hub/lib/client.js` 3,327 行；`STORAGE_KEY = "dsh-ui-hub:layout:v1"`；`GAP = 12`、`MARGIN = 16`；`DISCOVER_MS = 320`；`trackGesture`、`onEditPointerDown`、`solveCollisions`、`arrangeNow`、`exportLayout/importLayout`。
- `dsh-better-sidebar/lib/types/client/service.d.ts:162-181,760-790`：`TabDescriptor` 含 `order?`（默认 100）与 `hidden?`；`BetterSidebarService` 有 `registerTab/getTabs/registerFileViewer/registerFileIcon/registerFileAction/registerTabAction`，无运行时排序 setter。
- DSH 0.2.3-alpha.2 客户端 Slots：`sidebar`、`rightbar`、`conversation.header`、`conversation.session.header.*`、`conversation.view`、`conversation.composer.bar` 等；具体条目见 [region-map.md](./region-map.md)。

## 附录 B：参考实现骨架

```js
// lib/client.js（示意）
export const inject = ['slots', 'layout', 'locale'];

export function apply(ctx) {
  const regions = createRegions(ctx);
  const store = createStore(ctx);
  const steward = createSteward({ regions, store });

  ctx.effect(() => steward.start());
  ctx.effect(() => () => steward.stop());
}

function createSteward({ regions, store }) {
  let doc = store.load();
  let runtime = { mode: 'observe', editing: false, undoStack: [], redoStack: [] };

  return {
    start() {
      const report = regions.diagnose();
      if (!report.canManage) return; // observe-only
      regions.apply(doc);
      observe(() => regions.diff(doc) && regions.apply(doc));
    },
    stop() {
      regions.restore();
      store.flush();
    },
    setOrder(region, keys) { /* validate, commit, apply */ },
    setHidden(region, key, hidden) { /* validate, commit, apply */ },
    undo() { /* pop, apply */ },
    export() { return store.serialize(doc); },
    import(text) { /* schema validate, dry-run, confirm, apply */ },
  };
}
```

## 附录 C：术语表

| 术语 | 含义 |
| --- | --- |
| 区域（region） | 一个有明确边界的布局单元，如 `sidebar.footer` |
| 条目（entry） | 区域内的一个可管理项，如一个 footer 按钮 |
| 固定锚点（anchor） | 不可排序/隐藏的宿主元素，如 Settings、当前 View |
| 稳定键（stable key） | `<owner>/<plugin>#<entry>`，跨渲染识别同一条目 |
| 布局文档（layout document） | `dsh.layout/v1` JSON，保存全部区域状态 |
| 观察模式（observe-only） | 只读诊断，不写 DOM |
| 安全模式（safe mode） | 启动异常时的只读恢复状态 |
