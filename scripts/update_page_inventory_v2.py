from __future__ import annotations

from copy import copy
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.cell.cell import MergedCell
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def source_workbook() -> Path:
    candidates = [
        path
        for path in DOCS.glob("AILA-*.xlsx")
        if "2026-07-16" in path.name and "结构重整版" not in path.name
    ]
    if not candidates:
        raise FileNotFoundError("找不到用户已修改的 2026-07-16 Excel")
    return max(candidates, key=lambda path: path.stat().st_mtime)


SOURCE = source_workbook()
OUTPUT = SOURCE.with_name(f"{SOURCE.stem}-结构重整版.xlsx")

HEADER_FILL = PatternFill("solid", fgColor="5F8178")
SECTION_FILL = PatternFill("solid", fgColor="EEE8DE")
EDIT_FILL = PatternFill("solid", fgColor="FFF2CC")
WARN_FILL = PatternFill("solid", fgColor="FCE4D6")
OK_FILL = PatternFill("solid", fgColor="E2F0D9")
THIN_GRAY = Side(style="thin", color="D9D4CA")


def get_sheet(workbook, prefix: str):
    return next(sheet for sheet in workbook.worksheets if sheet.title.startswith(prefix))


def clean(value) -> str:
    if value is None:
        return ""
    return str(value).replace("\\n", "\n")


def set_wrap(cell, vertical: str = "top") -> None:
    if isinstance(cell, MergedCell):
        return
    cell.alignment = Alignment(wrap_text=True, vertical=vertical)


def writable_cell(sheet, row: int, column: int):
    cell = sheet.cell(row, column)
    if not isinstance(cell, MergedCell):
        return cell
    for merged_range in sheet.merged_cells.ranges:
        if (
            merged_range.min_row <= row <= merged_range.max_row
            and merged_range.min_col <= column <= merged_range.max_col
        ):
            return sheet.cell(merged_range.min_row, merged_range.min_col)
    return cell


def find_row(sheet, route: str, interface: str) -> int | None:
    for row in range(5, sheet.max_row + 1):
        if clean(sheet.cell(row, 2).value) == route and clean(sheet.cell(row, 3).value) == interface:
            return row
    return None


def update_copy(sheet, route: str, interface: str, *, new_copy: str | None = None, note: str | None = None) -> bool:
    row = find_row(sheet, route, interface)
    if row is None:
        return False
    if new_copy is not None:
        copy_cell = writable_cell(sheet, row, 8)
        copy_cell.value = new_copy
        set_wrap(copy_cell)
    if note is not None:
        note_cell = writable_cell(sheet, row, 10)
        note_cell.value = note
        set_wrap(note_cell)
    return True


def update_route_issue(sheet, route: str, interface: str, note: str) -> bool:
    row = find_row(sheet, route, interface)
    if row is None:
        return False
    note_cell = writable_cell(sheet, row, 10)
    note_cell.value = note
    set_wrap(note_cell)
    return True


def copy_row_style(sheet, source_row: int, target_row: int) -> None:
    if source_row > sheet.max_row:
        return
    sheet.row_dimensions[target_row].height = sheet.row_dimensions[source_row].height
    for column in range(1, sheet.max_column + 1):
        source = sheet.cell(source_row, column)
        target = sheet.cell(target_row, column)
        if source.has_style:
            target._style = copy(source._style)
        if source.number_format:
            target.number_format = source.number_format
        if source.alignment:
            target.alignment = copy(source.alignment)
        if source.protection:
            target.protection = copy(source.protection)


def append_copy_row(
    sheet,
    *,
    main_interface: str,
    route: str,
    module: str,
    position: str,
    copy_type: str,
    current_copy: str,
    user_copy: str,
    note: str,
) -> int:
    row = sheet.max_row + 1
    values = [
        main_interface,
        route,
        module,
        position,
        copy_type,
        current_copy,
        None,
        user_copy,
        None,
        note,
        None,
    ]
    sheet.append(values)
    copy_row_style(sheet, 5, row)
    for column in range(1, 12):
        set_wrap(sheet.cell(row, column))
    sheet.cell(row, 8).fill = EDIT_FILL
    sheet.cell(row, 10).fill = EDIT_FILL
    return row


def append_route_row(
    sheet,
    *,
    main_interface: str,
    parent_route: str,
    module: str,
    route: str,
    level: str,
    theme: str,
    page_type: str,
    access: str,
    destination: str,
    issue: str,
) -> int:
    row = sheet.max_row + 1
    values = [
        main_interface,
        parent_route,
        module,
        route,
        level,
        theme,
        page_type,
        access,
        destination,
        issue,
        None,
    ]
    sheet.append(values)
    copy_row_style(sheet, 5, row)
    for column in range(1, 12):
        set_wrap(sheet.cell(row, column))
    return row


def add_validation(sheet, cell_range: str, formula: str) -> None:
    validation = DataValidation(type="list", formula1=formula, allow_blank=True)
    sheet.add_data_validation(validation)
    validation.add(cell_range)


def setup_new_sheet(sheet, title: str, description: str, headers: list[str], widths: list[int]) -> None:
    sheet.sheet_view.zoomScale = 85
    sheet.sheet_view.zoomScaleNormal = 85
    sheet.freeze_panes = "A5"
    sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    sheet.cell(1, 1).value = title
    sheet.cell(1, 1).font = Font(size=16, bold=True, color="FFFFFF")
    sheet.cell(1, 1).fill = HEADER_FILL
    sheet.cell(1, 1).alignment = Alignment(vertical="center")
    sheet.row_dimensions[1].height = 28
    sheet.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(headers))
    sheet.cell(2, 1).value = description
    sheet.cell(2, 1).font = Font(size=10, color="666666")
    sheet.cell(2, 1).alignment = Alignment(wrap_text=True, vertical="center")
    sheet.row_dimensions[2].height = 32
    for column, header in enumerate(headers, start=1):
        cell = sheet.cell(4, column)
        cell.value = header
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = Border(bottom=THIN_GRAY)
        sheet.column_dimensions[cell.column_letter].width = widths[column - 1]
    sheet.row_dimensions[4].height = 34
    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.fitToWidth = 1
    sheet.page_margins.left = 0.25
    sheet.page_margins.right = 0.25
    sheet.page_margins.top = 0.5
    sheet.page_margins.bottom = 0.5


def append_data_row(sheet, values: list[str], *, edit_columns: tuple[int, ...] = ()) -> None:
    row = sheet.max_row + 1
    sheet.append(values)
    for column in range(1, len(values) + 1):
        cell = sheet.cell(row, column)
        set_wrap(cell)
        cell.border = Border(bottom=THIN_GRAY)
        if column in edit_columns:
            cell.fill = EDIT_FILL
    if row % 2 == 0:
        for column in range(1, len(values) + 1):
            if column not in edit_columns:
                sheet.cell(row, column).fill = SECTION_FILL


