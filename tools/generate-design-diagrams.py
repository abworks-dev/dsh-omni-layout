#!/usr/bin/env python3
"""Generate the UI renders used by docs/design/dsh-omni-layout.md."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "design" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#0b0d10"
WINDOW = "#111419"
LINE = "#262c35"
LINE_2 = "#333b47"
TEXT = "#e7ebf2"
TEXT_2 = "#aab3c2"
TEXT_3 = "#727d8e"
BLUE = "#4c8dff"
GREEN = "#42c98b"
PURPLE = "#b07cff"
ORANGE = "#ff9f43"
PINK = "#ff6fa5"
AMBER = "#ffd166"
WHITE = "#ffffff"
FONT_REGULAR = "C:/Windows/Fonts/msyh.ttc"
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REGULAR, size)


def rgba(hex_color: str, alpha: int):
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def rounded(draw, box, radius=12, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(draw, xy, s, size=16, color=TEXT, bold=False, anchor="la"):
    draw.text(xy, s, font=font(size, bold), fill=color, anchor=anchor)


def dashed_rect(draw, box, color, width=2, dash=10, gap=7):
    x1, y1, x2, y2 = box
    for x in range(x1, x2, dash + gap):
        draw.line((x, y1, min(x + dash, x2), y1), fill=color, width=width)
        draw.line((x, y2, min(x + dash, x2), y2), fill=color, width=width)
    for y in range(y1, y2, dash + gap):
        draw.line((x1, y, x1, min(y + dash, y2)), fill=color, width=width)
        draw.line((x2, y, x2, min(y + dash, y2)), fill=color, width=width)


def badge(draw, xy, label, color, size=13):
    x, y = xy
    bf = font(size, True)
    tw = draw.textlength(label, font=bf)
    rounded(draw, (x, y, x + tw + 18, y + size + 12), 8, fill=rgba(color, 32), outline=color, width=1)
    text(draw, (x + 9, y + 5), label, size, color, True)


def line_arrow(draw, start, end, color=LINE_2, width=2):
    draw.line((start, end), fill=color, width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    for delta in (0.45, -0.45):
        draw.line((end[0] - 10 * math.cos(angle - delta), end[1] - 10 * math.sin(angle - delta), end[0], end[1]), fill=color, width=width)


def icon_square(draw, box, glyph, size=15, color=TEXT_2, fill="#1d232c"):
    rounded(draw, box, 7, fill=fill, outline=LINE)
    x1, y1, x2, y2 = box
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    if glyph in ("≡", "☰"):
        for dy in (-5, 0, 5):
            draw.line((cx - 8, cy + dy, cx + 8, cy + dy), fill=color, width=2)
    elif glyph in ("▣", "▤"):
        draw.rectangle((cx - 8, cy - 7, cx + 8, cy + 7), outline=color, width=2)
        draw.line((cx - 4, cy - 2, cx + 4, cy - 2), fill=color, width=1)
        draw.line((cx - 4, cy + 2, cx + 2, cy + 2), fill=color, width=1)
    elif glyph in ("⤓", "↓"):
        draw.line((cx, cy - 8, cx, cy + 4), fill=color, width=2)
        draw.line((cx - 4, cy, cx, cy + 4), fill=color, width=2)
        draw.line((cx + 4, cy, cx, cy + 4), fill=color, width=2)
        draw.line((cx - 7, cy + 8, cx + 7, cy + 8), fill=color, width=2)
    elif glyph in ("…", "⋯"):
        for dx in (-6, 0, 6):
            draw.ellipse((cx + dx - 1.5, cy - 1.5, cx + dx + 1.5, cy + 1.5), fill=color)
    elif glyph == "◫":
        draw.rectangle((cx - 9, cy - 7, cx + 9, cy + 7), outline=color, width=2)
        draw.line((cx + 1, cy - 7, cx + 1, cy + 7), fill=color, width=2)
    elif glyph == "＋":
        draw.line((cx - 7, cy, cx + 7, cy), fill=color, width=2)
        draw.line((cx, cy - 7, cx, cy + 7), fill=color, width=2)
    elif glyph == "⌕":
        draw.ellipse((cx - 7, cy - 8, cx + 3, cy + 2), outline=color, width=2)
        draw.line((cx + 2, cy + 1, cx + 8, cy + 7), fill=color, width=2)
    elif glyph == "◇":
        draw.polygon([(cx, cy - 8), (cx + 8, cy), (cx, cy + 8), (cx - 8, cy)], outline=color)
    elif glyph == "◉":
        draw.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), outline=color, width=2)
        draw.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=color)
    elif glyph == "⇄":
        draw.line((cx - 8, cy - 3, cx + 8, cy - 3), fill=color, width=2)
        draw.line((cx + 4, cy - 7, cx + 8, cy - 3), fill=color, width=2)
        draw.line((cx + 8, cy + 3, cx - 8, cy + 3), fill=color, width=2)
        draw.line((cx - 4, cy + 7, cx - 8, cy + 3), fill=color, width=2)
    else:
        draw.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), outline=color, width=2)


def window_chrome(img, title):
    d = ImageDraw.Draw(img, "RGBA")
    rounded(d, (0, 0, img.width, 44), 0, fill="#0e1115")
    d.line((0, 44, img.width, 44), fill=LINE, width=1)
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        d.ellipse((18 + i * 22, 17, 30 + i * 22, 29), fill=c)
    text(d, (100, 12), title, 15, TEXT_2)


def sidebar_top(d, x=14, y=66, w=316, h=492):
    rounded(d, (x, y, x + w, y + h), 12, fill=rgba(BLUE, 16), outline=BLUE, width=2)
    badge(d, (x + 12, y + 10), "sidebar.top（图1）", BLUE)
    rounded(d, (x + 20, y + 48, x + 52, y + 80), 10, fill="#235fca")
    text(d, (x + 36, y + 63), "D", 17, WHITE, True, "mm")
    text(d, (x + 62, y + 54), "DeepSeek", 19, TEXT, True)
    icon_square(d, (x + 270, y + 52, x + 296, y + 78), "≡")
    rounded(d, (x + 20, y + 94, x + w - 20, y + 134), 9, fill="#1b222c", outline=LINE)
    text(d, (x + 34, y + 103), "＋", 17, TEXT_2)
    text(d, (x + 58, y + 104), "新会话", 16, TEXT)
    text(d, (x + 22, y + 154), "面板", 13, TEXT_3, True)
    rows = ["插件", "插件市场", "自动化任务", "上下文洞察", "代码评审", "免费搜索", "更多"]
    for i, row in enumerate(rows):
        ry = y + 182 + i * 42
        if i == 0:
            rounded(d, (x + 12, ry - 5, x + w - 12, ry + 32), 8, fill=rgba(WHITE, 7))
        if i < 6:
            d.ellipse((x + 26, ry + 12, x + 34, ry + 20), fill=BLUE if i == 0 else TEXT_3)
        else:
            for dx in (-6, 0, 6):
                d.ellipse((x + 27 + dx, ry + 15, x + 30 + dx, ry + 18), fill=TEXT_3)
        text(d, (x + 44, ry + 3), row, 15, TEXT if i < 6 else TEXT_2)
        if i < 6:
            d.ellipse((x + w - 40, ry + 8, x + w - 34, ry + 14), fill=TEXT_3)


def sidebar_footer(d, x=14, y=842, w=316, h=188):
    rounded(d, (x, y, x + w, y + h), 12, fill=rgba(ORANGE, 16), outline=ORANGE, width=2)
    badge(d, (x + 12, y + 10), "sidebar.footer（图2）", ORANGE)
    rounded(d, (x + 16, y + 44, x + w - 16, y + 82), 8, fill="#1a1f26", outline=LINE)
    text(d, (x + 28, y + 53), "-  Magpie 代理与 EAC 渠道咨询", 13, TEXT_2)
    text(d, (x + 290, y + 53), "3天", 12, TEXT_3)
    for i, g in enumerate(["▣", "◉", "⇄", "⤓", "▤", "◌"]):
        bx = x + 20 + i * 42
        icon_square(d, (bx, y + 98, bx + 34, y + 132), g, 14, fill="#1d232c")
    d.ellipse((x + w - 56, y + 98, x + w - 22, y + 132), fill="#3b4657")
    text(d, (x + w - 39, y + 114), "AB", 12, WHITE, True, "mm")
    text(d, (x + 20, y + 150), "设置入口固定 · 动作条可编排", 12, TEXT_3)


def conversation_header(d, x=344, y=68, w=970, h=78):
    rounded(d, (x, y, x + w, y + h), 12, fill=rgba(GREEN, 14), outline=GREEN, width=2)
    badge(d, (x + 14, y + 10), "conversation.header（图3 + 图4 标题右侧）", GREEN)
    text(d, (x + 18, y + 42), "对于本项目，我现在想做个类…", 18, TEXT, True)
    icon_square(d, (x + 300, y + 42, x + 322, y + 64), "◇")
    rounded(d, (x + 334, y + 42, x + 424, y + 66), 12, fill="#1b222c", outline=LINE)
    text(d, (x + 344, y + 46), "标准模式", 12, TEXT_2)
    rounded(d, (x + 436, y + 42, x + 516, y + 66), 12, fill="#1b222c", outline=LINE)
    text(d, (x + 448, y + 46), "费用明细", 12, TEXT_2)
    icon_square(d, (x + 528, y + 42, x + 550, y + 64), "▤")
    for i, g in enumerate(["≡", "▣", "⤓", "…", "◫"]):
        bx = x + w - 238 + i * 44
        icon_square(d, (bx, y + 38, bx + 34, y + 72), g, 14, fill="#262d38" if i == 0 else "#1d232c")


def conversation_tabs(d, x=344, y=154, w=970, h=54):
    rounded(d, (x, y, x + w, y + h), 10, fill=rgba(PURPLE, 15), outline=PURPLE, width=2)
    badge(d, (x + 14, y + 6), "conversation.viewtabs（图4 下侧 tabbar）", PURPLE, 12)
    tx = x + 22
    for i, t in enumerate(["对话", "轨迹", "上下文", "画廊", "上下文", "编队", "统计", "…"]):
        text(d, (tx, y + 29), t, 14, TEXT if i == 0 else TEXT_2, i == 0)
        tw = d.textlength(t, font=font(14, i == 0))
        if i == 0:
            d.line((tx, y + 47, tx + tw, y + 47), fill=BLUE, width=3)
        tx += tw + 30


def rightbar(d, x=1340, y=68, w=326, h=962):
    rounded(d, (x, y, x + w, y + h), 12, fill=rgba(PINK, 14), outline=PINK, width=2)
    badge(d, (x + 14, y + 10), "rightbar（右侧栏）", PINK)
    for i, t in enumerate(["文件", "变更", "任务", "对话"]):
        tx = x + 18 + i * 70
        if i == 0:
            rounded(d, (tx - 8, y + 48, tx + 48, y + 74), 7, fill="#242b36")
        text(d, (tx, y + 53), t, 13, TEXT if i == 0 else TEXT_2, i == 0)
    files = ["- dsh-omni-layout", "  - docs", "    design", "      dsh-omni-layout.md", "      region-map.md", "    assets", "  - lib", "    client.js", "    index.js", "  package.json", "  README.md"]
    for i, f in enumerate(files):
        text(d, (x + 20, y + 96 + i * 30), f, 12, TEXT_2 if i else TEXT)
    rounded(d, (x + 16, y + 470, x + w - 16, y + 820), 9, fill="#141920", outline=LINE)
    text(d, (x + 30, y + 486), "dsh-omni-layout.md", 12, TEXT_3)
    for i, ww in enumerate([250, 210, 270, 180, 240, 200, 260, 160, 230, 190, 250, 170, 220]):
        d.rounded_rectangle((x + 30, y + 512 + i * 21, x + 30 + ww, y + 518 + i * 21), 3, fill="#2b3340")


def chat_area(d, x=344, y=210, w=970, h=660):
    rounded(d, (x + 520, y + 16, x + w - 24, y + 104), 12, fill="#1b2a44", outline="#284066")
    text(d, (x + 540, y + 30), "我觉得重点参考 dsh-sidebar-manager 和 uihub 来设计，", 13, TEXT)
    text(d, (x + 540, y + 54), "并把这几个位置的方案统一起来。", 13, TEXT)
    rounded(d, (x + 24, y + 128, x + 610, y + 336), 12, fill="#151a21", outline=LINE)
    d.ellipse((x + 40, y + 144, x + 68, y + 172), fill="#235fca")
    text(d, (x + 54, y + 158), "D", 12, WHITE, True, "mm")
    text(d, (x + 78, y + 146), "dsh-omni-layout", 13, TEXT, True)
    for i, ww in enumerate([520, 470, 540, 430, 500, 380]):
        d.rounded_rectangle((x + 42, y + 190 + i * 20, x + 42 + ww, y + 196 + i * 20), 3, fill="#2a3240")
    rounded(d, (x + 24, y + 348, x + 410, y + 380), 8, fill="#171c23", outline=LINE)
    for i, g in enumerate(["♡", "⧉", "▤", "⋯"]):
        icon_square(d, (x + 34 + i * 40, y + 350, x + 60 + i * 40, y + 376), g, 11, fill="#1d232c")
    text(d, (x + 220, y + 356), "反馈 · 引用 · 导出 · 更多", 11, TEXT_3)
    rounded(d, (x + 24, y + h - 126, x + w - 24, y + h - 42), 14, fill="#151a21", outline=LINE_2)
    text(d, (x + 42, y + h - 108), "给 dsh-omni-layout 发消息…", 13, TEXT_3)
    for i, g in enumerate(["＋", "⌕", "▤", "◉"]):
        bx = x + 42 + i * 38
        icon_square(d, (bx, y + h - 76, bx + 28, y + h - 48), g, 12, fill="#1d232c")
    rounded(d, (x + w - 84, y + h - 80, x + w - 42, y + h - 48), 9, fill=BLUE)
    text(d, (x + w - 63, y + h - 64), "↑", 16, WHITE, True, "mm")


def draw_base_window():
    img = Image.new("RGB", (1680, 1050), BG)
    d = ImageDraw.Draw(img, "RGBA")
    window_chrome(img, "DeepSeek Harness · dsh-omni-layout 设计示意")
    rounded(d, (0, 44, 340, 1050), 0, fill=WINDOW)
    rounded(d, (1340, 44, 1680, 1050), 0, fill=WINDOW)
    rounded(d, (340, 44, 1340, 1050), 0, fill=BG)
    d.line((340, 44, 340, 1050), fill=LINE)
    d.line((1340, 44, 1340, 1050), fill=LINE)
    sidebar_top(d)
    sidebar_footer(d)
    conversation_header(d)
    conversation_tabs(d)
    chat_area(d)
    rightbar(d)
    return img


def save(img, name):
    path = OUT / name
    img.save(path, "PNG", optimize=True)
    print(f"wrote {path} ({path.stat().st_size} bytes)")


def render_overview():
    img = draw_base_window()
    d = ImageDraw.Draw(img, "RGBA")
    lx, ly = 356, 984
    text(d, (lx, ly - 4), "五区域", 12, TEXT_3, True)
    for i, (name, color) in enumerate([("sidebar.top", BLUE), ("sidebar.footer", ORANGE), ("rightbar", PINK), ("conversation.header", GREEN), ("conversation.viewtabs", PURPLE)]):
        px = lx + 70 + i * 166
        d.ellipse((px, ly + 2, px + 9, ly + 11), fill=color)
        text(d, (px + 15, ly - 3), name, 11, TEXT_2)
    save(img, "regions-overview.png")


def render_extended():
    img = draw_base_window()
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle((0, 44, 1680, 1050), 0, fill=(5, 7, 10, 90))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")

    # P1: the composer band (actual card sits at y≈744…828)
    dashed_rect(d, (356, 730, 1320, 856), AMBER, 3, 12, 8)
    badge(d, (370, 704), "P1 · conversation.composer（候选）", AMBER, 13)

    # P1: assistant message action bar
    dashed_rect(d, (360, 552, 770, 600), AMBER, 3, 10, 7)
    badge(d, (780, 556), "P1 · conversation.message-actions（候选）", AMBER, 12)

    # P2/P3: workspace session rows
    rounded(d, (32, 612, 322, 784), 9, fill="#12161b", outline=LINE)
    text(d, (46, 622), "今天", 11, TEXT_3, True)
    sessions = ["优化插件布局体验", "竞品调研与差异矩阵", "更新 DSH 配置快照", "检查移动端配对"]
    for i, s in enumerate(sessions):
        yy = 646 + i * 32
        text(d, (46, yy), s, 11, TEXT_2 if i else TEXT)
        for dx in (0, 4, 8):
            d.ellipse((268 + dx, yy + 6, 270 + dx, yy + 8), fill=TEXT_3)
    dashed_rect(d, (24, 600, 330, 796), AMBER, 3, 10, 7)
    badge(d, (36, 574), "P2/P3 · sidebar.workspaces（候选）", AMBER, 12)

    # P2: settings navigation, placed in the empty right side of the chat area
    dashed_rect(d, (1010, 330, 1300, 524), AMBER, 3, 10, 7)
    rounded(d, (1022, 342, 1288, 512), 10, fill="#151a21", outline=LINE_2)
    text(d, (1034, 354), "设置", 15, TEXT, True)
    for i, s in enumerate(["通用", "模型", "插件", "外观", "快捷键", "关于"]):
        yy = 384 + i * 19
        if i == 0:
            rounded(d, (1030, yy - 3, 1220, yy + 14), 5, fill="#242b36")
        text(d, (1040, yy), s, 11, TEXT if i == 0 else TEXT_2)
    badge(d, (1022, 530), "P2 · settings（候选）", AMBER, 12)

    # P3: global status strip
    dashed_rect(d, (0, 1024, 1680, 1048), AMBER, 2, 10, 7)
    badge(d, (620, 1022), "P3 · shell.bottom（候选）", AMBER, 11)

    # legend below the window
    rounded(d, (350, 902, 1320, 998), 10, fill="#11151b", outline=LINE_2)
    text(d, (366, 912), "扩展候选：P1 高频先做 · P2 清晰但低频 · P3 受单占位/动态行限制", 12, TEXT, True)
    cols = [("P1", "输入区 composer", GREEN), ("P1", "消息动作", GREEN), ("P2", "设置导航", AMBER), ("P2/P3", "会话行", ORANGE), ("P3", "全局状态条", TEXT_2)]
    for i, (p, label, color) in enumerate(cols):
        x = 366 + i * 188
        badge(d, (x, 950), p, color, 11)
        text(d, (x + 48, 953), label, 11, TEXT_2)
    save(img, "regions-extended.png")


def render_edit_mode():
    W, H = 1500, 940
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img, "RGBA")
    window_chrome(img, "dsh-omni-layout · 编辑模式示意")
    rounded(d, (24, 66, 560, 916), 14, fill=WINDOW, outline=LINE)
    text(d, (44, 84), "侧栏顶部 · 编辑模式", 18, TEXT, True)
    badge(d, (44, 116), "正在编辑 sidebar.top", BLUE, 12)
    rows = [("插件市场", "dsh-market", True, False), ("DSH Market", "dsh-market", True, False), ("自动化任务", "zE", True, False), ("上下文洞察", "dsh-context", True, False), ("代码评审", "forge-review", True, False), ("免费搜索", "dsh-free-search", False, True), ("更多", "zE", True, True)]
    for i, (label, owner, shown, fixed) in enumerate(rows):
        yy = 160 + i * 72
        if i == 3:
            d.line((44, yy - 8, 536, yy - 8), fill=BLUE, width=3)
            d.polygon([(44, yy - 8), (56, yy - 14), (56, yy - 2)], fill=BLUE)
        rounded(d, (44, yy, 536, yy + 58), 9, fill="#171c23" if shown else "#12161b", outline=LINE)
        for dx in (0, 5):
            for dy in (0, 7, 14):
                d.ellipse((58 + dx, yy + 20 + dy, 61 + dx, yy + 23 + dy), fill=TEXT_3)
        text(d, (80, yy + 10), label, 15, TEXT if shown else TEXT_3)
        text(d, (80, yy + 34), owner, 11, TEXT_3)
        if fixed:
            rounded(d, (496, yy + 22, 512, yy + 36), 3, outline=TEXT_3, width=2)
            d.arc((496, yy + 14, 512, yy + 30), 200, 340, fill=TEXT_3, width=2)
        else:
            rounded(d, (498, yy + 18, 518, yy + 38), 5, fill="#235fca" if shown else "#151a21", outline=LINE_2)
            if shown:
                d.line((502, yy + 28, 506, yy + 32), fill=WHITE, width=2)
                d.line((506, yy + 32, 514, yy + 23), fill=WHITE, width=2)
        if not shown:
            badge(d, (410, yy + 18), "已隐藏", TEXT_3, 10)
    rounded(d, (44, 690, 536, 826), 10, fill="#12161b", outline=LINE_2)
    text(d, (60, 704), "已隐藏（2）", 13, TEXT_2, True)
    text(d, (60, 730), "免费搜索 · 旧版统计", 12, TEXT_3)
    text(d, (60, 754), "点击恢复，或「全部恢复」", 11, TEXT_3)
    rounded(d, (60, 782, 150, 812), 8, fill="#1d232c", outline=LINE)
    text(d, (76, 789), "全部恢复", 12, TEXT_2)
    rounded(d, (44, 846, 536, 888), 9, fill="#13251d", outline="#245c42")
    text(d, (60, 856), "● 已保存 · 可撤销（Ctrl+Z）", 12, "#7ee2b0")
    cards = [("1", "拖拽手柄", "6 点手柄只在编辑态出现；长按 260ms 才开始拖动，避免误触。", BLUE), ("2", "显隐复选框", "取消勾选只写 display:none + inert，不注销插件注册；恢复即时生效。", ORANGE), ("3", "固定锚点", "品牌、Settings、当前 tab 等锚点灰显并上锁，不能拖动、不能隐藏。", PINK), ("4", "隐藏抽屉", "隐藏项进入区域底部抽屉；插件卸载后进入 orphans，二次确认才清理。", PURPLE), ("5", "保存与撤销", "拖完即保存，顶部显示状态；30 步撤销，刷新后布局仍在。", GREEN)]
    for i, (num, title, body, color) in enumerate(cards):
        yy = 100 + i * 150
        rounded(d, (620, yy, 1450, yy + 128), 12, fill="#141920", outline=LINE)
        d.ellipse((644, yy + 26, 680, yy + 62), fill=rgba(color, 40), outline=color)
        text(d, (662, yy + 44), num, 16, color, True, "mm")
        text(d, (700, yy + 22), title, 18, TEXT, True)
        text(d, (700, yy + 56), body, 13, TEXT_2)
    save(img, "edit-mode.png")


def render_architecture():
    W, H = 1600, 980
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img, "RGBA")
    window_chrome(img, "dsh-omni-layout · 运行时架构")
    text(d, (60, 82), "发现层", 18, TEXT, True)
    text(d, (610, 82), "区域注册表与适配器", 18, TEXT, True)
    text(d, (1160, 82), "宿主与提案", 18, TEXT, True)
    disc = [("声明属性", "data-dsh-layout-key / order / hidden", BLUE), ("槽位注册表", "ctx.slots.entriesOfSlot()", GREEN), ("右栏服务", "ctx.betterSidebar.getTabs()", PINK), ("DOM 推断", "data-slot / role=tab / stable selector", ORANGE), ("人工登记", "用户确认后写入 registry", PURPLE)]
    for i, (t, s, c) in enumerate(disc):
        yy = 120 + i * 146
        rounded(d, (50, yy, 470, yy + 112), 12, fill="#141920", outline=LINE)
        d.rectangle((50, yy, 58, yy + 112), fill=c)
        text(d, (78, yy + 18), t, 16, TEXT, True)
        text(d, (78, yy + 48), s, 12, TEXT_2)
        text(d, (78, yy + 74), f"优先级 {i + 1}", 11, c, True)
        if i < len(disc) - 1:
            line_arrow(d, (260, yy + 112), (260, yy + 146), LINE_2)
    rounded(d, (600, 120, 1080, 380), 14, fill="#151a21", outline=LINE_2)
    text(d, (620, 136), "RegionRegistry", 18, TEXT, True)
    adapter_rows = [("sidebar.top", "SidebarTopAdapter", BLUE), ("sidebar.footer", "SidebarFooterAdapter", ORANGE), ("rightbar", "RightbarAdapter", PINK), ("conversation.header", "HeaderAdapter", GREEN), ("conversation.viewtabs", "ViewTabsAdapter", PURPLE)]
    for i, (region, cls, color) in enumerate(adapter_rows):
        yy = 176 + i * 36
        d.ellipse((622, yy + 5, 632, yy + 15), fill=color)
        text(d, (642, yy), region, 12, TEXT)
        text(d, (820, yy), cls, 11, TEXT_3)
    rounded(d, (600, 420, 1080, 620), 14, fill="#141920", outline=LINE)
    text(d, (620, 436), "RegionAdapter 契约", 16, TEXT, True)
    for i, s in enumerate(["discover() → RegionItem[]", "apply(order, hidden) → void", "snapshot() / restore()", "diagnose() → RegionDiagnostic"]):
        text(d, (620, 470 + i * 32), s, 13, TEXT_2)
    rounded(d, (600, 660, 1080, 800), 14, fill="#151a21", outline=LINE_2)
    text(d, (620, 676), "LayoutStore", 16, TEXT, True)
    for i, s in enumerate(["dsh.layout/v1 · revision · scope", "预设 / 导入导出 / 备份", "localStorage → host storage"]):
        text(d, (620, 708 + i * 26), s, 12, TEXT_2)
    rounded(d, (600, 830, 1080, 920), 14, fill="#151a21", outline=LINE_2)
    text(d, (620, 846), "Edit UI", 16, TEXT, True)
    text(d, (620, 878), "面板 · 就地编辑 · 诊断 · 快捷键", 12, TEXT_2)
    line_arrow(d, (840, 380), (840, 420), LINE_2)
    line_arrow(d, (840, 620), (840, 660), LINE_2)
    line_arrow(d, (840, 800), (840, 830), LINE_2)
    rounded(d, (1160, 120, 1540, 340), 14, fill="#151a21", outline=LINE_2)
    text(d, (1180, 136), "宿主 DOM / React", 17, TEXT, True)
    for i, s in enumerate(["Sidebar · Header · Rightbar", "conversation.view registry", "Slots provider / layout service", "MutationObserver 只重放，不重排"]):
        text(d, (1180, 176 + i * 34), s, 12, TEXT_2)
    rounded(d, (1160, 400, 1540, 700), 14, fill="#151a21", outline=LINE_2)
    text(d, (1180, 416), "上游提案助手", 17, TEXT, True)
    for i, (n, s) in enumerate([("1", "检测不符合 §50 的组件"), ("2", "生成 issue.md + preview"), ("3", "用户明确同意"), ("4", "gh issue create / PR"), ("5", "记录审计日志")]):
        yy = 456 + i * 44
        d.ellipse((1180, yy, 1206, yy + 26), fill=rgba(AMBER, 35), outline=AMBER)
        text(d, (1193, yy + 13), n, 11, AMBER, True, "mm")
        text(d, (1218, yy + 3), s, 12, TEXT_2)
    line_arrow(d, (1080, 250), (1160, 250), LINE_2)
    line_arrow(d, (1080, 250), (1080, 500), LINE_2)
    rounded(d, (1160, 740, 1540, 900), 14, fill="#141920", outline=LINE)
    text(d, (1180, 756), "不变量", 15, TEXT, True)
    for i, s in enumerate(["I1 区域边界不可跨越", "I2 不改造宿主容器", "I3 固定锚点不可动", "I4 隐藏不等于卸载", "I5 可逆可诊断"]):
        text(d, (1180, 788 + i * 22), s, 12, TEXT_2)
    save(img, "runtime-architecture.png")


if __name__ == "__main__":
    render_overview()
    render_extended()
    render_edit_mode()
    render_architecture()
