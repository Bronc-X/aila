from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public" / "fde" / "campaign-v3"
BACKGROUND = OUTPUT / "source" / "fde-field-system-background.png"

FONT_CJK = Path("C:/Windows/Fonts/NotoSansSC-VF.ttf")
FONT_LATIN = Path("C:/Windows/Fonts/bahnschrift.ttf")

DATE_STAMP = "2026-07-17"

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


@dataclass(frozen=True)
class Theme:
    slug: str
    label: str
    background: str
    surface: str
    text: str
    text_soft: str
    muted: str
    line: str
    line_strong: str
    accent: str
    accent_soft: str
    light: bool


THEMES = (
    Theme(
        slug="dark",
        label="石墨版",
        background="#0A1011",
        surface="#11191A",
        text="#F0F3F1",
        text_soft="#C9D1CE",
        muted="#87938F",
        line="#293637",
        line_strong="#405152",
        accent="#53A8A2",
        accent_soft="#183738",
        light=False,
    ),
    Theme(
        slug="light",
        label="瓷白版",
        background="#F2F4F1",
        surface="#FAFBF9",
        text="#111817",
        text_soft="#3D4946",
        muted="#74807C",
        line="#CDD4D1",
        line_strong="#AAB6B2",
        accent="#2E7773",
        accent_soft="#D9E7E4",
        light=True,
    ),
)


def hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))


def cjk_font(size: int, weight: int = 400) -> ImageFont.FreeTypeFont:
    active = ImageFont.truetype(str(FONT_CJK), size=size)
    try:
        active.set_variation_by_axes([max(100, min(900, weight))])
    except (AttributeError, OSError):
        pass
    return active


def latin_font(size: int, weight: int = 500, width: int = 84) -> ImageFont.FreeTypeFont:
    active = ImageFont.truetype(str(FONT_LATIN), size=size)
    try:
        active.set_variation_by_axes(
            [
                max(300, min(700, weight)),
                max(75, min(100, width)),
            ]
        )
    except (AttributeError, OSError):
        pass
    return active


def tracking_width(
    draw: ImageDraw.ImageDraw,
    text: str,
    active_font: ImageFont.FreeTypeFont,
    tracking: int,
) -> int:
    if not text:
        return 0
    return sum(draw.textlength(char, font=active_font) for char in text) + tracking * (len(text) - 1)


def draw_tracking(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    active_font: ImageFont.FreeTypeFont,
    fill: str,
    tracking: int = 0,
) -> int:
    cursor = float(x)
    for char in text:
        draw.text((cursor, y), char, font=active_font, fill=fill)
        cursor += draw.textlength(char, font=active_font) + tracking
    return int(cursor)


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


def draw_mixed_line(
    draw: ImageDraw.ImageDraw,
    x: int,
    baseline: int,
    prefix: str,
    latin: str,
    suffix: str,
    cjk_size: int,
    latin_size: int,
    theme: Theme,
    cjk_weight: int = 650,
    latin_weight: int = 600,
    gap: int = 20,
) -> int:
    active_cjk = cjk_font(cjk_size, cjk_weight)
    active_latin = latin_font(latin_size, latin_weight, 86)
    cursor = x
    if prefix:
        draw.text((cursor, baseline), prefix, font=active_cjk, fill=theme.text, anchor="ls")
        cursor += int(draw.textlength(prefix, font=active_cjk)) + gap
    if latin:
        draw.text((cursor, baseline), latin, font=active_latin, fill=theme.text, anchor="ls")
        cursor += int(draw.textlength(latin, font=active_latin)) + gap
    if suffix:
        draw.text((cursor, baseline), suffix, font=active_cjk, fill=theme.text, anchor="ls")
        cursor += int(draw.textlength(suffix, font=active_cjk))
    return cursor


def add_horizontal_fade(
    image: Image.Image,
    color: str,
    left_alpha: int,
    right_alpha: int,
) -> Image.Image:
    width, height = image.size
    overlay = Image.new("RGBA", image.size, (*hex_rgb(color), 0))
    overlay_draw = ImageDraw.Draw(overlay)
    for x in range(width):
        ratio = x / max(1, width - 1)
        alpha = int(left_alpha + (right_alpha - left_alpha) * ratio)
        overlay_draw.line((x, 0, x, height), fill=(*hex_rgb(color), alpha))
    result = image.convert("RGBA")
    result.alpha_composite(overlay)
    return result.convert("RGB")


def add_vertical_fade(
    image: Image.Image,
    color: str,
    top_alpha: int,
    bottom_alpha: int,
) -> Image.Image:
    width, height = image.size
    overlay = Image.new("RGBA", image.size, (*hex_rgb(color), 0))
    overlay_draw = ImageDraw.Draw(overlay)
    for y in range(height):
        ratio = y / max(1, height - 1)
        alpha = int(top_alpha + (bottom_alpha - top_alpha) * ratio)
        overlay_draw.line((0, y, width, y), fill=(*hex_rgb(color), alpha))
    result = image.convert("RGBA")
    result.alpha_composite(overlay)
    return result.convert("RGB")


