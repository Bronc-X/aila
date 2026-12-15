from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches as PptxInches
from pptx.util import Pt as PptxPt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as pdf_canvas
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PUBLIC = ROOT / "public" / "fde"
CAMPAIGN = PUBLIC / "campaign"
DOWNLOADS = PUBLIC / "downloads"

STANDARD_MD = DOCS / "FDE企业服务标准化指引-2026-07-15.md"
BUSINESS_MD = DOCS / "FDE企业服务对外展示与商务方案-2026-07-15.md"

HERO_IMAGE = PUBLIC / "fde-enterprise-operating-system-v1.png"
MODULE_IMAGE = PUBLIC / "fde-ten-modules-system-v1.png"
DELIVERY_IMAGE = PUBLIC / "fde-three-week-delivery-v1.png"

FONT_REGULAR = Path("C:/Windows/Fonts/msyh.ttc")
FONT_BOLD = Path("C:/Windows/Fonts/msyhbd.ttc")
PDF_FONT = Path("C:/Windows/Fonts/simhei.ttf")
FONT_NAME = "Microsoft YaHei"

BG = "#F4F1EA"
PAPER = "#FAF9F6"
INK = "#1D201D"
INK_SOFT = "#454A45"
MUTED = "#747A73"
LINE = "#D8D2C6"
ACCENT = "#B86F45"
ACCENT_SOFT = "#D9A485"

MODULES = [
    ("01", "智能问答", "企业知识库、内部培训、岗位问答、来源与版本"),
    ("02", "智能客服机器人", "产品说明、询价报价、客户维系、售后与人工监控"),
    ("03", "CRM 客情追踪", "线索、关键人、下一动作、报价、失单与复购"),
    ("04", "BI 数据看板", "真实采入、异构接入、清洗解析、指标口径与预警"),
    ("05", "税务流程优化与智能报税", "材料归集、规则校验、风险提示与人工复核"),
    ("06", "智能招投标", "标项匹配、文件拆解、资料复用与风险检查"),
    ("07", "竞争格局与竞品分析", "竞品档案、价格追踪、渠道动态与机会风险"),
    ("08", "AIGC 推广与 IP 打造", "热点、二创、审核、图文视频、数字人与分发"),
    ("09", "团队 Agent 分发与生产", "Agent 目录、任务编排、生产队列与审核发布"),
    ("10", "高净值客户 B2B2C 智能体", "知识沉淀、检索排序、工具调用与顾问接管"),
]

WEEKS = [
    ("W1", "接入与首版", "驻场 2 至 3 次，接资料、数据和系统，交付可操作首版。", "首版 / 数据清单 / 问题清单"),
    ("W2", "打磨与调试", "补异常路径，跑评测，校准权限、规则和人工复核。", "稳定版本 / 评测记录 / 培训记录"),
    ("W3", "跑通与交割", "用真实任务完成端到端验证，完成验收、文档和交接。", "验收报告 / 文档 / 交割清单"),
]

METRICS = [
    ("数据", "接入完成率、缺失率、更新延迟、口径一致率"),
    ("系统", "可用率、任务成功率、错误恢复时间、日志完整率"),
    ("Agent", "任务通过率、工具成功率、人工接管率、风险拦截率"),
    ("使用", "目标岗位启用率、流程完成率、培训通过率、返工率"),
    ("效率", "处理时长、查找时间、重复动作减少量"),
]

ENTERPRISE_FLYWHEEL = [
    "真实业务信号",
    "数据采入与清洗",
    "工作流与 Agent",
    "评测与人工复核",
    "生产使用",
    "结果与异常",
    "知识与组件沉淀",
]

REUSE_FLYWHEEL = [
    "客户项目",
    "脱敏问题模式",
    "连接器与数据模型",
    "Harness 与评测集",
    "可复用模块",
    "下一次交付",
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_BOLD if bold else FONT_REGULAR), size=size)


def hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, active_font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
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
    position: tuple[int, int],
    text: str,
    active_font: ImageFont.FreeTypeFont,
    fill: str,
    max_width: int,
    line_gap: int = 10,
) -> int:
    x, y = position
    line_height = active_font.getbbox("国")[3] - active_font.getbbox("国")[1]
    for line in wrap_text(draw, text, active_font, max_width):
        draw.text((x, y), line, font=active_font, fill=fill)
        y += line_height + line_gap
    return y


def rounded_panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], fill: str = PAPER, outline: str = LINE, radius: int = 24) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)


def prepare_photo(path: Path, size: tuple[int, int], brightness: float = 0.96, contrast: float = 0.96) -> Image.Image:
    image = Image.open(path).convert("RGB")
    image = ImageOps.fit(image, size, method=Image.Resampling.LANCZOS)
    image = ImageEnhance.Brightness(image).enhance(brightness)
    image = ImageEnhance.Contrast(image).enhance(contrast)
    return image