def update_existing_sheets(workbook) -> dict[str, int]:
    main = get_sheet(workbook, "01_")
    routes = get_sheet(workbook, "02_")
    copies = get_sheet(workbook, "03_")
    guide = get_sheet(workbook, "00_")

    guide["B5"] = "2026-07-16（用户文案修订版 / 结构重整版）"
    guide["C5"] = "以用户已修改的 H/J 为基础；本轮不读取、不改写文案状态列。"
    guide["B6"] = "12 个"
    guide["C6"] = "按业务系统和一级入口分组。"
    guide["B7"] = "95 个当前界面类型 + 8 个计划新增项目页"
    guide["C7"] = "当前路由与计划新增路由分开标注，不把未搭建页面伪装成已上线。"
    guide["B8"] = "H/J 文案与备注"
    guide["C8"] = "本轮只处理 03_文案明细的 H 列和 J 列；G/I 等状态列保留原样。"
    guide["B9"] = "33 个建议宇宙节点"
    guide["C9"] = "核心 1 + 服务流程 5 + 业务模块 10 + 合作模式 2 + 项目证据 15。"
    guide["B10"] = "项目证据"
    guide["C10"] = "新增 07_项目证据与新增扫描，逐项记录截图、视频、来源路径和是否可公开。"
    guide["B11"] = "重复内容原则"
    guide["C11"] = "宇宙图谱负责索引；FDE 主页只保留摘要；节点页只讲自己的主题；项目页只讲项目证据。"
    guide["B12"] = "项目上线门槛"
    guide["C12"] = "没有真实截图或视频的项目只能标为待补媒体，不进入已完成案例。"
    guide["B13"] = "最新案例范围"
    guide["C13"] = "近两个月按本机 D:\\Toni\\code 真实项目、Git 记录和资产目录扫描；待公开项目单独标注。"

    main["D5"] = "33 个建议宇宙节点 + /aila + /aila/print-loading-animation"
    main["F5"] = "企业 FDE 总入口：十大业务模块、服务流程、合作模式、项目证据与平台入口"
    main["J5"] = "宇宙图谱只做导航；详细内容按唯一归属分配，禁止节点之间重复讲同一件事"
    main["D6"] = "现有项目详情 + 8 个计划新增项目详情"
    main["F6"] = "自有项目、企业与个人案例、近两个月新增项目；每个项目必须有真实图文或视频"
    main["J6"] = "删除闭门训练系统、JobPath、LLM + Obsidian、私有项目档案；新增项目先进入证据表"
    main["J7"] = "八大工具保留一个总入口；模块详情不在宇宙图谱重复铺线"
    main["J9"] = "Lusie 是项目入口；宇宙图谱只保留一个项目链接，不再拆成多个重复入口"
    main["J10"] = "Now 只保留近况与证据，不承担 FDE 服务说明"
    main["J12"] = "归档实验，不与正式宇宙首页并列承接同一套导航"

    route_updates = [
        ("/", "企业 FDE 总页", "FDE 主页只保留总览、模块索引、流程索引、合作模式摘要；详细内容进入节点页。"),
        ("/、/toni-universe", "节点档案：企业 FDE", "核心节点只讲 FDE 总定位；不重复展开十模块、流程和商业条款。"),
        ("/、/toni-universe", "节点档案：闭门训练系统", "已从主图谱移出；不作为最新案例，不再新增入口。"),
        ("/、/toni-universe", "节点档案：源码交割", "建议与季度模块交付合并为“合作模式”板块；两个模式在同一页比较，避免重复解释。"),
        ("/、/toni-universe", "节点档案：季度模块交付", "建议与源码交割合并为“合作模式”板块；保留两种模式的差异，不单独重复 FDE 流程。"),
        ("/、/toni-universe", "节点档案：AILA 工具矩阵", "只保留一个平台入口，进入 /tools；工具用户自行选择模块。"),
        ("/、/toni-universe", "节点档案：Lusie", "项目节点进入 /work/lusie；项目详情必须优先展示截图、视频、生成链路和交付结果。"),
        ("/work", "作品总页", "作品页按自有项目、企业/个人案例、最新案例分组；不再用解释型副标重复说明 FDE。"),
        ("/work", "闭门训练系统", "移出主导航和最新案例；保留历史记录即可。"),
        ("/tools", "八大工具总入口", "只作为工具首页；宇宙图谱最多保留一个返回入口，不把每个工具重复铺成项目节点。"),
    ]
    route_issue_count = 0
    for route, interface, note in route_updates:
        if update_route_issue(routes, route, interface, note):
            route_issue_count += 1

    copy_updates = [
        (
            "/、/toni-universe",
            "宇宙首页",
            "TONI\nTONI // TONI GALAXY\n作品｜工具｜陪跑｜关于 / 联系",
            "顶部只保留品牌和四个主出口；FDE 业务名放入图谱核心，不在导航副标重复。",
        ),
        (
            "/、/toni-universe",
            "宇宙首页",
            "除了返回全局，不要有其他提示",
            "删除解释型操作说明；交互用首次出现的轻提示承接，不占固定文案位。",
        ),
        (
            "/、/toni-universe",
            "宇宙首页",
            "精简这几个图标，文案可以保留",
            "保留个人轨道入口；图标承担识别，文案不再重复介绍项目。",
        ),
        (
            "/toni-universe/fde",
            "图谱节点：企业 FDE",
            "FORWARD DEPLOYED ENGINEERING\n10 个业务模块 · 基础项目 3 周交付，复杂范围按项目延展至 5 周\n进现场，接数据，改流程，交付生产系统。\n标签：业务现场｜数据管道｜生产交付\n节点档案：/toni-universe/fde\n进入 FDE 总页：/aila",
            "把“3—5 周”改成基础项目与复杂范围的关系，避免与三周交付标准互相打架；节点页只讲 FDE 总定位。",
        ),
        (
            "/toni-universe/diagnose",
            "图谱节点：免费诊断",
            "FREE DIAGNOSIS\n企业业务问题 · 典型材料 · 关键岗位\n产出：优先级、可落地方向、是否进入业务流解析。\n节点档案：/toni-universe/diagnose",
            "服务流程节点保留；/aila 只显示阶段标题和产出，不再复制整段详情。",
        ),
        (
            "/toni-universe/transform",
            "图谱节点：快速交付",
            "THREE-WEEK DELIVERY\nW1 接入首版 · W2 打磨评测 · W3 跑通交割\n真实资料、数据和系统进入首版；异常路径、评测和交割在同一条流程完成。\n节点档案：/toni-universe/transform",
            "修正英文和语义；这页只讲周期、动作和交付物。",
        ),
        (
            "/aila",
            "企业 FDE",
            "企业 FDE\n进现场，接数据，改流程，交付生产系统。",
            "Hero 只承担身份和方向；十大模块、交付流程、合作模式分别只保留索引与 CTA。",
        ),
        (
            "/aila",
            "企业 FDE",
            "高净值客户 B2B2C 智能体\n沉淀专业知识，连接顾问服务、客户记录与业务工具。\n律师与保险｜移民留学｜咨询与地产｜顾问接管｜身心灵与堪舆\nBM25 + Rerank + Vector RAG",
            "十个模块中的第十项只讲适用对象、知识与服务边界；技术方法只出现一次。",
        ),
        (
            "/aila",
            "企业 FDE",
            "合并到交付流程索引：诊断 → 业务流解析 → 报价组队 → 三周交付 → 迭代飞轮",
            "原“售前服务节奏”与图谱节点重复；主页面只保留阶段导航，不再复制节点详情。",
        ),
        (
            "/work",
            "作品总页",
            "WORK ARCHIVE / DELIVERY EVIDENCE\n已上线产品与真实项目证据",
            "首页按项目分组，不再使用“把想法推到可打开”等解释型副标。",
        ),
        (
            "/work",
            "自有项目：Cosic",
            "Product\n桌面音乐系统｜理解场景、整理歌单、控制播放。\n查看项目档案｜/work/cosic",
            "删除“颠覆推荐算法”等过度承诺，改为具体产品动作。",
        ),
        (
            "/work",
            "自有项目：智能招标智能体",
            "Product\n本地招标工作台｜拉取标讯、拆解文件、调用企业资料、核对强制条款。\n查看项目档案｜/work/bid-agent",
            "把业务动作写清楚，不使用泛化的“智能化”描述。",
        ),
        (
            "/work",
            "自有项目：Lotus × Toni",
            "Open source\nAgent Operating Layer｜规则、技能、质量门禁和项目启动协议。\n查看项目档案｜/work/lotus",
            "删除“全球最热门资源库”等无法证明的表述，保留可验证的系统职责。",
        ),
        (
            "/work",
            "自有项目：AntiAnxiety",
            "Experiment\n个人健康状态系统｜训练、恢复、反馈和行动提醒。\n查看项目档案｜/work/antianxiety",
            "删除“东半球首个”等宣传式判断，保留产品边界和真实体验。",
        ),
        (
            "/work",
            "自有项目：Lusie",
            "Production\n航模赛事与 3D 生产平台｜赛事展示、概念生成、STL 交付。\n查看项目档案｜/work/lusie",
            "不写“颠覆传统赛事”；用真实页面、赛事入口和生成链路证明项目。",
        ),
        (
            "/work",
            "企业陪跑项目：MoviePainter",
            "电影海报聚合平台｜正在升级为导演台，围绕创作者技能和作品生产建立持续使用路径。",
            "只保留项目现状与方向，不重复 FDE 方法说明。",
        ),
        (
            "/work",
            "企业陪跑项目：JobPath",
            "移出主导航；保留历史资产，不进入最新案例和宇宙图谱。",
            "用户已明确删除；从主入口、最新案例和项目节点同时移除。",
        ),
        (
            "/work",
            "自有：免安装小龙虾",
            "硬件 + 轻量 IDE + speaking coding\n不改使用习惯，直插直拔；重点展示运行方式与数据隐私边界。",
            "保留为候选项目，接入前必须补真实硬件图或运行视频。",
        ),
        (
            "/work",
            "企业陪跑项目：量化策略分析",
            "信号分析｜候选筛选｜风险提示\n只展示已验证的产品界面和结果阅读方式，不公开策略核心。",
            "不把结果包装成投资承诺；项目页只展示可公开证据。",
        ),
        (
            "/work",
            "企业陪跑项目：全国门店管理系统",
            "头部咨询顾问公司项目｜门店填报、总部汇总、顾问复盘接入同一条可检查链路。\n2026.01 FDE 案例",
            "保留项目事实和时间，不再增加泛化方法论。",
        ),
        (
            "/work",
            "企业陪跑项目：电商贸易 RPA",
            "Workflow\n固定步骤、输入输出可控、异常位置可追踪；优先用工作流承接稳定动作。",
            "以运行证据为主，不重复 AILA 工具矩阵的内容。",
        ),
        (
            "/work",
            "个人陪跑项目：LLM + Obsidian",
            "移出主导航；保留历史记录，不进入宇宙图谱和最新案例。",
            "用户已明确删除。",
        ),
        (
            "/work",
            "近期案例：私有项目档案",
            "删除该占位项目；用真实项目名称和媒体替代。",
            "禁止用无名占位案例填充最新案例区。",
        ),
        (
            "/tools",
            "工具总入口",
            "八大工具\n获客｜销售｜验证｜经营｜行政｜客服｜海报案例｜内容案例\n入口：/tools",
            "八大工具只保留一个总入口；用户进入后自行选择模块。",
        ),
        (
            "/tools/acquisition",
            "文案矩阵",
            "移入小红书自动二创案例页；工具总入口不重复展示同一套内容生产线。",
            "避免同一内容在宇宙、/tools、/tools/acquisition 三处重复出现。",
        ),
        (
            "/tools/activity-plan",
            "海报方案助手案例",
            "删除重复 Hero；保留真实截图、四类交付物和项目证据。",
            "这页是作品案例，不再写成方法论介绍页。",
        ),
        (
            "/now",
            "Now",
            "自有全功能项目 6 个｜B 端 AI 赋能 2 年｜企业 Agent 群 20+｜陪跑企业与个人案例 60+｜NVIDIA AI 认证",
            "数字和“首批”类表述需有证据；页面只做近况，不承担 FDE 总说明。",
        ),
        (
            "/spatial",
            "空间首页",
            "欢迎来到 Toni 的主页\n企业案例 / FDE 十大模块｜作品档案｜八大工具｜联系",
            "旧空间实验不再复制宇宙首页完整导航；建议归档或只保留实验入口。",
        ),
        (
            "/contact",
            "联系页",
            "Toni / Enterprise FDE\n只聊具体的工作场景和需求。",
            "统一身份，删除“AI workflow companion”模糊定位。",
        ),
        (
            "/contact",
            "联系页",
            "先看现场｜快速 MVP｜下放至真实场景",
            "保留三句原则，但不要再配解释型副标。",
        ),
        (
            "/pet/taiga",
            "Taiga 房间",
            "我叫 Taiga，来自西伯利亚，是一只西森猫~\n有什么问题我帮你解决",
            "用户点名要保留西伯利亚森林猫等角色细节。",
        ),
        (
            "/pet/taiga",
            "Taiga 房间",
            "我有这些能力：\n拆问题、写代码、改文案都可以。\n一句话也能先变成图。\n产品判断、Agent 流程，我可以陪你推。\n把问题丢给我。",
            "压缩气泡数量，保留角色性格，不再堆“万能 AI”式能力说明。",
        ),
    ]
    copy_update_count = 0
    for route, interface, new_copy, note in copy_updates:
        if update_copy(copies, route, interface, new_copy=new_copy, note=note):
            copy_update_count += 1

    # New project copy rows. G/I are intentionally left blank for the user.
    new_copy_rows = [
        (
            "作品与项目",
            "/toni-universe/dewu-image",
            "图谱节点：得物生图模型",
            "节点详情",
            "项目文案",
            "待搭建",
            "得物生图模型\n商品上身图背景合成 Agent｜批量处理、背景匹配、质检报告、单张与 ZIP 交付。\n节点：/toni-universe/dewu-image\n项目：/work/dewu-image",
            "近两个月新增；必须使用真实工作台截图和处理结果，不写成泛化“AI 生图”。",
        ),
        (
            "作品与项目",
            "/toni-universe/bid-agent",
            "图谱节点：招标智能体项目",
            "节点详情",
            "项目文案",
            "待搭建",
            "招标智能体\n招标文件、评分规则、强制条款、企业资料和标书输出进入一个工作台。\n节点：/toni-universe/bid-agent\n项目：/work/bid-agent",
            "与“智能招投标”业务模块分开：模块讲服务能力，项目讲真实工作台证据。",
        ),
        (
            "作品与项目",
            "/toni-universe/kemo",
            "图谱节点：Kemo",
            "节点详情",
            "项目文案",
            "待搭建",
            "Kemo\n访谈录音 → 转写 → 术语复核 → 研究备忘录与公众号文章。\n节点：/toni-universe/kemo\n项目：/work/kemo",
            "使用 Kemo 真实产品视觉和工作流截图；不重复团队 Agent 模块的说明。",
        ),
        (
            "作品与项目",
            "/toni-universe/weld-vision",
            "图谱节点：焊缝视觉识别",
            "节点详情",
            "项目文案",
            "待补媒体",
            "焊缝视觉识别\n3D 视觉检测与焊缝质量识别项目。\n节点：/toni-universe/weld-vision\n项目：/work/weld-vision",
            "目前扫描到需求文档，未发现真实截图或视频；补媒体前不得标为已完成案例。",
        ),
        (
            "作品与项目",
            "/toni-universe/video-platform",
            "图谱节点：图生视频平台",
            "节点详情",
            "项目文案",
            "待确认公开",
            "图生视频平台\n四视图上传、分镜、产品一致性约束、视频生成与后期交付。\n节点：/toni-universe/video-platform\n项目：/work/video-platform",
            "近两个月有真实工作流和基线截图；先确认是否作为公开案例。",
        ),
        (
            "作品与项目",
            "/toni-universe/wechat-agent",
            "图谱节点：微信 Agent",
            "节点详情",
            "项目文案",
            "待确认公开",
            "微信 Agent\n诊断评分、垂直样板、客户访谈和 MVP 启动工作台。\n节点：/toni-universe/wechat-agent\n项目：/work/wechat-agent",
            "有 PRD、启动包和诊断截图；先确认项目归属和对外名称。",
        ),
        (
            "作品与项目",
            "/toni-universe/expert-agent",
            "图谱节点：企业专家 Agent",
            "节点详情",
            "项目文案",
            "待确认公开",
            "企业专家 Agent\n把专家资料、策略、训练日历和执行控制台组织成可运行的专家模型平台。\n节点：/toni-universe/expert-agent\n项目：/work/expert-agent",
            "有真实界面和 PRD；先确认是否与 FDE 核心业务合并展示。",
        ),
        (
            "作品与项目",
            "/toni-universe/violinmaster",
            "图谱节点：ViolinMaster",
            "节点详情",
            "项目文案",
            "待纳入最新案例",
            "ViolinMaster\n练习录音、曲谱理解、教师反馈与练习诊断工作台。\n节点：/toni-universe/violinmaster\n项目：/work/violinmaster",
            "已有真实桌面截图；作为自有项目展示，不与智能问答模块重复。",
        ),
        (
            "作品与项目",
            "/toni-universe/xhs-automation",
            "图谱节点：小红书自动化工具",
            "节点详情",
            "项目文案",
            "待纳入最新案例",
            "小红书自动化工具\n选题、素材、笔记草稿、质量检查和发布确认。\n节点：/toni-universe/xhs-automation\n项目：/work/xhs-automation",
            "已有仓库截图和案例页素材；宇宙只保留项目入口，工具页负责具体案例。",
        ),
    ]
    for row in new_copy_rows:
        append_copy_row(
            copies,
            main_interface=row[0],
            route=row[1],
            module=row[2],
            position=row[3],
            copy_type=row[4],
            current_copy=row[5],
            user_copy=row[6],
            note=row[7],
        )

    # Mark existing copy rows that must leave the public navigation without touching G/I.
    removal_rows = [
        ("/work", "企业陪跑项目：JobPath"),
        ("/work", "个人陪跑项目：LLM + Obsidian"),
        ("/work", "近期案例：私有项目档案"),
        ("/work/training-system", "2026 闭门课训练系统"),
    ]
    for route, interface in removal_rows:
        row = find_row(copies, route, interface)
        if row is not None:
            copies.cell(row, 8).value = "移出主导航；保留历史资产，不进入宇宙图谱和最新案例。"
            copies.cell(row, 10).value = "用户已明确删除或移出；G/I 状态列不改。"
            copies.cell(row, 8).fill = EDIT_FILL
            copies.cell(row, 10).fill = EDIT_FILL
            set_wrap(copies.cell(row, 8))
            set_wrap(copies.cell(row, 10))

    return {
        "copy_updates": copy_update_count,
        "route_updates": route_issue_count,
        "copy_rows_added": len(new_copy_rows),
    }


