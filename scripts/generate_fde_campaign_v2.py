from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public" / "fde" / "campaign-v2"
BACKGROUND = OUTPUT / "fde-field-system-background-2026-07-16.png"

FONT_PATH = Path("C:/Windows/Fonts/NotoSansSC-VF.ttf")

INK = "#0B1012"
INK_SOFT = "#121A1D"
PAPER = "#F1F1EB"
PAPER_SOFT = "#C9CECA"
MUTED = "#88928F"
TEAL = "#3D9D99"
TEAL_SOFT = "#173B3C"
GOLD = "#C79A4A"
LINE = "#2B3839"

MODULES = [
    ("01", "智能问答", "企业知识库 / 内部培训 / 岗位问答 / 来源与版本"),
    ("02", "智能客服机器人", "产品说明 / 询价报价 / 客户维系 / 人工监控"),
    ("03", "CRM 客情追踪", "客户资源 / 关键人 / 下一动作 / 转化与失单"),
    ("04", "BI 数据看板", "异构接入 / 清洗解析 / 指标口径 / 决策与预警"),
    ("05", "税务流程优化与智能报税", "材料归集 / 规则校验 / 风险提示 / 人工复核"),
    ("06", "智能招投标", "标项匹配 / 文件拆解 / 资料复用 / 风险检查"),
    ("07", "竞争格局与竞品分析", "竞品档案 / 价格追踪 / 渠道动态 / 机会与风险"),
    ("08", "AIGC 推广与 IP 打造", "选题池 / 图文视频 / 数字人 / 多渠道分发"),
    ("09", "团队 Agent 分发与生产", "Agent 目录 / 任务编排 / 生产队列 / 审核发布"),
    ("10", "高净值客户 B2B2C 智能体", "专业知识 / 检索排序 / 工具调用 / 顾问接管"),
]

WEEKS = [
    ("W1", "接入与首版", "驻场 2 至 3 次，接资料、数据和系统。", "首版 / 数据清单 / 问题清单"),
    ("W2", "打磨与评测", "补异常路径，校准权限、规则和人工复核。", "稳定版本 / 评测记录 / 培训记录"),
    ("W3", "跑通与交割", "用真实任务完成端到端验收、文档和交接。", "验收报告 / 文档 / 交割清单"),
]

COMMERCIAL_MODELS = [
    (
        "A",
        "源码一次性交付",
        "有内部研发，需要私有化，长期掌握系统。",
        ["源码与部署材料", "接口与数据结构", "运维与异常手册", "交割培训"],
    ),
    (
        "B",
        "季度模块交付",
        "多模块持续驻场，持续推动真实使用。",
        ["约定模块与非业务 KPI", "季度交付节奏", "3 至 5 次附带功能", "培训与复盘"],
    ),
]


def font(size: int, weight: int = 400) -> ImageFont.FreeTypeFont:
    active = ImageFont.truetype(str(FONT_PATH), size=size)
    try:
        active.set_variation_by_axes([weight])
    except (AttributeError, OSError):
        pass
    return active


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    active_font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    lines: list[str] = []
    current = ""
    for char in text:
        candidate = current + char
        if current and draw.textbbox((0, 0), candidate, font=active_font)[2] > max_width:
            lines.append(current)
            current = char
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    active_font: ImageFont.FreeTypeFont,
    fill: str,
    max_width: int,
    line_gap: int = 10,
) -> int:
    line_height = active_font.getbbox("国")[3] - active_font.getbbox("国")[1]
    for line in wrap_text(draw, text, active_font, max_width):
        draw.text((x, y), line, font=active_font, fill=fill)
        y += line_height + line_gap
    return y