def add_grain(image: Image.Image, amount: int = 7) -> Image.Image:
    noise = Image.effect_noise(image.size, amount).convert("L")
    noise = ImageEnhance.Contrast(noise).enhance(0.22)
    overlay = Image.new("RGB", image.size, hex_rgb(PAPER))
    overlay.putalpha(noise.point(lambda value: max(0, min(20, value // 10))))
    result = image.convert("RGBA")
    result.alpha_composite(overlay)
    return result.convert("RGB")


def save_pdf_from_images(images: Iterable[Image.Image], path: Path) -> None:
    pages = [image.convert("RGB") for image in images]
    width, height = pages[0].size
    pdf = pdf_canvas.Canvas(str(path), pagesize=(width, height))
    for page in pages:
        page_width, page_height = page.size
        pdf.setPageSize((page_width, page_height))
        pdf.drawImage(ImageReader(page), 0, 0, width=page_width, height=page_height)
        pdf.showPage()
    pdf.save()


def build_wechat_cover() -> None:
    canvas = Image.new("RGB", (900, 383), PAPER)
    draw = ImageDraw.Draw(canvas)
    photo = prepare_photo(HERO_IMAGE, (440, 383), brightness=0.9, contrast=0.98)
    canvas.paste(photo, (460, 0))
    draw.rectangle((0, 0, 900, 383), outline=LINE, width=2)
    draw.text((52, 52), "企业 FDE", font=font(26, True), fill=ACCENT)
    draw.text((52, 116), "进现场，接数据，改流程", font=font(42, True), fill=INK)
    draw.text((52, 178), "交付生产系统", font=font(42, True), fill=INK)
    draw.text((52, 290), "十大模块 / 三周交付 / 两种合作方式", font=font(17), fill=INK_SOFT)
    canvas = add_grain(canvas, 5)
    canvas.save(CAMPAIGN / "fde-wechat-cover-2026-07-15.png", quality=96)


def build_long_modules() -> None:
    width, height = 1080, 4300
    canvas = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(canvas)
    photo = prepare_photo(MODULE_IMAGE, (1080, 1350), brightness=0.92, contrast=0.96)
    canvas.paste(photo, (0, 0))
    overlay = Image.new("RGBA", (width, 1350), (29, 32, 29, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    for y in range(1350):
        alpha = int(max(0, min(172, (y - 760) * 0.30)))
        overlay_draw.line((0, y, width, y), fill=(29, 32, 29, alpha))
    canvas.paste(overlay, (0, 0), overlay)
    draw.text((70, 88), "企业 FDE 十大模块", font=font(54, True), fill=INK)
    draw_wrapped(draw, (70, 173), "不是标准课，不是演示机器人。进入真实业务流，接数据、改流程、交付生产系统。", font(25), INK_SOFT, 690, 12)
    draw.text((70, 1160), "真实岗位 / 真实数据 / 真实流程 / 真实验收", font=font(20, True), fill=PAPER)

    start_y = 1435
    card_width = 455
    card_height = 430
    for index, (number, title, detail) in enumerate(MODULES):
        column = index % 2
        row = index // 2
        x = 70 + column * 485
        y = start_y + row * 500
        rounded_panel(draw, (x, y, x + card_width, y + card_height), fill=PAPER, outline=LINE, radius=24)
        draw.text((x + 28, y + 26), number, font=font(20, True), fill=ACCENT)
        title_y = draw_wrapped(draw, (x + 28, y + 92), title, font(32, True), INK, card_width - 56, 8)
        draw_wrapped(draw, (x + 28, max(title_y + 28, y + 220)), detail, font(21), MUTED, card_width - 56, 12)

    footer_y = 3980
    draw.rectangle((0, footer_y, width, height), fill=INK)
    draw.text((70, footer_y + 65), "免费诊断 → 业务流解析 → 报价组队 → 三周交付 → 持续优化", font=font(24, True), fill=PAPER)
    draw.text((70, footer_y + 150), "Toni 企业 FDE", font=font(34, True), fill=ACCENT_SOFT)
    draw.text((70, footer_y + 215), "www.toni.asia/aila", font=font(18), fill="#C7CBC5")
    add_grain(canvas, 6).save(CAMPAIGN / "fde-long-poster-modules-2026-07-15.png", quality=96)


def build_long_delivery() -> None:
    width, height = 1080, 3000
    canvas = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(canvas)
    photo = prepare_photo(DELIVERY_IMAGE, (1080, 850), brightness=0.93, contrast=0.97)
    canvas.paste(photo, (0, 0))
    draw.rectangle((0, 0, width, height), outline=LINE, width=2)
    draw.text((70, 62), "三周跑通约定范围", font=font(58, True), fill=INK)
    draw.text((70, 145), "范围先写清，数据先接通，真实任务完成验收。", font=font(23), fill=INK_SOFT)

    y = 940
    for index, (week, title, detail, output) in enumerate(WEEKS):
        rounded_panel(draw, (70, y, 1010, y + 410), fill=PAPER, outline=LINE, radius=22)
        draw.text((102, y + 34), week, font=font(58, True), fill=ACCENT)
        draw.text((265, y + 50), title, font=font(38, True), fill=INK)
        draw_wrapped(draw, (102, y + 156), detail, font(23), INK_SOFT, 820, 12)
        draw.line((102, y + 300, 978, y + 300), fill=LINE, width=2)
        draw.text((102, y + 330), output, font=font(20, True), fill=INK)
        y += 460

    rounded_panel(draw, (70, 2360, 1010, 2810), fill=INK, outline=INK, radius=22)
    draw.text((105, 2400), "交付之后", font=font(25, True), fill=ACCENT_SOFT)
    draw.text((105, 2470), "运行监控 / 数据修正 / 知识迭代 / 评测回归 / 使用推动", font=font(26, True), fill=PAPER)
    draw_wrapped(draw, (105, 2560), "每轮回收失败、超时、人工接管、数据失真和实际使用情况，继续优化当前模块或扩展到相邻流程。", font(21), "#C7CBC5", 820, 12)
    draw.text((105, 2735), "www.toni.asia/aila", font=font(18), fill=ACCENT_SOFT)
    add_grain(canvas, 6).save(CAMPAIGN / "fde-long-poster-delivery-2026-07-15.png", quality=96)


def build_commercial_poster() -> None:
    width, height = 1080, 1920
    canvas = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(canvas)
    draw.text((70, 72), "两种合作方式", font=font(58, True), fill=INK)
    draw.text((70, 152), "范围、费用、交付、验收和后续支持全部写入文件。", font=font(22), fill=INK_SOFT)

    models = [
        (
            "A",
            "源码一次性交付",
            "适合有内部研发、需要私有化、希望长期掌握系统的企业。",
            ["源码与部署材料", "接口与数据结构", "运维与异常手册", "交割培训"],
            "可接年度框架与月度支持；抵扣方式写入报价单。",
        ),
        (
            "B",
            "季度模块交付",
            "适合需要多模块、持续驻场、持续推动使用的企业。",
            ["约定模块与非业务 KPI", "季度交付节奏", "3 至 5 次附带功能", "培训与复盘"],
            "新增模块、主要系统或数据源进入变更单。",
        ),
    ]
    for index, (code, title, fit, points, after) in enumerate(models):
        x = 70 + index * 485
        y = 285
        rounded_panel(draw, (x, y, x + 455, 1500), fill=PAPER, outline=INK, radius=22)
        draw.text((x + 32, y + 28), code, font=font(28, True), fill=ACCENT)
        title_y = draw_wrapped(draw, (x + 32, y + 112), title, font(42, True), INK, 390, 8)
        draw_wrapped(draw, (x + 32, title_y + 28), fit, font(21), MUTED, 390, 12)
        point_y = y + 520
        for number, point in enumerate(points, start=1):
            draw.line((x + 32, point_y, x + 423, point_y), fill=LINE, width=2)
            draw.text((x + 32, point_y + 24), f"{number:02d}", font=font(16, True), fill=ACCENT)
            draw_wrapped(draw, (x + 92, point_y + 19), point, font(22, True), INK, 320, 8)
            point_y += 150
        draw.rectangle((x, 1355, x + 455, 1500), fill=INK)
        draw_wrapped(draw, (x + 32, 1390), after, font(18), PAPER, 390, 8)

    rounded_panel(draw, (70, 1590, 1010, 1820), fill=INK, outline=INK, radius=22)
    draw.text((105, 1625), "共同底线", font=font(24, True), fill=ACCENT_SOFT)
    draw.text((105, 1690), "工作说明书定范围 / 非业务 KPI 验收 / 高风险动作人工复核", font=font(24, True), fill=PAPER)
    draw.text((105, 1760), "第三方费用、数据处理、知识产权和变更全部书面确认", font=font(20), fill="#C7CBC5")
    add_grain(canvas, 6).save(CAMPAIGN / "fde-commercial-models-2026-07-15.png", quality=96)


def build_flywheel_poster() -> None:
    width, height = 1080, 1920
    canvas = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(canvas)
    draw.text((70, 70), "两套反馈飞轮", font=font(58, True), fill=INK)
    draw.text((70, 150), "企业侧决定下一轮改什么，中枢侧决定下一次复用什么。", font=font(22), fill=INK_SOFT)

    sections = [
        ("企业增长飞轮", "业务闭环", ENTERPRISE_FLYWHEEL, 270),
        ("FDE 中枢复用飞轮", "复用门禁", REUSE_FLYWHEEL, 1030),
    ]
    for title, center_label, items, top in sections:
        rounded_panel(draw, (70, top, 1010, top + 650), fill=PAPER, outline=LINE, radius=22)
        draw.text((105, top + 38), title, font=font(34, True), fill=INK)

        center_x = 540
        center_y = top + 370
        radius_x = 310
        radius_y = 205
        ring_box = (center_x - radius_x, center_y - radius_y, center_x + radius_x, center_y + radius_y)
        draw.ellipse(ring_box, outline=ACCENT_SOFT, width=3)
        draw.ellipse((center_x - 88, center_y - 48, center_x + 88, center_y + 48), fill=INK)
        label_width = draw.textbbox((0, 0), center_label, font=font(20, True))[2]
        draw.text((center_x - label_width / 2, center_y - 15), center_label, font=font(20, True), fill=PAPER)

        for index, item in enumerate(items):
            angle = -math.pi / 2 + (2 * math.pi * index / len(items))
            node_center_x = center_x + radius_x * math.cos(angle)
            node_center_y = center_y + radius_y * math.sin(angle)
            node_width = 190 if len(items) > 6 else 220
            node_height = 92
            x = int(node_center_x - node_width / 2)
            y = int(node_center_y - node_height / 2)
            rounded_panel(draw, (x, y, x + node_width, y + node_height), fill=BG, outline=LINE, radius=16)
            draw.text((x + 14, y + 12), f"{index + 1:02d}", font=font(13, True), fill=ACCENT)
            draw_wrapped(draw, (x + 14, y + 40), item, font(16, True), INK, node_width - 28, 4)

        arrow_angle = math.radians(20)
        arrow_x = center_x + radius_x * math.cos(arrow_angle)
        arrow_y = center_y + radius_y * math.sin(arrow_angle)
        draw.polygon(
            [
                (arrow_x + 12, arrow_y),
                (arrow_x - 12, arrow_y - 8),
                (arrow_x - 7, arrow_y + 11),
            ],
            fill=ACCENT,
        )

    draw.text((70, 1788), "复用门禁：权属 / 脱敏 / 边界 / 安全 / 回归评测 / 版本登记", font=font(21, True), fill=INK)
    add_grain(canvas, 6).save(CAMPAIGN / "fde-growth-flywheels-2026-07-15.png", quality=96)


def build_one_page_flyer() -> Image.Image:
    width, height = 2480, 3508
    canvas = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(canvas)
    photo = prepare_photo(HERO_IMAGE, (1050, 1060), brightness=0.9, contrast=0.98)
    canvas.paste(photo, (1360, 0))
    draw.text((140, 130), "企业 FDE", font=font(96, True), fill=INK)
    draw.text((140, 270), "进现场，接数据，改流程", font=font(54, True), fill=INK)
    draw.text((140, 350), "交付生产系统", font=font(54, True), fill=INK)
    draw_wrapped(draw, (140, 520), "从真实岗位、真实数据和真实流程开始，用三周跑通约定范围，再用持续优化形成增长飞轮。", font(30), INK_SOFT, 1030, 18)

    draw.text((140, 1130), "十大模块", font=font(54, True), fill=INK)
    for index, (number, title, detail) in enumerate(MODULES):
        column = index % 2
        row = index // 2
        x = 140 + column * 1110
        y = 1250 + row * 275
        draw.text((x, y), number, font=font(25, True), fill=ACCENT)
        draw.text((x + 80, y), title, font=font(29, True), fill=INK)
        draw_wrapped(draw, (x + 80, y + 58), detail, font(22), MUTED, 920, 10)

    draw.line((140, 2670, 2340, 2670), fill=INK, width=3)
    draw.text((140, 2735), "服务节奏", font=font(46, True), fill=INK)
    draw.text((140, 2820), "免费诊断 → 业务流解析 → 报价组队 → 三周交付 → 持续优化", font=font(27, True), fill=ACCENT)
    draw.text((140, 2910), "W1 接入与首版   W2 打磨与调试   W3 跑通与交割", font=font(26), fill=INK_SOFT)

    draw.text((140, 3090), "合作方式", font=font(46, True), fill=INK)
    draw.text((140, 3175), "源码一次性交付 / 季度模块交付", font=font(31, True), fill=INK)
    draw.text((140, 3260), "非业务 KPI 验收，高风险动作人工复核，商务边界全部写入文件。", font=font(24), fill=MUTED)
    draw.rectangle((0, 3380, width, height), fill=INK)
    draw.text((140, 3422), "www.toni.asia/aila", font=font(26, True), fill=ACCENT_SOFT)
    return add_grain(canvas, 5)


def set_docx_run_font(run, size: int | None = None, bold: bool | None = None) -> None:
    run.font.name = FONT_NAME
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), FONT_NAME)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def add_docx_markdown(document: Document, path: Path) -> None:
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line == "---" or line.startswith("```"):
            continue
        if line.startswith("# "):
            paragraph = document.add_heading(line[2:], level=1)
        elif line.startswith("## "):
            paragraph = document.add_heading(line[3:], level=2)
        elif line.startswith("### "):
            paragraph = document.add_heading(line[4:], level=3)
        elif line.startswith("- "):
            paragraph = document.add_paragraph(style="List Bullet")
            paragraph.add_run(line[2:])
        elif line[:3].rstrip(".").isdigit() and ". " in line[:5]:
            paragraph = document.add_paragraph(style="List Number")
            paragraph.add_run(line.split(". ", 1)[1])
        elif line.startswith("> "):
            paragraph = document.add_paragraph()
            paragraph.style = document.styles["Quote"]
            paragraph.add_run(line[2:])
        elif line.startswith("|"):
            paragraph = document.add_paragraph(line.replace("|", "  ").strip())
        else:
            paragraph = document.add_paragraph()
            paragraph.add_run(line.replace("**", "").replace("`", ""))
        for run in paragraph.runs:
            set_docx_run_font(run, 10)


def build_docx() -> None:
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    document.add_picture(str(HERO_IMAGE), width=Inches(6.95))
    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("企业 FDE 服务标准文件")
    set_docx_run_font(run, 26, True)
    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("标准化指引 / 对外展示 / 商务条款 / 验收与复用")
    set_docx_run_font(run, 12)
    document.add_page_break()
    add_docx_markdown(document, STANDARD_MD)
    document.add_section(WD_SECTION.NEW_PAGE)
    add_docx_markdown(document, BUSINESS_MD)
    document.save(DOWNLOADS / "fde-enterprise-service-guide-2026-07-15.docx")


def build_pdf() -> None:
    pdfmetrics.registerFont(TTFont("SimHei", str(PDF_FONT)))
    output = DOWNLOADS / "fde-enterprise-service-guide-2026-07-15.pdf"
    document = SimpleDocTemplate(
        str(output),
        pagesize=A4,
        rightMargin=16 * mm,
        leftMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="企业 FDE 服务标准文件",
        author="Toni",
    )
    styles = getSampleStyleSheet()
    base = ParagraphStyle("FDEBase", parent=styles["BodyText"], fontName="SimHei", fontSize=9.5, leading=15, wordWrap="CJK", textColor=colors.HexColor(INK))
    h1 = ParagraphStyle("FDEH1", parent=base, fontSize=20, leading=27, spaceBefore=12, spaceAfter=10, textColor=colors.HexColor(INK))
    h2 = ParagraphStyle("FDEH2", parent=base, fontSize=14, leading=20, spaceBefore=12, spaceAfter=7, textColor=colors.HexColor(ACCENT))
    h3 = ParagraphStyle("FDEH3", parent=base, fontSize=11.5, leading=17, spaceBefore=9, spaceAfter=5)
    quote = ParagraphStyle("FDEQuote", parent=base, leftIndent=8 * mm, textColor=colors.HexColor(MUTED))
    title_style = ParagraphStyle("FDETitle", parent=base, alignment=TA_CENTER, fontSize=28, leading=36, spaceAfter=10)
    subtitle_style = ParagraphStyle("FDESubtitle", parent=base, alignment=TA_CENTER, fontSize=11, leading=18, textColor=colors.HexColor(MUTED))

    story = [
        Spacer(1, 10 * mm),
        Paragraph("企业 FDE 服务标准文件", title_style),
        Paragraph("标准化指引 / 对外展示 / 商务条款 / 验收与复用", subtitle_style),
        Spacer(1, 12 * mm),
    ]
    cover = prepare_photo(HERO_IMAGE, (1500, 950), brightness=0.95, contrast=0.97)
    cover_path = CAMPAIGN / "_fde-pdf-cover.jpg"
    cover.save(cover_path, quality=92)
    from reportlab.platypus import Image as ReportImage

    story.append(ReportImage(str(cover_path), width=178 * mm, height=113 * mm))
    story.append(PageBreak())

    for source in (STANDARD_MD, BUSINESS_MD):
        in_code = False
        table_rows: list[list[str]] = []

        def flush_table() -> None:
            nonlocal table_rows
            if len(table_rows) >= 2:
                normalized = [row for row in table_rows if not all(cell.replace("-", "").replace(":", "").strip() == "" for cell in row)]
                if normalized:
                    table = Table(normalized, repeatRows=1, colWidths=[(178 * mm) / max(1, len(normalized[0]))] * len(normalized[0]))
                    table.setStyle(
                        TableStyle(
                            [
                                ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
                                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                                ("LEADING", (0, 0), (-1, -1), 11),
                                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9E4D9")),
                                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor(LINE)),
                                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                                ("TOPPADDING", (0, 0), (-1, -1), 5),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                            ]
                        )
                    )
                    story.extend([table, Spacer(1, 4 * mm)])
            table_rows = []

        for raw_line in source.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if line.startswith("```"):
                in_code = not in_code
                continue
            if in_code or line == "---":
                continue
            if line.startswith("|"):
                table_rows.append([cell.strip().replace("**", "") for cell in line.strip("|").split("|")])
                continue
            flush_table()
            if not line:
                story.append(Spacer(1, 2.5 * mm))
            elif line.startswith("# "):
                story.append(Paragraph(line[2:], h1))
            elif line.startswith("## "):
                story.append(Paragraph(line[3:], h2))
            elif line.startswith("### "):
                story.append(Paragraph(line[4:], h3))
            elif line.startswith("- "):
                story.append(Paragraph("• " + line[2:].replace("**", "").replace("`", ""), base))
            elif line.startswith("> "):
                story.append(Paragraph(line[2:].replace("**", "").replace("`", ""), quote))
            else:
                story.append(Paragraph(line.replace("**", "").replace("`", ""), base))
        flush_table()
        story.append(PageBreak())

    def decorate_page(canvas, doc) -> None:
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor(LINE))
        canvas.line(16 * mm, 12 * mm, 194 * mm, 12 * mm)
        canvas.setFont("SimHei", 7.5)
        canvas.setFillColor(colors.HexColor(MUTED))
        canvas.drawString(16 * mm, 7.5 * mm, "Toni 企业 FDE")
        canvas.drawRightString(194 * mm, 7.5 * mm, str(doc.page))
        canvas.restoreState()

    document.build(story, onFirstPage=decorate_page, onLaterPages=decorate_page)
    cover_path.unlink(missing_ok=True)


def add_pptx_textbox(slide, x, y, width, height, text, size, color, bold=False, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(PptxInches(x), PptxInches(y), PptxInches(width), PptxInches(height))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.name = FONT_NAME
    run.font.size = PptxPt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*hex_rgb(color))
    return box


def add_slide_background(slide, color: str = BG) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, PptxInches(13.333), PptxInches(7.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(*hex_rgb(color))
    shape.line.fill.background()
    slide.shapes._spTree.remove(shape._element)
    slide.shapes._spTree.insert(2, shape._element)


def build_deck() -> list[Image.Image]:
    presentation = Presentation()
    presentation.slide_width = PptxInches(13.333)
    presentation.slide_height = PptxInches(7.5)
    blank = presentation.slide_layouts[6]
    pdf_pages: list[Image.Image] = []

    def new_slide(background: str = BG):
        slide = presentation.slides.add_slide(blank)
        add_slide_background(slide, background)
        return slide

    def render_pdf_page(title: str, body: list[str], image: Path | None = None, dark: bool = False) -> None:
        page = Image.new("RGB", (1600, 900), INK if dark else BG)
        draw = ImageDraw.Draw(page)
        title_color = PAPER if dark else INK
        body_color = "#C7CBC5" if dark else INK_SOFT
        draw_wrapped(draw, (80, 70), title, font(56, True), title_color, 900, 10)
        y = 200
        for line in body:
            y = draw_wrapped(draw, (90, y), line, font(25), body_color, 820, 12) + 22
        if image:
            photo = prepare_photo(image, (590, 760), brightness=0.94 if not dark else 0.74, contrast=1.0)
            page.paste(photo, (980, 70))
        draw.text((80, 830), "Toni 企业 FDE", font=font(18, True), fill=ACCENT_SOFT if dark else ACCENT)
        pdf_pages.append(page)

    slide = new_slide()
    slide.shapes.add_picture(str(HERO_IMAGE), PptxInches(7.4), 0, width=PptxInches(5.933), height=PptxInches(7.5))
    add_pptx_textbox(slide, 0.72, 0.75, 6.1, 1.0, "企业 FDE", 54, INK, True)
    add_pptx_textbox(slide, 0.72, 2.05, 6.1, 1.2, "进现场，接数据，改流程\n交付生产系统", 30, INK, True)
    add_pptx_textbox(slide, 0.72, 5.8, 5.8, 0.6, "十大模块 / 三周交付 / 两种合作方式", 17, ACCENT, True)
    render_pdf_page("企业 FDE", ["进现场，接数据，改流程，交付生产系统。", "十大模块 / 三周交付 / 两种合作方式"], HERO_IMAGE)

    slide = new_slide(INK)
    add_pptx_textbox(slide, 0.72, 0.7, 11.6, 0.8, "企业不缺“AI 项目”，缺的是能跑的业务系统", 36, PAPER, True)
    points = ["不卖标准课", "不交演示机器人", "不用虚构数据证明效果", "从真实岗位、数据、流程和验收开始"]
    for index, point in enumerate(points):
        add_pptx_textbox(slide, 0.85, 2.0 + index * 1.05, 10.8, 0.55, f"{index + 1:02d}  {point}", 25, ACCENT_SOFT if index == 3 else "#C7CBC5", index == 3)
    render_pdf_page("企业不缺“AI 项目”，缺的是能跑的业务系统", points, dark=True)

    slide = new_slide()
    add_pptx_textbox(slide, 0.72, 0.55, 5.5, 0.7, "十大服务模块", 38, INK, True)
    slide.shapes.add_picture(str(MODULE_IMAGE), PptxInches(7.8), PptxInches(0.25), width=PptxInches(4.95), height=PptxInches(7.0))
    for index, (_, title, _) in enumerate(MODULES):
        column = index % 2
        row = index // 2
        add_pptx_textbox(slide, 0.75 + column * 3.3, 1.45 + row * 1.05, 3.05, 0.72, f"{index + 1:02d}  {title}", 15, INK, True)
    render_pdf_page("十大服务模块", [f"{number}  {title}" for number, title, _ in MODULES], MODULE_IMAGE)

    slide = new_slide()
    slide.shapes.add_picture(str(HERO_IMAGE), PptxInches(6.3), PptxInches(0.4), width=PptxInches(6.5), height=PptxInches(6.7))
    add_pptx_textbox(slide, 0.72, 0.7, 5.2, 0.7, "BI 数据看板", 42, INK, True)
    add_pptx_textbox(slide, 0.72, 1.65, 5.1, 1.0, "先保证数据真实采入\n再谈经营判断", 27, ACCENT, True)
    for index, point in enumerate(["异构接入", "清洗解析", "指标口径", "决策建议", "风险预警"]):
        add_pptx_textbox(slide, 0.85, 3.1 + index * 0.58, 4.5, 0.35, f"{index + 1:02d}  {point}", 18, INK_SOFT, index == 0)
    render_pdf_page("BI 数据看板", ["先保证数据真实采入，再谈经营判断。", "异构接入 / 清洗解析 / 指标口径 / 决策建议 / 风险预警"], HERO_IMAGE)

    slide = new_slide()
    add_pptx_textbox(slide, 0.72, 0.65, 12, 0.7, "客服、CRM 与组织经验", 38, INK, True)
    add_pptx_textbox(slide, 0.72, 1.65, 5.6, 0.8, "智能客服机器人", 29, ACCENT, True)
    add_pptx_textbox(slide, 0.72, 2.45, 5.6, 2.5, "产品说明\n询价与报价\n客户维系与售后\n人工接入监控", 23, INK, True)
    add_pptx_textbox(slide, 7.1, 1.65, 5.3, 0.8, "CRM 客情追踪", 29, ACCENT, True)
    add_pptx_textbox(slide, 7.1, 2.45, 5.3, 2.5, "曝光与线索\n关键人与下一动作\n报价、失单与复购\n跟进数据进入决策", 23, INK, True)
    add_pptx_textbox(slide, 0.72, 6.2, 11.6, 0.4, "经验留在组织，而不是只留在个人手里。", 21, INK_SOFT, True)
    render_pdf_page("客服、CRM 与组织经验", ["产品、报价、客户维系和售后进入可追踪流程。", "曝光、跟进、报价、失单和复购完整记录。"])

    slide = new_slide(INK)
    add_pptx_textbox(slide, 0.72, 0.65, 12, 0.7, "内容生产、团队 Agent 与 B2B2C", 36, PAPER, True)
    columns = [
        ("AIGC 推广与 IP", "热点捕捉\n二创\n审核\n多渠道分发"),
        ("团队 Agent", "岗位分发\n任务编排\n生产队列\n审核发布"),
        ("B2B2C 智能体", "知识沉淀\n检索排序\n工具调用\n顾问接管"),
    ]
    for index, (title, body) in enumerate(columns):
        x = 0.72 + index * 4.18
        add_pptx_textbox(slide, x, 1.75, 3.55, 0.6, title, 24, ACCENT_SOFT, True)
        add_pptx_textbox(slide, x, 2.65, 3.55, 2.7, body, 23, "#C7CBC5", True)
    render_pdf_page("内容生产、团队 Agent 与 B2B2C", ["热点二创与多渠道分发", "岗位 Agent 分发与生产", "专业知识、工具调用与顾问接管"], dark=True)

    slide = new_slide()
    add_pptx_textbox(slide, 0.72, 0.65, 12, 0.7, "项目怎么开始", 40, INK, True)
    steps = [
        ("免费诊断", "线上 60 至 90 分钟，核对问题、材料、岗位和可落地方向。"),
        ("业务流解析", "进入真实流程，找出数据、系统和人工判断的断点。"),
        ("报价组队", "范围、责任、数据、验收、知识产权和费用写入文件。"),
    ]
    for index, (title, body) in enumerate(steps):
        x = 0.72 + index * 4.18
        add_pptx_textbox(slide, x, 1.8, 3.65, 0.8, f"{index + 1:02d}  {title}", 24, ACCENT, True)
        add_pptx_textbox(slide, x, 2.8, 3.5, 2.1, body, 20, INK_SOFT)
    add_pptx_textbox(slide, 0.72, 6.15, 11.5, 0.45, "免费诊断不接生产系统；需要敏感资料时先签保密协议。", 17, MUTED, True)
    render_pdf_page("项目怎么开始", [f"{title}：{body}" for title, body in steps])

    slide = new_slide()
    slide.shapes.add_picture(str(DELIVERY_IMAGE), PptxInches(0), 0, width=PptxInches(13.333), height=PptxInches(4.65))
    add_pptx_textbox(slide, 0.72, 0.4, 7.5, 0.7, "三周跑通约定范围", 40, INK, True)
    for index, (week, title, _, output) in enumerate(WEEKS):
        x = 0.72 + index * 4.18
        add_pptx_textbox(slide, x, 5.0, 3.65, 0.45, f"{week}  {title}", 21, ACCENT, True)
        add_pptx_textbox(slide, x, 5.65, 3.55, 0.9, output, 18, INK, True)
    render_pdf_page("三周跑通约定范围", [f"{week} {title}：{output}" for week, title, _, output in WEEKS], DELIVERY_IMAGE)

    slide = new_slide()
    add_pptx_textbox(slide, 0.72, 0.65, 12, 0.7, "只用非业务 KPI 验收", 40, INK, True)
    for index, (title, body) in enumerate(METRICS):
        column = index % 3
        row = index // 3
        x = 0.72 + column * 4.18
        y = 1.75 + row * 2.25
        add_pptx_textbox(slide, x, y, 3.7, 0.55, title, 25, ACCENT, True)
        add_pptx_textbox(slide, x, y + 0.75, 3.55, 1.0, body, 18, INK_SOFT)
    add_pptx_textbox(slide, 0.72, 6.45, 11.7, 0.4, "收入、利润、成交额、中标率、获客量和转化率不作为单方保证。", 17, MUTED, True)
    render_pdf_page("只用非业务 KPI 验收", [f"{title}：{body}" for title, body in METRICS])

    slide = new_slide()
    add_pptx_textbox(slide, 0.72, 0.65, 12, 0.7, "两种合作方式", 40, INK, True)
    add_pptx_textbox(slide, 0.72, 1.65, 5.5, 0.7, "源码一次性交付", 30, ACCENT, True)
    add_pptx_textbox(slide, 0.72, 2.55, 5.3, 2.7, "源码与部署材料\n接口与数据结构\n运维与异常手册\n交割培训\n可接年度框架与月度支持", 22, INK, True)
    add_pptx_textbox(slide, 7.1, 1.65, 5.4, 0.7, "季度模块交付", 30, ACCENT, True)
    add_pptx_textbox(slide, 7.1, 2.55, 5.1, 2.7, "约定模块与非业务 KPI\n季度交付节奏\n3 至 5 次附带功能\n培训与复盘\n超范围进入变更单", 22, INK, True)
    render_pdf_page("两种合作方式", ["源码一次性交付：掌握系统和交割材料。", "季度模块交付：持续驻场、持续推动使用。"])

    slide = new_slide(INK)
    add_pptx_textbox(slide, 0.72, 0.65, 12, 0.7, "增长飞轮与中枢复用", 38, PAPER, True)
    add_pptx_textbox(slide, 0.72, 1.7, 5.5, 0.6, "企业增长飞轮", 27, ACCENT_SOFT, True)
    add_pptx_textbox(slide, 0.72, 2.5, 5.4, 3.5, "\n".join(ENTERPRISE_FLYWHEEL), 20, "#C7CBC5", True)
    add_pptx_textbox(slide, 7.1, 1.7, 5.3, 0.6, "FDE 中枢复用", 27, ACCENT_SOFT, True)
    add_pptx_textbox(slide, 7.1, 2.5, 5.2, 3.5, "\n".join(REUSE_FLYWHEEL), 20, "#C7CBC5", True)
    render_pdf_page("增长飞轮与中枢复用", ["企业侧决定下一轮业务改什么。", "中枢侧决定下一次交付复用什么。"], dark=True)

    slide = new_slide()
    add_pptx_textbox(slide, 0.72, 0.65, 12, 0.7, "商务边界先写清", 40, INK, True)
    boundaries = [
        "工作说明书是唯一范围依据",
        "第三方费用单独列明",
        "数据、权限、日志和删除有附件",
        "高风险动作由企业授权人员确认",
        "源码、访问权、迁移与停服逐项约定",
        "质保、SLA、变更和终止都有书面规则",
    ]
    for index, item in enumerate(boundaries):
        add_pptx_textbox(slide, 0.85, 1.75 + index * 0.72, 11.2, 0.45, f"{index + 1:02d}  {item}", 21, INK_SOFT, index in (0, 3))
    add_pptx_textbox(slide, 0.72, 6.35, 6.4, 0.45, "下一步：预约免费诊断", 22, ACCENT, True)
    add_pptx_textbox(slide, 8.25, 6.35, 4.0, 0.45, "www.toni.asia/aila", 20, INK, True, PP_ALIGN.RIGHT)
    render_pdf_page("商务边界先写清", boundaries + ["下一步：预约免费诊断"])

    presentation.save(DOWNLOADS / "fde-sales-deck-12p-2026-07-15.pptx")
    return pdf_pages


def build_inventory() -> None:
    inventory = """# FDE 对外交付物清单

## 正式文件

- `public/fde/downloads/fde-enterprise-service-guide-2026-07-15.pdf`
- `public/fde/downloads/fde-enterprise-service-guide-2026-07-15.docx`
- `public/fde/downloads/fde-sales-deck-12p-2026-07-15.pptx`
- `public/fde/downloads/fde-sales-deck-12p-2026-07-15.pdf`
- `public/fde/downloads/fde-one-page-flyer-2026-07-15.pdf`

## 宣传物料

- `public/fde/campaign/fde-wechat-cover-2026-07-15.png`
- `public/fde/campaign/fde-long-poster-modules-2026-07-15.png`
- `public/fde/campaign/fde-long-poster-delivery-2026-07-15.png`
- `public/fde/campaign/fde-commercial-models-2026-07-15.png`
- `public/fde/campaign/fde-growth-flywheels-2026-07-15.png`
- `public/fde/campaign/fde-one-page-flyer-2026-07-15.png`
"""
    (DOCS / "FDE对外交付物清单-2026-07-15.md").write_text(inventory, encoding="utf-8")


def main() -> None:
    CAMPAIGN.mkdir(parents=True, exist_ok=True)
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    build_wechat_cover()
    build_long_modules()
    build_long_delivery()
    build_commercial_poster()
    build_flywheel_poster()
    flyer = build_one_page_flyer()
    flyer.save(CAMPAIGN / "fde-one-page-flyer-2026-07-15.png", quality=96)
    save_pdf_from_images([flyer], DOWNLOADS / "fde-one-page-flyer-2026-07-15.pdf")
    build_docx()
    build_pdf()
    deck_pages = build_deck()
    save_pdf_from_images(deck_pages, DOWNLOADS / "fde-sales-deck-12p-2026-07-15.pdf")
    build_inventory()


if __name__ == "__main__":
    main()