def append_planned_routes(workbook) -> int:
    routes = get_sheet(workbook, "02_")
    planned = [
        (
            "作品与项目",
            "/",
            "项目节点：得物生图模型",
            "/toni-universe/dewu-image",
            "L1",
            "商品上身图背景合成 Agent",
            "计划中的项目节点",
            "待搭建",
            "/work/dewu-image",
            "需新增页面；先补站内媒体与项目详情。",
        ),
        (
            "作品与项目",
            "/",
            "项目节点：招标智能体项目",
            "/toni-universe/bid-agent",
            "L1",
            "招标文件、评分规则、企业资料和标书工作台",
            "计划中的项目节点",
            "待搭建",
            "/work/bid-agent",
            "与智能招投标业务节点分开，避免能力与证据重复。",
        ),
        (
            "作品与项目",
            "/",
            "项目节点：Kemo",
            "/toni-universe/kemo",
            "L1",
            "访谈录音到研究备忘录与公众号文章",
            "计划中的项目节点",
            "待确认公开",
            "/work/kemo",
            "有真实产品视觉；需确认对外项目名称和归属。",
        ),
        (
            "作品与项目",
            "/",
            "项目节点：焊缝视觉识别",
            "/toni-universe/weld-vision",
            "L1",
            "3D 视觉检测与焊缝质量识别",
            "计划中的项目节点",
            "待补媒体",
            "/work/weld-vision",
            "当前只有需求文档，没有截图或视频，禁止当作已完成案例。",
        ),
        (
            "作品与项目",
            "/",
            "项目节点：图生视频平台",
            "/toni-universe/video-platform",
            "L1",
            "产品一致性、分镜、视频生成与后期交付",
            "计划中的项目节点",
            "待确认公开",
            "/work/video-platform",
            "本机有基线截图和工作流资产；需确认是否公开。",
        ),
        (
            "作品与项目",
            "/",
            "项目节点：微信 Agent",
            "/toni-universe/wechat-agent",
            "L1",
            "Agent-ready 诊断、垂直样板与 MVP 启动",
            "计划中的项目节点",
            "待确认公开",
            "/work/wechat-agent",
            "本机有 PRD、启动包和截图；需确认项目归属。",
        ),
        (
            "作品与项目",
            "/",
            "项目节点：企业专家 Agent",
            "/toni-universe/expert-agent",
            "L1",
            "专家资料、策略、训练日历与执行控制台",
            "计划中的项目节点",
            "待确认公开",
            "/work/expert-agent",
            "有真实界面和 PRD；需确认是否并入 FDE 展示。",
        ),
        (
            "作品与项目",
            "/",
            "项目节点：ViolinMaster",
            "/toni-universe/violinmaster",
            "L1",
            "练习录音、曲谱理解、教师反馈与诊断",
            "计划中的项目节点",
            "待纳入最新案例",
            "/work/violinmaster",
            "已有站内截图，可作为自有项目证据。",
        ),
        (
            "作品与项目",
            "/",
            "项目节点：小红书自动化工具",
            "/toni-universe/xhs-automation",
            "L1",
            "选题、素材、草稿、质检与发布确认",
            "计划中的项目节点",
            "待纳入最新案例",
            "/work/xhs-automation",
            "已有仓库截图和案例页素材。",
        ),
        (
            "作品与项目",
            "/",
            "建议统一页：合作模式",
            "/toni-universe/commercial-models",
            "L1",
            "源码一次性交付与季度模块交付",
            "计划中的聚合节点",
            "待重构",
            "/aila#commercial",
            "建议将 source-buyout 与 quarterly-delivery 收敛到同一页，页面内比较两种模式。",
        ),
    ]
    existing_routes = {clean(routes.cell(row, 4).value) for row in range(5, routes.max_row + 1)}
    added = 0
    for row in planned:
        if row[3] in existing_routes:
            continue
        append_route_row(
            routes,
            main_interface=row[0],
            parent_route=row[1],
            module=row[2],
            route=row[3],
            level=row[4],
            theme=row[5],
            page_type=row[6],
            access=row[7],
            destination=row[8],
            issue=row[9],
        )
        existing_routes.add(row[3])
        added += 1
    routes["A2"] = f"共 {routes.max_row - 4} 条路由/界面记录：95 条当前界面 + {added} 条计划新增或收敛记录。"
    routes["A2"].alignment = Alignment(wrap_text=True, vertical="center")
    return added


