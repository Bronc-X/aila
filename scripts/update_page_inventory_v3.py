from __future__ import annotations

from copy import copy
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.cell.cell import MergedCell
from openpyxl.styles import Alignment


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def choose_source() -> Path:
    candidates = [
        path
        for path in DOCS.glob("*2026-07-16*.xlsx")
        if "结构重整版" in path.name
        and "working-copy" not in path.name
        and "更新版" not in path.name
        and not path.name.startswith("~$")
    ]
    if not candidates:
        raise FileNotFoundError("找不到用户已保存的结构重整版 Excel")
    return max(candidates, key=lambda path: path.stat().st_mtime)


SOURCE = choose_source()
OUTPUT = SOURCE.with_name(f"{SOURCE.stem}-更新版.xlsx")


def get_sheet(workbook, prefix: str):
    return next(sheet for sheet in workbook.worksheets if sheet.title.startswith(prefix))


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


def set_value(sheet, row: int, column: int, value) -> None:
    cell = writable_cell(sheet, row, column)
    cell.value = value
    cell.alignment = Alignment(wrap_text=True, vertical="top")


def copy_row_style(sheet, source_row: int, target_row: int) -> None:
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
    interface: str,
    position: str,
    copy_type: str,
    current_copy: str,
    user_copy: str,
    note: str,
) -> int:
    row = sheet.max_row + 1
    sheet.append(
        [
            main_interface,
            route,
            interface,
            position,
            copy_type,
            current_copy,
            None,
            user_copy,
            None,
            note,
            None,
        ]
    )
    copy_row_style(sheet, max(5, row - 1), row)
    for column in range(1, sheet.max_column + 1):
        cell = sheet.cell(row, column)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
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
    sheet.append(
        [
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
    )
    copy_row_style(sheet, max(5, row - 1), row)
    for column in range(1, sheet.max_column + 1):
        cell = sheet.cell(row, column)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    return row


def find_row(sheet, column: int, value: str) -> int | None:
    for row in range(5, sheet.max_row + 1):
        if str(sheet.cell(row, column).value or "") == value:
            return row
    return None


def replace_legacy_name(workbook) -> int:
    replacements = 0
    for sheet in workbook.worksheets:
        for row in sheet.iter_rows():
            for cell in row:
                value = cell.value
                if isinstance(value, str) and "八大工具" in value:
                    cell.value = value.replace("八大工具", "AILA 系统")
                    replacements += 1

    main = get_sheet(workbook, "01_")
    set_value(
        main,
        7,
        10,
        "AILA 系统保留一个总入口；模块详情不在宇宙图谱重复铺线。全篇统一使用“AILA 系统”，不再使用旧的工具集合说法",
    )

    routes = get_sheet(workbook, "02_")
    for row in range(5, routes.max_row + 1):
        route = str(routes.cell(row, 4).value or "")
        if route == "/tools" or route.startswith("/tools/"):
            set_value(routes, row, 1, "AILA 系统")
            if route == "/tools":
                set_value(routes, row, 3, "AILA 系统总入口")
                set_value(routes, row, 6, "Agent 模块目录与真实展示入口")

    copies = get_sheet(workbook, "03_")
    row = find_row(copies, 3, "图谱节点：AILA 工具矩阵")
    if row:
        set_value(copies, row, 3, "图谱节点：AILA 系统")
    row = find_row(copies, 3, "工具总入口")
    if row:
        set_value(copies, row, 3, "AILA 系统入口")
    row = find_row(copies, 3, "模块卡：获客中心")
    if row:
        set_value(copies, row, 1, "AILA 系统")
    for row in range(5, copies.max_row + 1):
        route = str(copies.cell(row, 2).value or "")
        if route == "/tools":
            for column in (1, 3):
                value = str(copies.cell(row, column).value or "")
                if "八大工具" in value or "工具总入口" in value:
                    set_value(copies, row, column, value.replace("八大工具", "AILA 系统").replace("工具总入口", "AILA 系统入口"))
        if route == "/spatial":
            value = str(copies.cell(row, 8).value or "")
            if "八大工具" in value:
                set_value(copies, row, 8, value.replace("八大工具", "AILA 系统"))

    structure = get_sheet(workbook, "06_")
    for row in range(5, structure.max_row + 1):
        if str(structure.cell(row, 2).value or "") == "自有平台入口":
            set_value(
                structure,
                row,
                7,
                "不在宇宙里重复绘制 AILA 系统的每个模块；只保留唯一 /tools 入口",
            )
            set_value(
                structure,
                row,
                8,
                "统一命名为 AILA 系统；进入 /tools 后自行选择 Agent 模块",
            )

    evidence = get_sheet(workbook, "07_")
    row = None
    for candidate in range(5, evidence.max_row + 1):
        if str(evidence.cell(candidate, 6).value or "") == "/tools":
            row = candidate
            break
    if row:
        set_value(evidence, row, 2, "AILA 系统")
        set_value(evidence, row, 10, "AILA 系统｜Agent 系统入口")
        set_value(
            evidence,
            row,
            12,
            "宇宙只保留 /tools 一个入口；进入 AILA 系统后自行选择模块",
        )
    return replacements


def update_webinar_logic(workbook) -> int:
    routes = get_sheet(workbook, "02_")
    route_count = 0
    route_copy = {
        "/slides": ("企业宣讲会总入口", "场次索引、主题、案例与展示入口"),
        "/slides/webinar": ("企业主 Webinar", "企业主场宣讲会与 FDE 案例展示"),
        "/slides/d1-morning": ("D1 上午场", "AI 发展、企业认知与案例切入"),
        "/slides/d1-afternoon": ("D1 下午场", "行业场景、现场演示与业务问题"),
        "/slides/d2-morning": ("D2 上午场", "系统入口、岗位协作与降本提效"),
        "/slides/d2-afternoon": ("D2 下午场", "落地工作坊、方案共创与下一步"),
    }
    for row in range(5, routes.max_row + 1):
        route = str(routes.cell(row, 4).value or "")
        if route in route_copy:
            set_value(routes, row, 1, "企业宣讲会")
            set_value(routes, row, 3, route_copy[route][0])
            set_value(routes, row, 6, route_copy[route][1])
            route_count += 1

    copies = get_sheet(workbook, "03_")
    webinar_copy = {
        "/slides": "企业宣讲会\n总入口：/slides\n按场次查看演示、案例与落地内容。",
        "/slides/webinar": "企业主 Webinar\n企业现场、真实案例与 FDE 交付逻辑。",
        "/slides/d1-morning": "D1 上午场\nAI 发展、企业认知与案例切入。",
        "/slides/d1-afternoon": "D1 下午场\n行业场景、现场演示与业务问题。",
        "/slides/d2-morning": "D2 上午场\n系统入口、岗位协作与降本提效。",
        "/slides/d2-afternoon": "D2 下午场\n落地工作坊、方案共创与下一步。",
    }
    copy_count = 0
    for row in range(5, copies.max_row + 1):
        route = str(copies.cell(row, 2).value or "")
        if route in webinar_copy:
            set_value(
                copies,
                row,
                8,
                webinar_copy[route],
            )
            set_value(
                copies,
                row,
                10,
                "宣讲会展示按总入口、场次和主题组织；不并入 FDE 服务流程，也不把场次重复写成项目案例。",
            )
            copy_count += 1
    return route_count + copy_count


def update_lusie(workbook) -> None:
    routes = get_sheet(workbook, "02_")
    for row in range(5, routes.max_row + 1):
        route = str(routes.cell(row, 4).value or "")
        if route == "/toni-universe/lusie":
            set_value(routes, row, 3, "节点档案：Lusie（国家体育总局航模赛事）")
            set_value(
                routes,
                row,
                6,
                "国家体育总局合作赛事平台、概念图、3D 建模、进度、历史、STL",
            )
        elif route == "/work/lusie":
            set_value(routes, row, 3, "Lusie 项目档案（国家体育总局合作）")
            set_value(routes, row, 6, "航模赛事展示与 3D 生产交付链路")
        elif route == "/lusie":
            set_value(routes, row, 1, "Lusie 航模 / 国家体育总局合作")
            set_value(routes, row, 6, "公开赛事展示与 AI 生成两条路径")

    evidence = get_sheet(workbook, "07_")
    row = find_row(evidence, 2, "Lusie")
    if row:
        set_value(
            evidence,
            row,
            4,
            "国家体育总局合作航模赛事展示、概念生成、3D 建模、STL 交付",
        )
        set_value(
            evidence,
            row,
            10,
            "Lusie｜国家体育总局航模赛事与 3D 生产平台",
        )
        set_value(
            evidence,
            row,
            12,
            "核心事实是国家体育总局合作；保留一个宇宙项目入口，详情用真实赛事页面、视频和生成链路证明",
        )


def aggregate_expert_agent_rows(workbook) -> None:
    evidence = get_sheet(workbook, "07_")
    row_17 = find_row(evidence, 2, "微信 Agent")
    row_18 = find_row(evidence, 2, "企业专家 Agent")
    if row_17 is None or row_18 is None:
        return

    combined = [
        "自有/平台",
        "企业微信专家 Agent",
        "2026-06 / 2026-07",
        "Agent-ready 诊断、垂直样板、客户访谈、MVP 启动；专家资料、策略、训练日历、执行控制台",
        "/toni-universe/expert-agent",
        "/work/expert-agent",
        "截图 + PRD",
        "D:\\Toni\\code\\微信agent\\agent-ready-diagnostic-before-fix.png；launch-pack；PRD；D:\\Toni\\code\\专家大模型\\*.png；企业专家 Agent 平台 PRD",
        "待确认公开",
        "企业微信专家 Agent｜从诊断、样板到执行控制台",
        "微信是入口，专家 Agent 是能力层；两条记录合并为一个可展示项目",
        "收到最终名称和公开边界后接入站内；不再拆成两个重复项目",
    ]
    for column, value in enumerate(combined, start=1):
        set_value(evidence, row_17, column, value)
    evidence.delete_rows(row_18, 1)
    evidence.auto_filter.ref = f"A4:L{evidence.max_row}"


def insert_evidence_row(sheet, row: int, values: list[str]) -> int:
    sheet.insert_rows(row, 1)
    copy_row_style(sheet, max(5, row - 1), row)
    for column, value in enumerate(values, start=1):
        set_value(sheet, row, column, value)
    return row


def add_new_evidence(workbook) -> None:
    evidence = get_sheet(workbook, "07_")
    remove_row = find_row(evidence, 1, "移除")
    if remove_row is None:
        remove_row = evidence.max_row + 1

    case_rows = [
        [
            "企业案例",
            "深圳跨境询盘到报价 Agent",
            "2026-07-15",
            "B2B 询盘、需求结构化、知识检索、产品与供应验证、报价、CRM 回写",
            "/toni-universe/fde-cases/cross-border",
            "/work/fde-case-library.html#crossborder",
            "完整 HTML 案例 + 嵌入工作台",
            "C:\\Users\\Administrator\\Documents\\Codex\\2026-06-29\\bidagent\\fde-case-library.html#crossborder",
            "已跑通 / 待接入站内",
            "深圳跨境询盘到报价 Agent｜从询盘到报价",
            "企业真实询盘与 Agent 生产链路证据",
            "昨晚已跑通；先作为企业案例展示，不重复十大模块说明",
        ],
        [
            "企业案例",
            "深圳移民公司 AI 中控",
            "2026-07-15",
            "内容生产、企业微信询盘、顾问预评估、签约办案、客户案件门户、老板经营中控",
            "/toni-universe/fde-cases/immigration-control",
            "/work/fde-case-library.html#immigration",
            "完整 HTML 案例 + 嵌入工作台",
            "C:\\Users\\Administrator\\Documents\\Codex\\2026-06-29\\bidagent\\fde-case-library.html#immigration",
            "已跑通 / 待接入站内",
            "深圳移民公司 AI 中控｜从询盘到案件经营",
            "企业微信、案件状态与老板中控的完整链路证据",
            "昨晚已跑通；先作为企业案例展示，不重复十大模块说明",
        ],
    ]
    for values in case_rows:
        insert_evidence_row(evidence, remove_row, values)
        remove_row += 1

    first_personal = None
    for row in range(5, evidence.max_row + 1):
        if str(evidence.cell(row, 1).value or "") in {"个人陪跑", "企业陪跑"}:
            first_personal = row
            break
    if first_personal is None:
        first_personal = evidence.max_row + 1
    insert_evidence_row(
        evidence,
        first_personal,
        [
            "近期陪跑",
            "mophro",
            "2026-07-16",
            "项目资料、界面截图、录屏与交付范围待补",
            "/toni-universe/mophro",
            "/work/mophro",
            "待补",
            "待用户提供项目资料、截图与录屏",
            "占位 / 待补媒体",
            "mophro｜近期陪跑项目",
            "近期陪跑项目占位，暂不归入已完成案例",
            "收到资料后补主题、负责范围、截图、录屏和公开边界",
        ],
    )
    evidence.auto_filter.ref = f"A4:L{evidence.max_row}"


def add_copy_rows(workbook) -> None:
    copies = get_sheet(workbook, "03_")
    append_copy_row(
        copies,
        main_interface="作品与项目",
        route="/work/fde-case-library.html#crossborder",
        interface="近期企业案例：深圳跨境询盘到报价 Agent",
        position="项目卡",
        copy_type="项目文案",
        current_copy="已跑通",
        user_copy="深圳跨境询盘到报价 Agent\n企业真实询盘 → 结构化需求 → 检索与验证 → 报价与 CRM 回写。\n案例展示：/work/fde-case-library.html#crossborder",
        note="来自 FDE 企业实战案例库；作为已跑通案例展示，不重复十大模块说明。",
    )
    append_copy_row(
        copies,
        main_interface="作品与项目",
        route="/work/fde-case-library.html#immigration",
        interface="近期企业案例：深圳移民公司 AI 中控",
        position="项目卡",
        copy_type="项目文案",
        current_copy="已跑通",
        user_copy="深圳移民公司 AI 中控\n内容生产 → 企业微信询盘 → 顾问预评估 → 签约办案 → 客户查询与老板中控。\n案例展示：/work/fde-case-library.html#immigration",
        note="来自 FDE 企业实战案例库；作为已跑通案例展示，不重复十大模块说明。",
    )
    append_copy_row(
        copies,
        main_interface="作品与项目",
        route="/toni-universe/mophro",
        interface="图谱节点：mophro",
        position="节点详情",
        copy_type="项目文案",
        current_copy="待搭建",
        user_copy="mophro\n近期陪跑项目占位。\n项目资料、截图、录屏和交付范围待补。\n节点：/toni-universe/mophro\n项目：/work/mophro",
        note="用户已确认新增近期陪跑项目；资料补齐前只保留占位，不标为已完成案例。",
    )


def add_routes(workbook) -> None:
    routes = get_sheet(workbook, "02_")
    existing = {
        str(routes.cell(row, 4).value or "")
        for row in range(5, routes.max_row + 1)
    }
    planned = [
        (
            "作品与项目",
            "/work",
            "FDE 企业实战案例：深圳跨境询盘到报价 Agent",
            "/work/fde-cases/cross-border",
            "L2",
            "从真实 B2B 询盘到报价与 CRM 回写",
            "案例详情",
            "公开展示",
            "/work/fde-case-library.html#crossborder",
            "已完成案例库；后续接入 AILA 作品页。",
        ),
        (
            "作品与项目",
            "/work",
            "FDE 企业实战案例：深圳移民公司 AI 中控",
            "/work/fde-cases/immigration-control",
            "L2",
            "从企业微信询盘到案件经营中控",
            "案例详情",
            "公开展示",
            "/work/fde-case-library.html#immigration",
            "已完成案例库；后续接入 AILA 作品页。",
        ),
        (
            "作品与项目",
            "/toni-universe",
            "项目节点：mophro",
            "/toni-universe/mophro",
            "L1",
            "近期陪跑项目占位",
            "计划中的项目节点",
            "待补媒体",
            "/work/mophro",
            "收到资料、截图和录屏后再补完整项目页。",
        ),
        (
            "作品与项目",
            "/work",
            "近期陪跑项目：mophro",
            "/work/mophro",
            "L2",
            "项目资料、界面和交付范围待补",
            "计划中的项目详情",
            "待补媒体",
            "/contact",
            "未补媒体前不进入已完成案例。",
        ),
    ]
    for row in planned:
        if row[3] in existing:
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
        existing.add(row[3])
    routes.auto_filter.ref = f"A4:K{routes.max_row}"


def main() -> None:
    workbook = load_workbook(SOURCE)
    legacy_replacements = replace_legacy_name(workbook)
    webinar_updates = update_webinar_logic(workbook)
    update_lusie(workbook)
    aggregate_expert_agent_rows(workbook)
    add_new_evidence(workbook)
    add_copy_rows(workbook)
    add_routes(workbook)

    for sheet in workbook.worksheets:
        sheet.sheet_view.zoomScale = 85
        sheet.sheet_view.zoomScaleNormal = 85
        sheet.page_setup.orientation = "landscape"
        sheet.page_setup.fitToWidth = 1
        sheet.page_margins.left = 0.25
        sheet.page_margins.right = 0.25
        sheet.page_margins.top = 0.5
        sheet.page_margins.bottom = 0.5

    workbook.active = workbook.sheetnames.index("01_主界面总览")
    workbook.save(OUTPUT)

    check = load_workbook(OUTPUT, read_only=True, data_only=False)
    print(f"source: {SOURCE}")
    print(f"output: {OUTPUT}")
    print(f"legacy_replacements: {legacy_replacements}")
    print(f"webinar_updates: {webinar_updates}")
    print(f"copy_rows: {check['03_文案明细'].max_row - 4}")
    print(f"route_rows: {check['02_路由层级'].max_row - 4}")
    print(f"evidence_rows: {check['07_项目证据与新增扫描'].max_row - 4}")
    check.close()


if __name__ == "__main__":
    main()