def add_grain(image: Image.Image, theme: Theme, opacity: float = 0.045) -> Image.Image:
    noise = Image.effect_noise(image.size, 14).convert("L")
    noise = ImageEnhance.Contrast(noise).enhance(0.85)
    alpha = noise.point(lambda value: int(abs(value - 128) * opacity))
    grain_color = theme.text if theme.light else theme.text_soft
    grain = Image.new("RGBA", image.size, (*hex_rgb(grain_color), 0))
    grain.putalpha(alpha)
    result = image.convert("RGBA")
    result.alpha_composite(grain)
    return result.convert("RGB")


def source_background(size: tuple[int, int], centering: tuple[float, float]) -> Image.Image:
    source = Image.open(BACKGROUND).convert("RGB")
    return ImageOps.fit(source, size, method=Image.Resampling.LANCZOS, centering=centering)


def field_background(
    theme: Theme,
    size: tuple[int, int],
    centering: tuple[float, float],
) -> Image.Image:
    source = source_background(size, centering)
    if theme.light:
        grayscale = ImageOps.autocontrast(source.convert("L"), cutoff=1)
        inverted = ImageOps.invert(grayscale)
        traced = ImageOps.colorize(
            inverted,
            black=theme.accent,
            white=theme.background,
        )
        traced = ImageEnhance.Contrast(traced).enhance(0.78)
        traced = ImageEnhance.Color(traced).enhance(0.58)
        return Image.blend(Image.new("RGB", size, theme.background), traced, 0.72)

    source = ImageEnhance.Color(source).enhance(0.48)
    source = ImageEnhance.Brightness(source).enhance(0.76)
    source = ImageEnhance.Contrast(source).enhance(1.04)
    return Image.blend(Image.new("RGB", size, theme.surface), source, 0.82)


def hero_field(
    theme: Theme,
    size: tuple[int, int],
    centering: tuple[float, float],
    left_alpha: int,
    right_alpha: int,
    bottom_alpha: int,
) -> Image.Image:
    image = field_background(theme, size, centering)
    image = add_horizontal_fade(image, theme.background, left_alpha, right_alpha)
    image = add_vertical_fade(image, theme.background, 18 if theme.light else 28, bottom_alpha)
    return image


def draw_brand(draw: ImageDraw.ImageDraw, y: int, width: int, theme: Theme) -> None:
    draw_tracking(
        draw,
        72,
        y,
        "TONI / ENTERPRISE FDE",
        latin_font(18, 600, 82),
        theme.accent,
        1,
    )
    line_y = y + 39
    draw.line((72, line_y, width - 72, line_y), fill=theme.line, width=1)
    draw.line((72, line_y, 274, line_y), fill=theme.accent, width=2)


def draw_url(draw: ImageDraw.ImageDraw, y: int, width: int, theme: Theme) -> None:
    value = "www.toni.asia/aila"
    active_font = latin_font(17, 500, 88)
    text_width = tracking_width(draw, value, active_font, 0)
    draw_tracking(draw, width - 72 - text_width, y, value, active_font, theme.muted)


def save_png(image: Image.Image, path: Path, theme: Theme, opacity: float = 0.045) -> None:
    add_grain(image, theme, opacity).save(path, optimize=True)


def build_key_visual(theme: Theme, output: Path) -> None:
    width, height = 1080, 1350
    canvas = hero_field(
        theme,
        (width, height),
        (0.58, 0.5),
        244 if theme.light else 238,
        46 if theme.light else 62,
        82 if theme.light else 118,
    )
    draw = ImageDraw.Draw(canvas)

    draw_brand(draw, 64, width, theme)
    draw_mixed_line(draw, 72, 250, "企业", "FDE", "", 92, 96, theme, 650, 600, 30)

    draw.text((72, 326), "进现场，接数据，改流程", font=cjk_font(42, 540), fill=theme.text_soft)
    draw.text((72, 397), "交付生产系统", font=cjk_font(56, 680), fill=theme.text)

    facts_y = 1050
    draw.line((72, facts_y - 38, width - 72, facts_y - 38), fill=theme.line_strong, width=1)
    facts = [("10", "业务模块"), ("03", "交付周"), ("02", "合作方式")]
    column_width = 258
    for index, (value, label) in enumerate(facts):
        x = 72 + index * column_width
        if index:
            draw.line((x - 26, facts_y - 14, x - 26, facts_y + 100), fill=theme.line, width=1)
        draw.text((x, facts_y), value, font=latin_font(58, 620, 78), fill=theme.accent)
        draw.text((x, facts_y + 72), label, font=cjk_font(19, 430), fill=theme.text_soft)

    draw_url(draw, 1257, width, theme)
    save_png(canvas, output / f"fde-key-visual-{DATE_STAMP}.png", theme)