def create_structure_sheet(workbook) -> None:
    if "06_宇宙图谱结构" in workbook.sheetnames:
        del workbook["06_宇宙图谱结构"]
    sheet = workbook.create_sheet("06_宇宙图谱结构")
    headers = [
        "层级",
        "内容域",
        "唯一职责",
        "宇宙入口",
        "主页面",
        "页面应该讲什么",
        "明确不再讲什么",
        "当前决策",
        "验收标准",
    ]
    widths = [12, 22, 28, 28, 24, 56, 52, 26, 38]
    setup_new_sheet(
        sheet,
        "宇宙图谱内容归属与去重规则",
        "这张表是结构真源：同一事实只保留一个主归属；其他页面只做索引，不再复制完整说明。",
        headers,
        widths,
    )
    rows = [
        [
            "核心",
            "企业 FDE",
            "说明我们做什么、服务什么、怎样进入项目",
            "/toni-universe/fde",
            "/aila",
            "身份、边界、10 个模块、流程索引、合作模式摘要",
            "不重复每个模块和每个流程节点的完整细节",
            "保留核心节点与 FDE 总页",
            "用户看完能理解 FDE 主业务和下一步入口",
        ],
        [
            "服务",
            "交付流程",
            "解释一次项目从诊断到交割的顺序与产出",
            "/toni-universe/diagnose → analyze → quote → transform → deliver",
            "/aila#delivery",
            "5 个阶段标题、每阶段一个动作、一个产出",
            "不再在十大模块卡和项目页重复三周交付说明",
            "5 个节点保留；主页只做索引",
            "每个阶段有独立动作和独立交付物",
        ],
        [
            "能力",
            "十大业务模块",
            "展示企业 FDE 能承接的 10 类业务",
            "/toni-universe/[module]",
            "/aila#modules",
            "模块名称、解决的业务问题、可交付边界",
            "不把客户案例、平台功能和交付流程混进模块描述",
            "10 个节点全部保留",
            "每个模块可单独进入，内容之间无重复段落",
        ],
        [
            "合作",
            "两套商业模式",
            "解释源码交付与季度模块交付的差异",
            "/toni-universe/commercial-models",
            "/aila#commercial",
            "适用对象、交付物、周期、变更和后续服务",
            "不重复诊断、业务流解析和三周交付",
            "建议从两个节点收敛为一个比较页",
            "两种模式差异一眼可见，条款有唯一出处",
        ],
        [
            "证据",
            "自有项目",
            "展示自己做过并有真实媒体的产品和平台",
            "/toni-universe/[project]",
            "/work",
            "项目目标、真实界面、运行链路、结果和入口",
            "不再用项目页讲 FDE 方法论或泛化行业判断",
            "Lusie、Lotus、Cosic、AntiAnxiety、ViolinMaster、小红书、图生视频等",
            "每个项目至少 1 张真实截图或 1 段视频",
        ],
        [
            "证据",
            "企业与个人案例",
            "展示服务项目与陪跑项目的具体结果",
            "/toni-universe/[case]",
            "/work",
            "项目现场、处理对象、媒体证据、负责范围和结果",
            "不把案例再次写成十大模块介绍",
            "问卷、爆品、海报、得物、招标、焊缝等按证据状态进入",
            "有名称、有项目主题、有媒体、有可公开边界",
        ],
        [
            "平台",
            "自有平台入口",
            "把可体验的平台引导到唯一首页",
            "/toni-universe/aila-platform",
            "/tools",
            "平台名称、模块目录、访问方式和真实展示入口",
            "不在宇宙里重复绘制八大工具的每个模块",
            "AILA 只保留一个 /tools 入口",
            "用户点击后能在工具首页自行选择",
        ],
        [
            "平台",
            "Lusie",
            "作为一个完整项目展示赛事与 3D 生产链路",
            "/toni-universe/lusie",
            "/work/lusie",
            "赛事展示、概念生成、任务进度、历史和 STL 交付",
            "不把 Showcase 的每个内部页面全部复制到宇宙图谱",
            "宇宙只放一个项目入口",
            "项目页有截图/视频，展示入口与工作台入口清楚",
        ],
        [
            "个人",
            "Taiga / 联系",
            "保留个人识别和联系，不占用 FDE 内容层",
            "/pet/taiga /contact",
            "/contact",
            "角色彩蛋、联系渠道、合作 CTA",
            "不再用个人页重复企业 FDE 说明",
            "保留独立轨道",
            "入口轻、内容短、可返回宇宙",
        ],
        [
            "移除",
            "历史/重复内容",
            "清理不再承担主入口职责的页面",
            "JobPath / LLM + Obsidian / 私有项目 / 闭门训练系统",
            "/work",
            "保留历史资产或内部记录",
            "不进入最新案例，不进入宇宙主图谱",
            "从主导航移除，避免占位和重复",
            "首页和图谱不再出现这些项目",
        ],
    ]
    for row in rows:
        append_data_row(sheet, row, edit_columns=(7, 8))
    sheet.auto_filter.ref = f"A4:I{sheet.max_row}"