def add_horizontal_fade(image: Image.Image, left_alpha: int, right_alpha: int) -> Image.Image:
    width, height = image.size
    overlay = Image.new("RGBA", image.size, (11, 16, 18, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    for x in range(width):
        ratio = x / max(1, width - 1)
        alpha = int(left_alpha + (right_alpha - left_alpha) * ratio)
        overlay_draw.line((x, 0, x, height), fill=(11, 16, 18, alpha))
    result = image.convert("RGBA")
    result.alpha_composite(overlay)
    return result.convert("RGB")


def add_vertical_fade(image: Image.Image, top_alpha: int, bottom_alpha: int) -> Image.Image:
    width, height = image.size
    overlay = Image.new("RGBA", image.size, (11, 16, 18, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    for y in range(height):
        ratio = y / max(1, height - 1)
        alpha = int(top_alpha + (bottom_alpha - top_alpha) * ratio)
        overlay_draw.line((0, y, width, y), fill=(11, 16, 18, alpha))
    result = image.convert("RGBA")
    result.alpha_composite(overlay)
    return result.convert("RGB")


def add_grain(image: Image.Image, opacity: float = 0.04) -> Image.Image:
    noise = Image.effect_noise(image.size, 16).convert("L")
    noise = ImageEnhance.Contrast(noise).enhance(0.7)
    grain = Image.new("RGB", image.size, PAPER)
    mask = noise.point(lambda value: int(value * opacity))
    return Image.composite(grain, image, mask)


def background(size: tuple[int, int], centering: tuple[float, float]) -> Image.Image:
    source = Image.open(BACKGROUND).convert("RGB")
    return ImageOps.fit(source, size, method=Image.Resampling.LANCZOS, centering=centering)


def draw_brand(draw: ImageDraw.ImageDraw, y: int, width: int) -> None:
    draw.text((72, y), "TONI / ENTERPRISE FDE", font=font(18, 600), fill=GOLD)
    draw.line((72, y + 38, width - 72, y + 38), fill=(61, 157, 153, 125), width=1)


def draw_url(draw: ImageDraw.ImageDraw, y: int, width: int, fill: str = PAPER_SOFT) -> None:
    value = "www.toni.asia/aila"
    active_font = font(18, 500)
    text_width = draw.textbbox((0, 0), value, font=active_font)[2]
    draw.text((width - 72 - text_width, y), value, font=active_font, fill=fill)


def build_key_visual() -> None:
    width, height = 1080, 1350
    canvas = background((width, height), (0.58, 0.5))
    canvas = add_horizontal_fade(canvas, 236, 58)
    canvas = add_vertical_fade(canvas, 42, 120)
    draw = ImageDraw.Draw(canvas)

    draw_brand(draw, 66, width)
    draw.text((72, 148), "企业 FDE", font=font(94, 820), fill=PAPER)
    y = draw_wrapped(
        draw,
        72,
        318,
        "进现场，接数据，改流程",
        font(47, 720),
        PAPER,
        650,
        14,
    )
    draw.text((72, y + 4), "交付生产系统", font=font(55, 820), fill=PAPER)

    facts_y = 1055
    draw.line((72, facts_y - 34, 1008, facts_y - 34), fill=LINE, width=1)
    facts = [("10", "业务模块"), ("03", "交付周"), ("02", "合作方式")]
    for index, (value, label) in enumerate(facts):
        x = 72 + index * 230
        draw.text((x, facts_y), value, font=font(56, 700), fill=GOLD)
        draw.text((x, facts_y + 72), label, font=font(20, 500), fill=PAPER_SOFT)

    draw_url(draw, 1257, width)
    add_grain(canvas).save(
        OUTPUT / "fde-campaign-key-visual-2026-07-16.png",
        optimize=True,
    )


def build_wechat_cover() -> None:
    width, height = 900, 383
    canvas = background((width, height), (0.67, 0.58))
    canvas = add_horizontal_fade(canvas, 242, 42)
    draw = ImageDraw.Draw(canvas)

    draw.text((44, 36), "企业 FDE", font=font(54, 820), fill=PAPER)
    draw.text((44, 132), "进现场，接数据，改流程", font=font(29, 700), fill=PAPER)
    draw.text((44, 184), "交付生产系统", font=font(35, 820), fill=PAPER)
    draw.line((44, 276, 430, 276), fill=TEAL, width=2)
    draw.text((44, 302), "TONI / ENTERPRISE FDE", font=font(15, 600), fill=GOLD)

    add_grain(canvas, 0.03).save(
        OUTPUT / "fde-wechat-cover-2026-07-16.png",
        optimize=True,
    )


def draw_module(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    width: int,
    number: str,
    title: str,
    deliverables: str,
) -> None:
    draw.line((x, y, x + width, y), fill=LINE, width=1)
    draw.text((x, y + 34), number, font=font(20, 650), fill=GOLD)
    title_y = draw_wrapped(draw, x + 74, y + 22, title, font(31, 720), PAPER, width - 74, 7)
    draw_wrapped(
        draw,
        x + 74,
        max(title_y + 24, y + 122),
        deliverables,
        font(18, 430),
        MUTED,
        width - 74,
        7,
    )


def build_modules_poster() -> None:
    width, height = 1080, 3240
    canvas = Image.new("RGB", (width, height), INK)
    hero = background((width, 760), (0.57, 0.45))
    hero = add_horizontal_fade(hero, 238, 72)
    hero = add_vertical_fade(hero, 34, 128)
    canvas.paste(hero, (0, 0))
    draw = ImageDraw.Draw(canvas)

    draw_brand(draw, 62, width)
    draw.text((72, 152), "企业 FDE 十大模块", font=font(66, 820), fill=PAPER)
    draw.text((72, 262), "业务系统从现场进入生产", font=font(32, 650), fill=PAPER_SOFT)

    start_y = 830
    column_width = 438
    row_height = 410
    for index, (number, title, deliverables) in enumerate(MODULES):
        column = index % 2
        row = index // 2
        x = 72 + column * 498
        y = start_y + row * row_height
        draw_module(draw, x, y, column_width, number, title, deliverables)

    foundation_y = 2925
    draw.line((72, foundation_y, width - 72, foundation_y), fill=TEAL, width=2)
    draw.text((72, foundation_y + 34), "统一交付底座", font=font(25, 680), fill=PAPER)
    foundations = ["DATA", "KNOWLEDGE", "AGENT", "HARNESS", "BUSINESS"]
    for index, item in enumerate(foundations):
        draw.text((72 + index * 184, foundation_y + 105), item, font=font(14, 650), fill=GOLD)
    draw_url(draw, 3150, width)

    add_grain(canvas).save(
        OUTPUT / "fde-ten-modules-long-poster-2026-07-16.png",
        optimize=True,
    )


def build_delivery_commercial_poster() -> None:
    width, height = 1080, 2160
    canvas = Image.new("RGB", (width, height), INK)
    hero = background((width, 560), (0.62, 0.48))
    hero = add_horizontal_fade(hero, 236, 64)
    hero = add_vertical_fade(hero, 28, 120)
    canvas.paste(hero, (0, 0))
    draw = ImageDraw.Draw(canvas)

    draw_brand(draw, 58, width)
    draw.text((72, 158), "三周跑通约定范围", font=font(62, 820), fill=PAPER)
    draw.text((72, 264), "接入 / 评测 / 验收 / 交割", font=font(28, 620), fill=PAPER_SOFT)

    timeline_y = 650
    for index, (week, title, work, output) in enumerate(WEEKS):
        y = timeline_y + index * 260
        draw.line((72, y, width - 72, y), fill=LINE, width=1)
        draw.text((72, y + 34), week, font=font(48, 760), fill=GOLD)
        draw.text((220, y + 36), title, font=font(32, 720), fill=PAPER)
        draw_wrapped(draw, 220, y + 102, work, font(20, 450), PAPER_SOFT, 750, 8)
        draw.text((220, y + 175), output, font=font(17, 600), fill=TEAL)

    commercial_y = 1455
    draw.line((72, commercial_y, width - 72, commercial_y), fill=TEAL, width=2)
    draw.text((72, commercial_y + 40), "两种合作方式", font=font(39, 760), fill=PAPER)

    for index, (code, title, fit, points) in enumerate(COMMERCIAL_MODELS):
        x = 72 + index * 484
        y = commercial_y + 145
        panel = (x, y, x + 440, y + 430)
        draw.rounded_rectangle(panel, radius=10, fill=INK_SOFT, outline=LINE, width=2)
        draw.text((x + 28, y + 24), code, font=font(24, 700), fill=GOLD)
        draw_wrapped(draw, x + 28, y + 78, title, font(31, 760), PAPER, 380, 7)
        draw_wrapped(draw, x + 28, y + 160, fit, font(18, 430), MUTED, 380, 7)
        point_y = y + 254
        for point in points:
            draw.ellipse((x + 30, point_y + 9, x + 36, point_y + 15), fill=TEAL)
            draw.text((x + 52, point_y), point, font=font(17, 520), fill=PAPER_SOFT)
            point_y += 38

    draw.text((72, 2070), "非业务 KPI 验收 / 高风险动作人工复核", font=font(18, 600), fill=MUTED)
    draw_url(draw, 2070, width, GOLD)

    add_grain(canvas).save(
        OUTPUT / "fde-three-week-delivery-and-commercial-2026-07-16.png",
        optimize=True,
    )


def build_preview_sheet() -> None:
    files = [
        OUTPUT / "fde-campaign-key-visual-2026-07-16.png",
        OUTPUT / "fde-wechat-cover-2026-07-16.png",
        OUTPUT / "fde-ten-modules-long-poster-2026-07-16.png",
        OUTPUT / "fde-three-week-delivery-and-commercial-2026-07-16.png",
    ]
    thumbs: list[Image.Image] = []
    for path in files:
        image = Image.open(path).convert("RGB")
        thumb = ImageOps.contain(image, (520, 690), method=Image.Resampling.LANCZOS)
        plate = Image.new("RGB", (540, 710), "#171E20")
        plate.paste(thumb, ((540 - thumb.width) // 2, (710 - thumb.height) // 2))
        thumbs.append(plate)

    sheet = Image.new("RGB", (1120, 1460), INK)
    sheet.paste(thumbs[0], (20, 20))
    sheet.paste(thumbs[1], (560, 20))
    sheet.paste(thumbs[2], (20, 750))
    sheet.paste(thumbs[3], (560, 750))
    sheet.filter(ImageFilter.GaussianBlur(0.01)).save(
        OUTPUT / "fde-campaign-v2-preview-sheet-2026-07-16.jpg",
        quality=92,
        optimize=True,
    )


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    build_key_visual()
    build_wechat_cover()
    build_modules_poster()
    build_delivery_commercial_poster()
    build_preview_sheet()


if __name__ == "__main__":
    main()