def build_wechat_cover(theme: Theme, output: Path) -> None:
    width, height = 900, 383
    canvas = hero_field(
        theme,
        (width, height),
        (0.68, 0.58),
        248 if theme.light else 242,
        28 if theme.light else 48,
        54 if theme.light else 90,
    )
    draw = ImageDraw.Draw(canvas)

    draw_mixed_line(draw, 44, 104, "企业", "FDE", "", 50, 54, theme, 640, 600, 18)
    draw.text((44, 137), "进现场，接数据，改流程", font=cjk_font(27, 520), fill=theme.text_soft)
    draw.text((44, 188), "交付生产系统", font=cjk_font(35, 660), fill=theme.text)
    draw.line((44, 277, 480, 277), fill=theme.line_strong, width=1)
    draw.line((44, 277, 248, 277), fill=theme.accent, width=2)
    draw_tracking(
        draw,
        44,
        302,
        "TONI / ENTERPRISE FDE",
        latin_font(15, 600, 82),
        theme.accent,
        1,
    )
    draw_url(draw, 302, width, theme)

    save_png(canvas, output / f"fde-wechat-cover-{DATE_STAMP}.png", theme, 0.036)


def draw_module(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    width: int,
    number: str,
    title: str,
    deliverables: str,
    theme: Theme,
) -> None:
    draw.line((x, y, x + width, y), fill=theme.line, width=1)
    draw.text((x, y + 30), number, font=latin_font(22, 620, 78), fill=theme.accent)
    title_y = draw_wrapped(
        draw,
        x + 78,
        y + 20,
        title,
        cjk_font(30, 610),
        theme.text,
        width - 78,
        7,
    )
    draw_wrapped(
        draw,
        x + 78,
        max(title_y + 24, y + 120),
        deliverables,
        cjk_font(17, 360),
        theme.muted,
        width - 78,
        7,
    )


def build_modules_poster(theme: Theme, output: Path) -> None:
    width, height = 1080, 3240
    canvas = Image.new("RGB", (width, height), theme.background)
    hero = hero_field(
        theme,
        (width, 650),
        (0.58, 0.44),
        244 if theme.light else 238,
        44 if theme.light else 68,
        112 if theme.light else 142,
    )
    canvas.paste(hero, (0, 0))
    draw = ImageDraw.Draw(canvas)

    draw_brand(draw, 60, width, theme)
    draw_mixed_line(draw, 72, 242, "企业", "FDE", "十大模块", 60, 63, theme, 650, 600, 18)

    start_y = 720
    column_width = 438
    row_height = 414
    draw.line((540, start_y, 540, start_y + row_height * 5 - 92), fill=theme.line, width=1)
    for index, (number, title, deliverables) in enumerate(MODULES):
        column = index % 2
        row = index // 2
        x = 72 + column * 498
        y = start_y + row * row_height
        draw_module(draw, x, y, column_width, number, title, deliverables, theme)

    foundation_y = 2878
    draw.line((72, foundation_y, width - 72, foundation_y), fill=theme.accent, width=2)
    draw.text((72, foundation_y + 35), "统一交付底座", font=cjk_font(25, 610), fill=theme.text)
    foundations = ["DATA", "KNOWLEDGE", "AGENT", "HARNESS", "BUSINESS"]
    for index, item in enumerate(foundations):
        draw_tracking(
            draw,
            72 + index * 184,
            foundation_y + 108,
            item,
            latin_font(14, 620, 78),
            theme.accent,
            1,
        )
    draw_url(draw, 3150, width, theme)

    save_png(canvas, output / f"fde-ten-modules-{DATE_STAMP}.png", theme)