def create_evidence_sheet(workbook) -> None:
    if "07_项目证据与新增扫描" in workbook.sheetnames:
        del workbook["07_项目证据与新增扫描"]
    sheet = workbook.create_sheet("07_项目证据与新增扫描")
    headers = [
        "分类",
        "项目",
        "近两月依据",
        "项目主题",
        "宇宙节点",
        "主入口",
        "真实媒体",
        "媒体来源",
        "公开状态",
        "建议对外文案",
        "与 FDE 的关系",
        "下一步",
    ]
    widths = [14, 22, 18, 42, 30, 26, 24, 72, 18, 56, 42, 42]
    setup_new_sheet(
        sheet,
        "项目证据、媒体资产与近两个月新增扫描",
        "只把有真实截图/视频/可核对资料的项目进入公开案例；没有媒体的项目保留在待补清单，不制造完成感。",
        headers,
        widths,
    )
    rows = [
        [
            "自有平台",
            "AILA / 八大工具",
            "2026-07",
            "获客、销售、验证、经营、行政、客服与案例展示",
            "/toni-universe/aila-platform",
            "/tools",
            "截图",
            "D:\\Toni\\code\\aila\\public\\tools-showcase\\*.webp",
            "已接入",
            "AILA 工具矩阵｜八大工具总入口",
            "FDE 的平台资产层",
            "宇宙只保留 /tools 一个入口",
        ],
        [
            "自有项目",
            "Lusie",
            "2026-06 / 2026-07",
            "航模赛事展示、概念生成、3D 建模、STL 交付",
            "/toni-universe/lusie",
            "/work/lusie",
            "截图 + 视频",
            "D:\\Toni\\code\\aila\\public\\lusie\\*；/print-loading-animation/*",
            "已接入",
            "Lusie｜赛事展示与 3D 生产链路",
            "生产链路与交付证据",
            "保留一个宇宙项目入口",
        ],
        [
            "自有项目",
            "Lotus × Toni",
            "2026-06 / 2026-07",
            "规则、技能、质量门禁、项目启动与验证",
            "/toni-universe/lotus",
            "/work/lotus",
            "截图",
            "D:\\Toni\\code\\aila\\public\\brand\\toni-lotus\\*",
            "已接入",
            "Lotus × Toni｜Agent Operating Layer",
            "FDE 的工程方法资产",
            "只讲系统证据，不重复 FDE 流程",
        ],
        [
            "自有项目",
            "Cosic",
            "2026-05 / 2026-06",
            "桌面音乐系统、场景理解、歌单和播放控制",
            "/toni-universe/cosic",
            "/work/cosic",
            "截图",
            "D:\\Toni\\code\\aila\\public\\now\\cosic-*.png",
            "已接入",
            "Cosic｜桌面音乐系统",
            "产品化与复杂运行环境证据",
            "项目页只讲产品动作",
        ],
        [
            "自有项目",
            "AntiAnxiety",
            "2026-05",
            "训练、恢复、状态、反馈和行动提醒",
            "/toni-universe/antianxiety",
            "/work/antianxiety",
            "截图",
            "D:\\Toni\\code\\aila\\public\\now\\antianxiety-*.png",
            "已接入",
            "AntiAnxiety｜个人健康状态系统",
            "连续状态与反馈闭环证据",
            "删除宣传式首创表述",
        ],
        [
            "自有项目",
            "ViolinMaster",
            "2026-06 / 2026-07",
            "练习录音、曲谱理解、教师反馈、诊断工作台",
            "/toni-universe/violinmaster",
            "/work/violinmaster",
            "截图",
            "D:\\Toni\\code\\aila\\public\\now\\violinmaster-desktop.png；D:\\Toni\\code\\violinmaster",
            "待纳入最新案例",
            "ViolinMaster｜音乐教授模型工作台",
            "专家模型与可复核反馈证据",
            "新增项目页后再接入宇宙",
        ],
        [
            "自有项目",
            "小红书自动化工具",
            "2026-06 / 2026-07",
            "选题、素材、草稿、质量检查、发布确认",
            "/toni-universe/xhs-automation",
            "/work/xhs-automation",
            "截图",
            "D:\\Toni\\code\\aila\\public\\now\\auto-red-book-github.png；/public/tools-showcase/xhs-matrix-editorial-hero.webp",
            "待纳入最新案例",
            "小红书自动化工具｜内容生产与审核",
            "团队 Agent 与内容生产证据",
            "工具页与宇宙页只保留各自职责",
        ],
        [
            "企业案例",
            "得物生图模型",
            "2026-06",
            "商品上身图背景合成、批量处理、质检与 ZIP 交付",
            "/toni-universe/dewu-image",
            "/work/dewu-image",
            "截图",
            "D:\\Toni\\code\\得物生图\\dewu-liquid-home-zh-final.png；v3/v4 处理结果；deliverables",
            "已确认新增 / 待接入站内",
            "得物生图模型｜商品图背景合成与批量质检",
            "真实企业生产链路证据",
            "新增项目页并复制精选媒体到 AILA public",
        ],
        [
            "自有/平台",
            "Kemo",
            "2026-05 / 2026-06",
            "访谈音频、转写、术语复核、研究备忘录、公众号文章",
            "/toni-universe/kemo",
            "/work/kemo",
            "视觉资产 + 产品界面",
            "D:\\Toni\\code\\kemo\\Kemo.AI\\public\\kemo-key-visual.png；Kemo.AI/src",
            "已确认新增 / 待接入站内",
            "Kemo｜从访谈录音到研究交付",
            "知识、术语、复核和内容交付证据",
            "确认项目对外名称和媒体组合",
        ],
        [
            "企业案例",
            "招标智能体",
            "2026-05 / 2026-07",
            "招标文件、评分规则、强制条款、企业资料与标书输出",
            "/toni-universe/bid-agent",
            "/work/bid-agent",
            "截图 + 文档",
            "D:\\Toni\\code\\aila\\public\\now\\bid-data-management-desktop.png；D:\\Toni\\code\\招标智能体\\docs",
            "已接入项目页 / 节点待新增",
            "招标智能体｜投标资料与标书工作台",
            "智能招投标模块的真实项目证据",
            "模块节点与项目节点分开",
        ],
        [
            "企业案例",
            "焊缝视觉识别",
            "2026-06",
            "3D 视觉检测、焊缝质量识别、现场验收",
            "/toni-universe/weld-vision",
            "/work/weld-vision",
            "暂无",
            "D:\\Toni\\code\\焊缝视觉模型识别\\焊缝视觉检测工具需求文档.md",
            "待补媒体",
            "焊缝视觉识别｜3D 视觉检测与质量识别",
            "工业现场与视觉检测候选案例",
            "补真实截图或视频后再进入已完成案例",
        ],
        [
            "自有/平台",
            "图生视频平台",
            "2026-06",
            "四视图、产品一致性、分镜、视频生成、后期交付",
            "/toni-universe/video-platform",
            "/work/video-platform",
            "截图",
            "D:\\Toni\\code\\图生视频平台\\storyboard-*.png；settings-screen-check.png；baseline 文档",
            "待确认公开",
            "图生视频平台｜产品一致性与分镜生产链",
            "视频生产与 Harness 约束证据",
            "确认对外名称和公开边界",
        ],
        [
            "自有/平台",
            "微信 Agent",
            "2026-06",
            "Agent-ready 诊断、垂直样板、客户访谈、MVP 启动",
            "/toni-universe/wechat-agent",
            "/work/wechat-agent",
            "截图 + PRD",
            "D:\\Toni\\code\\微信agent\\agent-ready-diagnostic-before-fix.png；launch-pack；PRD",
            "待确认公开",
            "微信 Agent｜从诊断到垂直样板",
            "企业 Agent 落地与诊断证据",
            "确认项目归属与名称",
        ],
        [
            "自有/平台",
            "企业专家 Agent",
            "2026-06 / 2026-07",
            "专家资料、策略、训练日历、执行控制台",
            "/toni-universe/expert-agent",
            "/work/expert-agent",
            "截图 + PRD",
            "D:\\Toni\\code\\专家大模型\\*.png；企业专家 Agent 平台 PRD",
            "待确认公开",
            "企业专家 Agent｜资料、策略与执行控制台",
            "FDE 知识底座与 Agent 生产证据",
            "确认是否并入企业 FDE 展示",
        ],
        [
            "企业案例",
            "问卷决策系统",
            "2026-04 / 现有",
            "问卷回收、统计口径、洞察与报告",
            "/toni-universe/survey-decision-system",
            "/work/survey-decision-system",
            "截图",
            "D:\\Toni\\code\\aila\\public\\cases\\media__1775491662965.jpg",
            "已接入",
            "问卷决策系统｜从回收到报告",
            "BI 与流程自动化证据",
            "保留原版确认文案",
        ],
        [
            "企业案例",
            "爆品筛查雷达",
            "2026-04 / 现有",
            "电商内容筛查、规则过滤、人工复核候选池",
            "/toni-universe/ecommerce-product-radar",
            "/work/ecommerce-product-radar",
            "截图",
            "D:\\Toni\\code\\aila\\public\\cases\\media__1775491662974.png",
            "已接入",
            "爆品筛查雷达｜从内容样本到候选池",
            "竞品/内容与数据管道证据",
            "保留原版确认文案",
        ],
        [
            "企业案例",
            "商业海报工坊",
            "2026-04 / 现有",
            "商品图、场景、尺寸与批量物料",
            "/toni-universe/commercial-poster-workshop",
            "/work/commercial-poster-workshop",
            "截图",
            "D:\\Toni\\code\\aila\\public\\cases\\media__1775491663001.png；/public/tools-showcase/commercial-poster-workshop.webp",
            "已接入",
            "商业海报工坊｜批量物料生产",
            "AIGC 与生产交付证据",
            "删除重复方法论副标",
        ],
        [
            "个人陪跑",
            "MoviePainter",
            "2026-05",
            "电影海报风格生图与导演台方向",
            "不单独进宇宙",
            "/work",
            "截图",
            "D:\\Toni\\code\\aila\\public\\now\\moviepainter-*.png",
            "保留在案例区",
            "MoviePainter｜电影海报生成与创作者工作台",
            "AIGC 项目陪跑证据",
            "不再拆成重复 FDE 节点",
        ],
        [
            "个人陪跑",
            "Sparkooo",
            "2026-05",
            "宠物防走失二维码、联系与传播链路",
            "不单独进宇宙",
            "/work",
            "截图",
            "D:\\Toni\\code\\aila\\public\\now\\sparkooo-qr-generator.png",
            "保留在案例区",
            "Sparkooo｜宠物防走失入口",
            "轻量产品与传播链路证据",
            "保留真实界面",
        ],
        [
            "企业陪跑",
            "GROUD",
            "2026-05",
            "中俄物流订单、节点、角色和状态",
            "不单独进宇宙",
            "/work",
            "截图",
            "D:\\Toni\\code\\aila\\public\\now\\groud-logistics-home.jpg",
            "保留在案例区",
            "GROUD｜跨境物流管理平台",
            "业务对象和状态流转证据",
            "补项目时间与负责范围",
        ],
        [
            "企业陪跑",
            "AlphaPai RPA Agent",
            "2026-05",
            "PRD、执行文档、知识库材料与业务讨论",
            "不单独进宇宙",
            "/work",
            "截图",
            "D:\\Toni\\code\\aila\\public\\now\\alphapai-rpa-agent-docs.jpg",
            "保留在案例区",
            "AlphaPai RPA Agent｜从讨论到执行文档",
            "知识与流程交付证据",
            "补项目媒体说明",
        ],
        [
            "企业陪跑",
            "全国门店管理系统",
            "2026-01 / 既有",
            "门店填报、总部汇总、顾问复盘",
            "不单独进宇宙",
            "/work",
            "截图",
            "D:\\Toni\\code\\aila\\public\\cases\\toni\\5.1.png",
            "保留在案例区",
            "全国门店管理系统｜填报、汇总与复盘",
            "企业 FDE 既有案例",
            "保留 2026.01 时间标识",
        ],
        [
            "移除",
            "JobPath / LLM + Obsidian / 私有项目档案 / 闭门训练系统",
            "用户明确移出",
            "历史资产，不作为最新案例",
            "不进入宇宙",
            "不进入主入口",
            "无",
            "原有资料保留",
            "移出",
            "不写入首页、图谱和最新案例",
            "已从公开结构移除",
            "避免占位和内容重复",
        ],
    ]
    for row in rows:
        append_data_row(sheet, row, edit_columns=(9, 10, 11, 12))
    sheet.auto_filter.ref = f"A4:L{sheet.max_row}"
    add_validation(sheet, f"I5:I{sheet.max_row}", '"已接入,已确认新增 / 待接入,待纳入最新案例,待确认公开,待补媒体,保留在案例区,移出"')
    sheet.conditional_formatting.add(
        f"I5:I{sheet.max_row}",
        FormulaRule(formula=['I5="待补媒体"'], fill=WARN_FILL),
    )
    sheet.conditional_formatting.add(
        f"I5:I{sheet.max_row}",
        FormulaRule(formula=['I5="已接入"'], fill=OK_FILL),
    )


