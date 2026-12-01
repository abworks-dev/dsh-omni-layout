# dsh-omni-layout

> 多区域布局管理器，让 DSH 各处的第三方插件 UI 使用同一套排序、显隐、收纳和布局保存规则。

`dsh-omni-layout` 是 [dsh-plugin-ui-conventions](https://github.com/abworks-dev/dsh-plugin-ui-conventions) 社区约定 §50 的第一个参考实现。它管理的是**区域**，不是整页任意 DOM：每个区域只允许约定内的操作，区域边界、固定锚点和宿主容器都不被改造。

## 管理的五个区域

| 区域 ID | 用户看到的位置 | 典型内容 |
| --- | --- | --- |
| `sidebar.top` | 左侧栏顶部（口语中的 sidebar header） | 品牌、新会话、工作区列表、面板列表、插件入口 |
| `sidebar.footer` | 左侧栏底部 | 设置旁的动作、账号/设备/数据类入口 |
| `rightbar` | 右侧栏 | 右栏页签顺序、默认页签、展开/关闭 |
| `conversation.header` | 会话标题行及右上角 | 标题旁动作、右对齐工具、最右角控件 |
| `conversation.viewtabs` | 会话标题下方的 tabbar | 对话、轨迹、上下文、画廊、编队、统计等 View |

固定锚点不参与编辑：品牌、设置入口、当前会话标签、右栏开关本身、宿主 Modal 和输入框都不允许被隐藏或搬走。

## 设计文档

- [设计稿：多区域布局管理器](docs/design/dsh-omni-layout.md)
- [区域地图：截图 → 槽位](docs/design/region-map.md)
- [附录 A：竞品调研与源码事实](docs/design/dsh-omni-layout-appendix.md)
- [社区约定 §50：多区域布局扩展（草案）](https://github.com/abworks-dev/dsh-plugin-ui-conventions/blob/main/conventions/50-layout-regions.md)

## 设计图

> 以下为按 DSH 桌面端界面结构重建的示意图，不是真实截图；界面内容全部为示例。

![五区域总览](docs/design/assets/regions-overview.png)

*五区域总览：`sidebar.top`、`sidebar.footer`、`conversation.header`、`conversation.viewtabs`、`rightbar`。*

![扩展候选区域](docs/design/assets/regions-extended.png)

*扩展候选：P1 `conversation.composer` / `conversation.message-actions`，P2 `settings` / `sidebar.workspaces`，P3 `shell.bottom`。*

## 当前状态

**0.1.0 脚手架阶段。** 仓库已建立插件骨架、设计稿和烟测；运行时区域适配器与编辑面板尚未实现。安装后暂时只暴露一个只读的 `window.__dshOmniLayout`，不会改动现有界面。

## 管理范围

v1 先实现五个核心区域；`conversation.composer`、`conversation.message-actions`、`settings`、`sidebar.workspaces` 行内动作、`shell.bottom` 作为扩展候选，按 P1/P2/P3 分批接入，详见[设计稿 §5A](docs/design/dsh-omni-layout.md#5a-设计渲染与扩展候选v02)。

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