def build_delivery_commercial_poster(theme: Theme, output: Path) -> None:
    width, height = 1080, 2160
    canvas = Image.new("RGB", (width, height), theme.background)
    hero = hero_field(
        theme,
        (width, 540),
        (0.62, 0.47),
        244 if theme.light else 238,
        40 if theme.light else 64,
        106 if theme.light else 136,
    )
    canvas.paste(hero, (0, 0))
    draw = ImageDraw.Draw(canvas)

    draw_brand(draw, 58, width, theme)
    draw.text((72, 154), "三周跑通约定范围", font=cjk_font(60, 650), fill=theme.text)
    draw.text((72, 260), "接入 / 评测 / 验收 / 交割", font=cjk_font(25, 470), fill=theme.text_soft)

    timeline_y = 640
    for index, (week, title, work, output_text) in enumerate(WEEKS):
        y = timeline_y + index * 246
        draw.line((72, y, width - 72, y), fill=theme.line, width=1)
        draw.text((72, y + 31), week, font=latin_font(48, 620, 78), fill=theme.accent)
        draw.text((220, y + 34), title, font=cjk_font(31, 610), fill=theme.text)
        draw_wrapped(draw, 220, y + 101, work, cjk_font(19, 380), theme.text_soft, 750, 8)
        draw.text((220, y + 171), output_text, font=cjk_font(16, 520), fill=theme.accent)

    commercial_y = 1432
    draw.line((72, commercial_y, width - 72, commercial_y), fill=theme.accent, width=2)
    draw.text((72, commercial_y + 37), "两种合作方式", font=cjk_font(38, 640), fill=theme.text)
    draw.line((540, commercial_y + 126, 540, 2030), fill=theme.line, width=1)

    for index, (code, title, fit, points) in enumerate(COMMERCIAL_MODELS):
        x = 72 + index * 498
        y = commercial_y + 136
        draw.text((x, y), code, font=latin_font(25, 620, 78), fill=theme.accent)
        draw_wrapped(draw, x, y + 58, title, cjk_font(30, 630), theme.text, 430, 7)
        draw_wrapped(draw, x, y + 144, fit, cjk_font(17, 370), theme.muted, 420, 7)
        point_y = y + 244
        for point_index, point in enumerate(points, start=1):
            draw.text(
                (x, point_y),
                f"{point_index:02d}",
                font=latin_font(13, 620, 78),
                fill=theme.accent,
            )
            draw.text((x + 54, point_y - 2), point, font=cjk_font(17, 480), fill=theme.text_soft)
            point_y += 43

    draw.text(
        (72, 2072),
        "非业务 KPI 验收 / 高风险动作人工复核",
        font=cjk_font(17, 500),
        fill=theme.muted,
    )
    draw_url(draw, 2072, width, theme)

    save_png(canvas, output / f"fde-delivery-commercial-{DATE_STAMP}.png", theme)


def build_preview_sheet(theme: Theme, output: Path) -> None:
    files = [
        output / f"fde-key-visual-{DATE_STAMP}.png",
        output / f"fde-wechat-cover-{DATE_STAMP}.png",
        output / f"fde-ten-modules-{DATE_STAMP}.png",
        output / f"fde-delivery-commercial-{DATE_STAMP}.png",
    ]
    width, height = 1120, 1460
    sheet = Image.new("RGB", (width, height), theme.background)
    draw = ImageDraw.Draw(sheet)

    draw.text((28, 29), theme.label, font=cjk_font(28, 620), fill=theme.text)
    draw_tracking(
        draw,
        176,
        39,
        "FDE CAMPAIGN",
        latin_font(15, 620, 78),
        theme.accent,
        2,
    )
    draw.line((28, 82, width - 28, 82), fill=theme.line_strong, width=1)

    margin = 28
    gap = 20
    plate_width = (width - margin * 2 - gap) // 2
    plate_height = 646
    positions = [
        (margin, 104),
        (margin + plate_width + gap, 104),
        (margin, 104 + plate_height + gap),
        (margin + plate_width + gap, 104 + plate_height + gap),
    ]

    for index, (path, position) in enumerate(zip(files, positions, strict=True), start=1):
        x, y = position
        image = Image.open(path).convert("RGB")
        thumb = ImageOps.contain(
            image,
            (plate_width - 24, plate_height - 44),
            method=Image.Resampling.LANCZOS,
        )
        plate = Image.new("RGB", (plate_width, plate_height), theme.surface)
        plate_x = (plate_width - thumb.width) // 2
        plate_y = 12 + (plate_height - 44 - thumb.height) // 2
        plate.paste(thumb, (plate_x, plate_y))
        plate_draw = ImageDraw.Draw(plate)
        plate_draw.line((12, plate_height - 28, plate_width - 12, plate_height - 28), fill=theme.line, width=1)
        plate_draw.text(
            (14, plate_height - 24),
            f"{index:02d}",
            font=latin_font(11, 620, 78),
            fill=theme.accent,
        )
        sheet.paste(plate, (x, y))
        draw.rectangle(
            (x, y, x + plate_width, y + plate_height),
            outline=theme.line_strong,
            width=1,
        )

    add_grain(sheet, theme, 0.035).save(
        output / f"fde-preview-sheet-{DATE_STAMP}.jpg",
        quality=93,
        optimize=True,
    )


def build_theme(theme: Theme) -> None:
    output = OUTPUT / theme.slug
    output.mkdir(parents=True, exist_ok=True)
    build_key_visual(theme, output)
    build_wechat_cover(theme, output)
    build_modules_poster(theme, output)
    build_delivery_commercial_poster(theme, output)
    build_preview_sheet(theme, output)


def main() -> None:
    for theme in THEMES:
        build_theme(theme)


if __name__ == "__main__":
    main()