def add_issue_rows(workbook) -> None:
    issues = get_sheet(workbook, "05_")
    rows = [
        [
            "P0",
            "/、/toni-universe",
            "信息架构",
            "同一段 FDE 流程、模块或商业内容在主图谱、/aila、节点页重复出现",
            "当前文案明细已出现重复风险",
            "用户浏览时无法判断哪个页面是真正内容归属",
            "按 06_宇宙图谱结构执行唯一归属；主页只做索引",
            "未处理",
            "本轮先写入 Excel，后续改源码",
        ],
        [
            "P0",
            "/work 与 /toni-universe",
            "项目证据",
            "新增项目没有统一的截图/视频门槛",
            "得物、Kemo、图生视频等已有资产；焊缝目前只有需求文档",
            "没有媒体的项目会制造虚假完成感",
            "按 07_项目证据与新增扫描逐项补媒体；缺媒体不发布",
            "未处理",
            "用户明确要求所有项目有真实图文",
        ],
        [
            "P1",
            "/toni-universe/source-buyout、quarterly-delivery",
            "重复入口",
            "两套商业模式分别占节点，但主页面也重复解释",
            "内容有差异，但当前结构没有统一比较页",
            "商业信息分散",
            "收敛到 /toni-universe/commercial-models，保留两个模式卡",
            "未处理",
            "只保留一处条款真源",
        ],
        [
            "P1",
            "/work",
            "最新案例",
            "JobPath、LLM + Obsidian、私有项目档案、闭门训练系统仍出现在旧清单",
            "用户已要求移出",
            "旧项目稀释最新案例",
            "从主导航、宇宙节点和最新案例同时移除",
            "未处理",
            "历史资产不删除，只退出公开主结构",
        ],
        [
            "P1",
            "/work/weld-vision",
            "媒体缺失",
            "焊缝视觉识别目前只有需求文档",
            "未发现截图、视频或可公开结果",
            "无法形成作品展示",
            "补一张真实工作台/结果截图或一段现场视频后再上线",
            "未处理",
            "严禁用占位图替代",
        ],
    ]
    for row in rows:
        append_data_row(issues, row, edit_columns=(8, 9))
    add_validation(issues, f"H5:H{issues.max_row}", '"未处理,修改中,已确认,已完成,已处理,暂不处理"')


