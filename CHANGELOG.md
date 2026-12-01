# Changelog

## 0.1.0 — 2026-12-01

- 建立独立仓库与插件骨架（`lib/index.js`、`lib/client.js`、`cordis.patch.yml`）。
- 纳入多区域布局管理器的设计稿、区域地图与调研附录。
- 术语统一为「基础布局区域（Base Regions，`tier: "base"`）」与「扩展布局区域（Extension Regions，`tier: "extension"`）」。
- 目标实现五个基础布局区域：`sidebar.top`、`sidebar.footer`、`rightbar`、`conversation.header`、`conversation.viewtabs`。

后续版本按设计稿里程碑推进：只读探测 → 区域适配器 → 编辑面板 → 预设与导入导出 → 上游提案助手。
