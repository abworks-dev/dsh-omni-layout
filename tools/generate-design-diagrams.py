#!/usr/bin/env python3
"""Generate the example UI renders used by docs/design/dsh-omni-layout.md.

The renders intentionally use neutral sample content. They are schematic:
they show where a region begins and ends, not a pixel-perfect screenshot.
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "design" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#0b0d10"
WINDOW = "#111419"
SIDEBAR = "#14171c"
RIGHTBAR = "#12161a"
PANEL = "#171b22"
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

W, H = 1680, 1240
TOPBAR = 44
CONTENT_TOP = 70
BOTTOM = 1200
SIDEBAR_W = 300
RIGHT_X = 1200


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REGULAR, size)


def rgba(hex_color: str, alpha: int):
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def rounded(draw, box, radius=12, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(draw, xy, s, size=16, color=TEXT, bold=False, anchor="la"):
    draw.text(xy, s, font=font(size, bold), fill=color, anchor=anchor)


def text_len(draw, s, size=16, bold=False):
    return draw.textlength(s, font=font(size, bold))


def pill(draw, xy, s, size=11, fg=TEXT_2, bg="#1b2028", outline=LINE):
    x, y = xy
    tw = text_len(draw, s, size, True)
    rounded(draw, (x, y, x + tw + 16, y + size + 10), 8, fill=bg, outline=outline)
    text(draw, (x + 8, y + 4), s, size, fg, True)


def dashed_rect(draw, box, color, width=2, dash=10, gap=7):
    x1, y1, x2, y2 = box
    for x in range(x1, x2, dash + gap):
        draw.line((x, y1, min(x + dash, x2), y1), fill=color, width=width)
        draw.line((x, y2, min(x + dash, x2), y2), fill=color, width=width)
    for y in range(y1, y2, dash + gap):
        draw.line((x1, y, x1, min(y + dash, y2)), fill=color, width=width)
        draw.line((x2, y, x2, min(y + dash, y2)), fill=color, width=width)


def corner_ticks(draw, box, color, length=12, width=3):
    x1, y1, x2, y2 = box
    for cx, cy, dx, dy in ((x1, y1, 1, 1), (x2, y1, -1, 1), (x1, y2, 1, -1), (x2, y2, -1, -1)):
        draw.line((cx, cy, cx + dx * length, cy), fill=color, width=width)
        draw.line((cx, cy, cx, cy + dy * length), fill=color, width=width)


def region_box(draw, box, label, color, label_pos="above", alpha=13):
    """A precise dashed region with the name placed outside the border."""
    x1, y1, x2, y2 = box
    rounded(draw, box, 8, fill=rgba(color, alpha))
    dashed_rect(draw, box, color, 2, 9, 6)
    corner_ticks(draw, box, color, 12, 3)
    tw = text_len(draw, label, 12, True)
    pw, ph = tw + 18, 21
    if label_pos == "above":
        lx, ly = x1, y1 - ph - 3
    elif label_pos == "below":
        lx, ly = x1, y2 + 4
    elif label_pos == "right":
        lx, ly = x2 + 8, y1
    elif label_pos == "left":
        lx, ly = x1 - pw - 8, y1
    else:
        lx, ly = x1, y1 - ph - 3
    # keep the tag inside the canvas
    lx = max(4, min(lx, W - pw - 4))
    ly = max(4, min(ly, H - ph - 4))
    rounded(draw, (lx, ly, lx + pw, ly + ph), 7, fill="#0d1015", outline=color, width=1)
    text(draw, (lx + 9, ly + 4), label, 12, color, True)


def icon_square(draw, box, glyph, size=15, color=TEXT_2, fill="#1d232c"):
    rounded(draw, box, 7, fill=fill, outline=LINE)
    x1, y1, x2, y2 = box
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    if glyph in ("menu", "≡"):
        for dy in (-5, 0, 5):
            draw.line((cx - 8, cy + dy, cx + 8, cy + dy), fill=color, width=2)
    elif glyph in ("panel", "▣"):
        draw.rectangle((cx - 8, cy - 7, cx + 8, cy + 7), outline=color, width=2)
        draw.line((cx + 1, cy - 7, cx + 1, cy + 7), fill=color, width=2)
    elif glyph in ("download", "⤓"):
        draw.line((cx, cy - 8, cx, cy + 4), fill=color, width=2)
        draw.line((cx - 4, cy, cx, cy + 4), fill=color, width=2)
        draw.line((cx + 4, cy, cx, cy + 4), fill=color, width=2)
        draw.line((cx - 7, cy + 8, cx + 7, cy + 8), fill=color, width=2)
    elif glyph in ("more", "…"):
        for dx in (-6, 0, 6):
            draw.ellipse((cx + dx - 1.5, cy - 1.5, cx + dx + 1.5, cy + 1.5), fill=color)
    elif glyph in ("rightbar", "◫"):
        draw.rectangle((cx - 9, cy - 7, cx + 9, cy + 7), outline=color, width=2)
        draw.line((cx + 1, cy - 7, cx + 1, cy + 7), fill=color, width=2)
    elif glyph == "plus":
        draw.line((cx - 7, cy, cx + 7, cy), fill=color, width=2)
        draw.line((cx, cy - 7, cx, cy + 7), fill=color, width=2)
    elif glyph == "search":
        draw.ellipse((cx - 7, cy - 8, cx + 3, cy + 2), outline=color, width=2)
        draw.line((cx + 2, cy + 1, cx + 8, cy + 7), fill=color, width=2)
    elif glyph == "folder":
        draw.rounded_rectangle((cx - 9, cy - 5, cx + 9, cy + 7), 2, outline=color, width=2)
        draw.line((cx - 9, cy - 2, cx + 9, cy - 2), fill=color, width=1)
    elif glyph == "gear":
        draw.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), outline=color, width=2)
        draw.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), outline=color, width=1)
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            draw.line((cx + 6 * math.cos(a), cy + 6 * math.sin(a), cx + 9 * math.cos(a), cy + 9 * math.sin(a)), fill=color, width=2)
    elif glyph == "help":
        draw.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), outline=color, width=2)
        text(draw, (cx, cy - 1), "?", 12, color, True, "mm")
    elif glyph == "arrow":
        draw.line((cx - 7, cy, cx + 7, cy), fill=color, width=2)
        draw.line((cx + 2, cy - 5, cx + 7, cy), fill=color, width=2)
        draw.line((cx + 2, cy + 5, cx + 7, cy), fill=color, width=2)
    elif glyph == "dot":
        draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=color)
    else:
        draw.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), outline=color, width=2)


def topbar(img, title):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 0, img.width, TOPBAR), fill="#0e1115")
    d.line((0, TOPBAR, img.width, TOPBAR), fill=LINE, width=1)
    d.ellipse((16, 15, 28, 27), fill=BLUE)
    text(d, (38, 13), title, 14, TEXT_2)
    for i, glyph in enumerate(["—", "□", "×"]):
        x = img.width - 92 + i * 30
        text(d, (x, 11), glyph, 16, TEXT_3, False)


def sidebar_top(d):
    x, w = 0, SIDEBAR_W
    d.rectangle((x, CONTENT_TOP, x + w, BOTTOM), fill=SIDEBAR)
    # brand: white line mark on the dark sidebar, next to the wordmark
    d.arc((18, 84, 40, 104), 200, 340, fill="#e6edf7", width=2)
    d.arc((22, 88, 36, 102), 20, 160, fill="#e6edf7", width=1)
    text(d, (48, 81), "deepseek", 18, TEXT, True)
    pill(d, (148, 84), "HARNESS", 9, TEXT_2, "#1a1f27")
    icon_square(d, (262, 82, 286, 106), "menu", 13, TEXT_3, "#171b22")
    # new session
    rounded(d, (16, 116, 284, 156), 10, fill="#232833", outline="#2b303a")
    text(d, (32, 127), "＋", 16, TEXT_2)
    text(d, (56, 127), "新会话", 15, TEXT, True)
    # compact rows
    for i, label in enumerate(["搜索", "更多"]):
        y = 174 + i * 30
        icon_square(d, (20, y - 2, 40, y + 18), "search" if i == 0 else "more", 11, TEXT_3, "#171b22")
        text(d, (48, y), label, 13, TEXT_2)
    d.line((16, 232, 284, 232), fill=LINE, width=1)
    text(d, (20, 246), "工作区", 11, TEXT_3, True)
    icon_square(d, (260, 244, 280, 264), "plus", 10, TEXT_3, "#171b22")
    # workspace card
    rounded(d, (12, 270, 288, 312), 9, fill="#1a1f27", outline=LINE)
    icon_square(d, (24, 280, 44, 300), "folder", 11, BLUE, "#1d2430")
    text(d, (54, 280), "示例工作区", 13, TEXT, True)
    text(d, (54, 296), "3 个会话", 10, TEXT_3)
    # sessions
    for i, (label, active) in enumerate([("示例会话 A", True), ("示例会话 B", False)]):
        y = 322 + i * 34
        if active:
            rounded(d, (12, y, 288, y + 30), 8, fill="#202632")
        d.ellipse((24, y + 11, 30, y + 17), fill=BLUE if active else TEXT_3)
        text(d, (42, y + 6), label, 12, TEXT if active else TEXT_2)
    d.line((16, 392, 284, 392), fill=LINE, width=1)
    text(d, (20, 406), "插件入口", 11, TEXT_3, True)
    rows = ["插件 A", "插件 B", "工作流", "数据面板", "代码审查", "搜索"]
    for i, label in enumerate(rows):
        y = 430 + i * 35
        if i == 0:
            rounded(d, (12, y - 4, 288, y + 27), 8, fill="#1e242e")
        icon_square(d, (22, y, 40, y + 18), "dot" if i > 1 else "panel", 10, BLUE if i == 0 else TEXT_3, "#1a1f27")
        text(d, (50, y + 1), label, 12, TEXT if i == 0 else TEXT_2)
        for dx in (-6, 0, 6):
            d.ellipse((260 + dx, y + 8, 263 + dx, y + 11), fill=TEXT_3)
    y = 646
    icon_square(d, (22, y, 40, y + 18), "more", 10, TEXT_3, "#171b22")
    text(d, (50, y + 1), "更多", 12, TEXT_3)


def sidebar_footer(d):
    d.rectangle((0, 1092, SIDEBAR_W, BOTTOM), fill=SIDEBAR)
    # footer actions (generic seats)
    for i, glyph in enumerate(["panel", "download", "rightbar"]):
        icon_square(d, (18 + i * 34, 1100, 46 + i * 34, 1128), glyph, 11, TEXT_3, "#1a1f27")
    # account seat, bottom-left: a single avatar with a presence dot, as in DSH
    d.ellipse((18, 1140, 54, 1176), fill="#3b4657")
    text(d, (36, 1158), "U", 13, WHITE, True, "mm")
    d.ellipse((46, 1168, 54, 1176), fill=GREEN)
    icon_square(d, (232, 1144, 258, 1170), "gear", 11, TEXT_3, "#1a1f27")
    icon_square(d, (264, 1144, 290, 1170), "help", 11, TEXT_3, "#1a1f27")


def main_header(d):
    d.rectangle((SIDEBAR_W, CONTENT_TOP, RIGHT_X, 150), fill=BG)
    text(d, (324, 82), "示例会话标题", 18, TEXT, True)
    icon_square(d, (488, 82, 510, 104), "dot", 11, TEXT_3, "#171b22")
    pill(d, (520, 82), "标准模式", 11, TEXT_2, "#1b2028")
    pill(d, (604, 82), "用量详情", 11, TEXT_2, "#1b2028")
    icon_square(d, (700, 82, 724, 106), "panel", 11, TEXT_3, "#171b22")
    # session header utilities, right aligned
    for i, glyph in enumerate(["menu", "panel", "download", "more", "rightbar"]):
        bx = 978 + i * 42
        icon_square(d, (bx, 82, bx + 28, 110), glyph, 11, TEXT_2 if i < 4 else WHITE, "#262d38" if i == 4 else "#1a1f27")


def view_tabs(d):
    d.rectangle((SIDEBAR_W, 150, RIGHT_X, 202), fill=BG)
    tabs = ["对话", "概览", "文件", "活动", "更多"]
    x = 324
    for i, label in enumerate(tabs):
        tw = text_len(d, label, 14, i == 0)
        text(d, (x, 166), label, 14, TEXT if i == 0 else TEXT_2, i == 0)
        if i == 0:
            d.line((x, 190, x + tw, 190), fill=BLUE, width=3)
        x += tw + 32
    icon_square(d, (1140, 162, 1162, 184), "plus", 10, TEXT_3, "#171b22")


def chat(d):
    # user bubble
    rounded(d, (744, 238, 1160, 314), 14, fill="#1c2b44", outline="#284066")
    text(d, (764, 252), "这是一条示例消息，用于展示用户气泡的位置与宽度。", 12, TEXT)
    text(d, (764, 276), "所有内容均为示例，不包含真实会话数据。", 11, "#a9c1e8")
    # assistant answer
    d.ellipse((330, 344, 360, 374), fill="#235fca")
    text(d, (345, 359), "AI", 10, WHITE, True, "mm")
    text(d, (372, 344), "助手", 12, TEXT, True)
    text(d, (412, 345), "刚刚", 10, TEXT_3)
    text(d, (372, 374), "这是一段示例回复内容，用于展示消息正文与操作行的排版。", 12, TEXT_2)
    for i, ww in enumerate([540, 500, 560, 470, 430]):
        d.rounded_rectangle((372, 404 + i * 24, 372 + ww, 411 + i * 24), 3, fill="#252c37")
    for i, (glyph, label) in enumerate([("panel", "复制"), ("arrow", "引用"), ("dot", "重试"), ("more", "更多")]):
        bx = 372 + i * 92
        icon_square(d, (bx, 538, bx + 24, 562), glyph, 10, TEXT_3, "#171b22")
        text(d, (bx + 30, 543), label, 10, TEXT_3)
    # second pair
    rounded(d, (744, 628, 1160, 690), 14, fill="#1c2b44", outline="#284066")
    text(d, (764, 646), "第二条示例消息。", 12, TEXT)
    d.ellipse((330, 736, 360, 766), fill="#235fca")
    text(d, (345, 751), "AI", 10, WHITE, True, "mm")
    for i, ww in enumerate([560, 520, 480, 390]):
        d.rounded_rectangle((372, 742 + i * 24, 372 + ww, 749 + i * 24), 3, fill="#252c37")


def composer(d):
    rounded(d, (336, 1058, 1164, 1170), 18, fill="#171a20", outline="#2e333c")
    text(d, (360, 1082), "给 DeepSeek 发消息…", 14, TEXT_3)
    for i, glyph in enumerate(["plus", "panel", "download", "dot"]):
        icon_square(d, (360 + i * 38, 1118, 386 + i * 38, 1144), glyph, 11, TEXT_3, "#1d232c")
    pill(d, (930, 1120), "标准模式", 10, TEXT_2, "#1b2028")
    d.ellipse((1110, 1112, 1148, 1150), fill=BLUE)
    text(d, (1129, 1130), "↑", 16, WHITE, True, "mm")


def rightbar(d):
    d.rectangle((RIGHT_X, CONTENT_TOP, W, BOTTOM), fill=RIGHTBAR)
    d.line((RIGHT_X, CONTENT_TOP, RIGHT_X, BOTTOM), fill=LINE, width=1)
    tabs = ["文件", "变更", "任务", "对话"]
    x = RIGHT_X + 22
    for i, label in enumerate(tabs):
        tw = text_len(d, label, 12, i == 0)
        text(d, (x, 82), label, 12, TEXT if i == 0 else TEXT_2, i == 0)
        if i == 0:
            d.line((x, 104, x + tw, 104), fill=BLUE, width=2)
        x += tw + 28
    icon_square(d, (1604, 78, 1624, 98), "plus", 9, TEXT_3, "#171b22")
    icon_square(d, (1636, 78, 1656, 98), "more", 9, TEXT_3, "#171b22")
    d.line((RIGHT_X + 16, 116, W - 16, 116), fill=LINE, width=1)
    text(d, (RIGHT_X + 24, 132), "示例项目", 12, TEXT, True)
    rows = [("folder", "src", 0), ("dot", "components", 1), ("dot", "App.tsx", 2), ("dot", "Panel.tsx", 2), ("dot", "index.ts", 1), ("dot", "README.md", 0), ("dot", "package.json", 0)]
    for i, (glyph, label, indent) in enumerate(rows):
        y = 164 + i * 31
        if indent:
            d.line((RIGHT_X + 38, y + 3, RIGHT_X + 38, y + 18), fill=LINE, width=1)
        icon_square(d, (RIGHT_X + 24 + indent * 16, y, RIGHT_X + 42 + indent * 16, y + 18), glyph, 9, TEXT_3, "#171b22")
        text(d, (RIGHT_X + 50 + indent * 16, y + 1), label, 11, TEXT_2)
    # preview card
    rounded(d, (RIGHT_X + 16, 410, W - 16, 760), 10, fill="#151a21", outline=LINE)
    text(d, (RIGHT_X + 30, 426), "预览", 11, TEXT_3, True)
    text(d, (RIGHT_X + 30, 448), "App.tsx", 12, TEXT)
    for i, ww in enumerate([300, 260, 330, 220, 300, 250, 340, 210, 300, 270, 320, 240, 290]):
        d.rounded_rectangle((RIGHT_X + 30, 480 + i * 20, RIGHT_X + 30 + ww, 486 + i * 20), 3, fill="#2b3340")
    rounded(d, (RIGHT_X + 16, 782, W - 16, 980), 10, fill="#151a21", outline=LINE)
    text(d, (RIGHT_X + 30, 798), "关联面板", 11, TEXT_3, True)
    for i, label in enumerate(["示例信息 A", "示例信息 B", "示例信息 C"]):
        text(d, (RIGHT_X + 30, 830 + i * 34), "•", 12, BLUE)
        text(d, (RIGHT_X + 48, 828 + i * 34), label, 11, TEXT_2)


def draw_base_window():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img, "RGBA")
    topbar(img, "DeepSeek Harness")
    d.rectangle((0, CONTENT_TOP, SIDEBAR_W, BOTTOM), fill=SIDEBAR)
    d.rectangle((SIDEBAR_W, CONTENT_TOP, RIGHT_X, BOTTOM), fill=BG)
    d.rectangle((RIGHT_X, CONTENT_TOP, W, BOTTOM), fill=RIGHTBAR)
    d.line((SIDEBAR_W, CONTENT_TOP, SIDEBAR_W, BOTTOM), fill=LINE, width=1)
    d.line((RIGHT_X, CONTENT_TOP, RIGHT_X, BOTTOM), fill=LINE, width=1)
    sidebar_top(d)
    sidebar_footer(d)
    main_header(d)
    view_tabs(d)
    chat(d)
    composer(d)
    rightbar(d)
    text(d, (16, 1210), "示意图：会话、插件、文件与用户均为示例内容；虚线框只表示区域边界。", 10, TEXT_3)
    return img


def save(img, name):
    path = OUT / name
    img.save(path, "PNG", optimize=True)
    print(f"wrote {path} ({path.stat().st_size} bytes)")


def render_overview():
    img = draw_base_window()
    d = ImageDraw.Draw(img, "RGBA")
    region_box(d, (8, 70, 292, 664), "sidebar.top", BLUE, "above")
    region_box(d, (8, 1092, 292, 1192), "sidebar.footer", ORANGE, "above")
    region_box(d, (308, 70, 1192, 142), "conversation.header", GREEN, "above")
    region_box(d, (308, 150, 1192, 202), "conversation.viewtabs", PURPLE, "below")
    region_box(d, (1208, 70, 1672, 1192), "rightbar", PINK, "above")
    save(img, "regions-overview.png")


def render_extended():
    img = draw_base_window()
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle((0, CONTENT_TOP, W, BOTTOM), 0, fill=(5, 7, 10, 55))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")

    # P1/P2 session panel: the host "环境" card opened from the session header
    card = (900, 118, 1188, 310)
    rounded(d, card, 12, fill="#11161d", outline="#2f3743")
    text(d, (916, 132), "环境", 13, TEXT, True)
    icon_square(d, (916, 163, 934, 181), "folder", 10, TEXT_3, "#171b22")
    text(d, (942, 161), "示例项目 · E:\\Workspace\\Demo", 10, TEXT_2)
    icon_square(d, (916, 199, 934, 217), "arrow", 10, TEXT_3, "#171b22")
    text(d, (942, 197), "main", 10, TEXT)
    text(d, (1100, 197), "项目目录", 10, TEXT_3)
    icon_square(d, (916, 235, 934, 253), "panel", 10, TEXT_3, "#171b22")
    text(d, (942, 233), "本地变更 · 1 个文件", 10, TEXT_2)
    text(d, (1090, 233), "+14  −5", 10, GREEN)
    region_box(d, (894, 112, 1192, 316), "conversation.session-panel「环境」· P1/P2", AMBER, "below", 6)

    # P1 composer
    region_box(d, (330, 1054, 1170, 1176), "conversation.composer · P1", AMBER, "above", 10)
    # P1 message actions
    region_box(d, (360, 528, 700, 574), "conversation.message-actions · P1", AMBER, "above", 10)
    # P2/P3 sidebar workspaces: only row-level actions are candidates; list itself is fixed
    region_box(d, (8, 240, 292, 366), "sidebar.workspaces 行内动作 · P2/P3", AMBER, "below", 8)
    # P3 shell.bottom
    region_box(d, (0, 1180, W, 1198), "shell.bottom · P3", AMBER, "above", 6)
    # P3 conversation.hero.options (ghost new-session card)
    rounded(d, (640, 760, 1160, 930), 14, fill="#121820", outline=LINE_2)
    text(d, (664, 780), "新会话（示例）", 14, TEXT, True)
    text(d, (664, 806), "这里展示 New Session 页面的选项行。", 10, TEXT_3)
    for i, label in enumerate(["示例选项 A", "示例选项 B", "示例选项 C"]):
        pill(d, (664 + i * 132, 840), label, 10, TEXT_2, "#1b2028")
    region_box(d, (656, 832, 1080, 866), "conversation.hero.options · P3", AMBER, "below", 6)
    save(img, "regions-extended.png")


def render_edit_mode():
    cw, ch = 1500, 980
    img = Image.new("RGB", (cw, ch), BG)
    d = ImageDraw.Draw(img, "RGBA")
    topbar(img, "dsh-omni-layout · 编辑模式示意（示例内容）")
    rounded(d, (24, 66, 600, 930), 14, fill=WINDOW, outline=LINE)
    text(d, (44, 84), "sidebar.top · 编辑模式", 18, TEXT, True)
    pill(d, (44, 116), "正在编辑", 10, BLUE, "#18243a", "#245a98")
    rows = [("插件 A", "示例来源", True, False), ("插件 B", "示例来源", True, False), ("工作流", "示例来源", True, False), ("数据面板", "示例来源", True, False), ("代码审查", "示例来源", True, False), ("搜索", "示例来源", False, True), ("更多", "宿主", True, True)]
    for i, (label, owner, shown, fixed) in enumerate(rows):
        yy = 158 + i * 86
        if i == 4:
            d.line((44, yy - 8, 576, yy - 8), fill=BLUE, width=3)
            d.polygon([(44, yy - 8), (56, yy - 14), (56, yy - 2)], fill=BLUE)
        rounded(d, (44, yy, 576, yy + 68), 10, fill="#171c23" if shown else "#12161b", outline=LINE)
        for dx in (0, 5):
            for dy in (0, 9, 18):
                d.ellipse((58 + dx, yy + 22 + dy, 61 + dx, yy + 25 + dy), fill=TEXT_3)
        text(d, (82, yy + 12), label, 15, TEXT if shown else TEXT_3)
        text(d, (82, yy + 40), owner, 10, TEXT_3)
        if fixed:
            rounded(d, (528, yy + 24, 546, yy + 40), 3, outline=TEXT_3, width=2)
            d.arc((528, yy + 16, 546, yy + 34), 200, 340, fill=TEXT_3, width=2)
        else:
            rounded(d, (530, yy + 20, 552, yy + 42), 5, fill="#235fca" if shown else "#151a21", outline=LINE_2)
            if shown:
                d.line((535, yy + 31, 539, yy + 35), fill=WHITE, width=2)
                d.line((539, yy + 35, 547, yy + 25), fill=WHITE, width=2)
        if not shown:
            pill(d, (430, yy + 22), "已隐藏", 9, TEXT_3, "#1b2028")
    rounded(d, (44, 770, 576, 856), 10, fill="#12161b", outline=LINE_2)
    text(d, (60, 786), "已隐藏（1）", 12, TEXT_2, True)
    text(d, (60, 812), "搜索 · 插件卸载后保留为 orphan", 10, TEXT_3)
    rounded(d, (60, 826, 146, 850), 6, fill="#1d232c", outline=LINE)
    text(d, (74, 831), "全部恢复", 10, TEXT_2)
    rounded(d, (44, 874, 576, 916), 9, fill="#13251d", outline="#245c42")
    text(d, (60, 886), "● 已保存 · 可撤销（Ctrl+Z）", 11, "#7ee2b0")
    cards = [
        ("1", "拖拽手柄", "6 点手柄只在编辑态出现；长按 260ms 才开始拖动，避免误触。", BLUE),
        ("2", "显隐复选框", "取消勾选只写 display:none + inert，不注销插件注册；恢复即时生效。", ORANGE),
        ("3", "固定锚点", "品牌、工作区列表、设置、当前 tab 等锚点灰显并上锁，不能拖动、不能隐藏。", PINK),
        ("4", "隐藏抽屉", "隐藏项进入区域底部抽屉；插件卸载后进入 orphans，二次确认才清理。", PURPLE),
        ("5", "保存与撤销", "拖完即保存，顶部显示状态；30 步撤销，刷新后布局仍在。", GREEN),
    ]
    for i, (num, title, body, color) in enumerate(cards):
        yy = 90 + i * 166
        rounded(d, (650, yy, 1460, yy + 140), 12, fill="#141920", outline=LINE)
        d.ellipse((674, yy + 28, 712, yy + 66), fill=rgba(color, 40), outline=color)
        text(d, (693, yy + 47), num, 16, color, True, "mm")
        text(d, (730, yy + 24), title, 18, TEXT, True)
        text(d, (730, yy + 60), body, 12, TEXT_2)
    save(img, "edit-mode.png")


def render_architecture():
    w, h = 1600, 980
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img, "RGBA")
    topbar(img, "dsh-omni-layout · 运行时架构")
    text(d, (60, 82), "发现层", 18, TEXT, True)
    text(d, (610, 82), "区域注册表与适配器", 18, TEXT, True)
    text(d, (1160, 82), "宿主与提案", 18, TEXT, True)
    disc = [
        ("声明属性", "data-dsh-layout-key / order / hidden", BLUE),
        ("槽位注册表", "ctx.slots.entriesOfSlot()", GREEN),
        ("右栏服务", "ctx.betterSidebar.getTabs()", PINK),
        ("DOM 推断", "data-slot / role=tab / stable selector", ORANGE),
        ("人工登记", "用户确认后写入 registry", PURPLE),
    ]
    for i, (t, s, c) in enumerate(disc):
        yy = 120 + i * 146
        rounded(d, (50, yy, 470, yy + 112), 12, fill="#141920", outline=LINE)
        d.rectangle((50, yy, 58, yy + 112), fill=c)
        text(d, (78, yy + 18), t, 16, TEXT, True)
        text(d, (78, yy + 48), s, 12, TEXT_2)
        text(d, (78, yy + 74), f"优先级 {i + 1}", 11, c, True)
        if i < len(disc) - 1:
            d.line((260, yy + 112, 260, yy + 146), fill=LINE_2, width=2)
            d.line((252, yy + 138, 260, yy + 146), fill=LINE_2, width=2)
            d.line((268, yy + 138, 260, yy + 146), fill=LINE_2, width=2)
    rounded(d, (600, 120, 1080, 380), 14, fill="#151a21", outline=LINE_2)
    text(d, (620, 136), "RegionRegistry", 18, TEXT, True)
    for i, (region, cls, color) in enumerate([
        ("sidebar.top", "SidebarTopAdapter", BLUE),
        ("sidebar.footer", "SidebarFooterAdapter", ORANGE),
        ("rightbar", "RightbarAdapter", PINK),
        ("conversation.header", "HeaderAdapter", GREEN),
        ("conversation.viewtabs", "ViewTabsAdapter", PURPLE),
    ]):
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
    for y1, y2 in ((380, 420), (620, 660), (800, 830)):
        d.line((840, y1, 840, y2), fill=LINE_2, width=2)
    rounded(d, (1160, 120, 1540, 340), 14, fill="#151a21", outline=LINE_2)
    text(d, (1180, 136), "宿主 DOM / React", 17, TEXT, True)
    for i, s in enumerate(["Sidebar · Header · Rightbar", "conversation.view registry", "Slots provider / layout service", "MutationObserver 只重放，不重排"]):
        text(d, (1180, 176 + i * 34), s, 12, TEXT_2)
    rounded(d, (1160, 400, 1540, 700), 14, fill="#151a21", outline=LINE_2)
    text(d, (1180, 416), "上游提案助手", 17, TEXT, True)
    for i, s in enumerate(["检测不符合 §50 的组件", "生成 issue.md + preview", "用户明确同意", "gh issue create / PR", "记录审计日志"]):
        yy = 456 + i * 44
        d.ellipse((1180, yy, 1206, yy + 26), fill=rgba(AMBER, 35), outline=AMBER)
        text(d, (1193, yy + 13), str(i + 1), 11, AMBER, True, "mm")
        text(d, (1218, yy + 3), s, 12, TEXT_2)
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