def extend_copy_validations(workbook) -> None:
    copies = get_sheet(workbook, "03_")
    add_validation(copies, f"G5:G{copies.max_row}", '"保留,精简,重写,删除,待确认"')
    add_validation(copies, f"I5:I{copies.max_row}", '"未处理,修改中,已确认,已完成,已处理,暂不处理"')
    for row in range(5, copies.max_row + 1):
        set_wrap(copies.cell(row, 8))
        set_wrap(copies.cell(row, 10))


def finalize_formatting(workbook) -> None:
    for sheet in workbook.worksheets:
        sheet.sheet_view.zoomScale = 85
        sheet.sheet_view.zoomScaleNormal = 85
        sheet.page_setup.orientation = "landscape"
        sheet.page_setup.fitToWidth = 1
        sheet.page_margins.left = 0.25
        sheet.page_margins.right = 0.25
        sheet.page_margins.top = 0.5
        sheet.page_margins.bottom = 0.5


def main() -> None:
    workbook = load_workbook(SOURCE)
    update_result = update_existing_sheets(workbook)
    planned_route_count = append_planned_routes(workbook)
    create_structure_sheet(workbook)
    create_evidence_sheet(workbook)
    add_issue_rows(workbook)
    extend_copy_validations(workbook)
    finalize_formatting(workbook)
    workbook.active = workbook.sheetnames.index("01_主界面总览")
    workbook.save(OUTPUT)

    check = load_workbook(OUTPUT, read_only=True, data_only=False)
    summary = {
        "source": str(SOURCE),
        "output": str(OUTPUT),
        "sheets": check.sheetnames,
        "copy_rows": check["03_文案明细"].max_row - 4,
        "route_rows": check["02_路由层级"].max_row - 4,
        "project_evidence_rows": check["07_项目证据与新增扫描"].max_row - 4,
        "structure_rows": check["06_宇宙图谱结构"].max_row - 4,
        "issue_rows": check["05_问题清单"].max_row - 4,
        "copy_updates": update_result["copy_updates"],
        "route_updates": update_result["route_updates"],
        "copy_rows_added": update_result["copy_rows_added"],
        "planned_routes_added": planned_route_count,
    }
    check.close()
    for key, value in summary.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
