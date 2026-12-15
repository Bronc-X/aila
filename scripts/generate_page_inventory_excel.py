from __future__ import annotations

import json
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT_DATE = "2026-07-16"
OUTPUT = ROOT / "docs" / f"AILA-页面路由与文案总表-{SNAPSHOT_DATE}.xlsx"
UNIVERSE_PATH = ROOT / "data" / "toni-universe.json"

COLORS = {
    "ink": "1F2937",
    "muted": "667085",
    "accent": "B7791F",
    "accent_light": "FFF3D6",
    "warm": "FAF9F6",
    "white": "FFFFFF",
    "line": "E5E1D8",
    "edit": "FFF2CC",
    "ok": "E2F0D9",
    "warn": "FCE4D6",
    "info": "DDEBF7",
}

THIN = Side(style="thin", color=COLORS["line"])


def read_universe():
    return json.loads(UNIVERSE_PATH.read_text(encoding="utf-8"))


def route_preview(route: str) -> str:
    route = route.split("、")[0]
    if "[" in route or route.startswith("http"):
        return ""
    return f"http://localhost:3420{route}"


def add_sheet(
    wb: Workbook,
    name: str,
    title: str,
    subtitle: str,
    headers: list[str],
    rows: list[list],
    widths: list[float],
    tab_color: str,
):
    ws = wb.create_sheet(name)
    ws.sheet_properties.tabColor = tab_color
    ws.sheet_view.showGridLines = False
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    title_cell = ws.cell(1, 1, title)
    title_cell.font = Font(name="Microsoft YaHei", size=18, bold=True, color=COLORS["white"])
    title_cell.fill = PatternFill("solid", fgColor=COLORS["ink"])
    title_cell.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 34

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(headers))
    subtitle_cell = ws.cell(2, 1, subtitle)
    subtitle_cell.font = Font(name="Microsoft YaHei", size=10, color=COLORS["muted"])
    subtitle_cell.fill = PatternFill("solid", fgColor=COLORS["warm"])
    subtitle_cell.alignment = Alignment(vertical="center")
    ws.row_dimensions[2].height = 28

    for column, header in enumerate(headers, start=1):
        cell = ws.cell(4, column, header)
        cell.font = Font(name="Microsoft YaHei", size=10, bold=True, color=COLORS["white"])
        cell.fill = PatternFill("solid", fgColor=COLORS["accent"])
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(bottom=THIN)
    ws.row_dimensions[4].height = 30

    for row_index, values in enumerate(rows, start=5):
        for column, value in enumerate(values, start=1):
            cell = ws.cell(row_index, column, value)
            cell.font = Font(name="Microsoft YaHei", size=10, color=COLORS["ink"])
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
            if row_index % 2 == 0:
                cell.fill = PatternFill("solid", fgColor=COLORS["warm"])
        ws.row_dimensions[row_index].height = 54

    for index, width in enumerate(widths, start=1):
        ws.column_dimensions[chr(64 + index)].width = width

    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:{chr(64 + len(headers))}{4 + len(rows)}"
    return ws


def copy_row(
    main: str,
    route: str,
    interface: str,
    position: str,
    copy_type: str,
    current_copy: str,
    action: str = "待确认",
    status: str = "未处理",
    note: str = "",
):
    return [
        main,
        route,
        interface,
        position,
        copy_type,
        current_copy,
        action,
        "",
        status,
        note,
        route_preview(route),
    ]


def make_main_interfaces():
    return [
        ["M01", "宇宙首页与 FDE", "/", "28 个节点档案 + /aila + /aila/print-loading-animation", 31, "企业 FDE 总入口、独立节点档案、十大模块、交付节奏与商业模式", "节点档案、作品、工具、联系、Taiga、Lusie", "正式首页 / 核心业务", "P0", "FDE 口述标准、独立节点档案和下载物料已同步，请逐条验收文案"],
        ["M02", "作品与项目", "/work", "12 个 /work/[slug] 项目详情", 13, "自有项目、陪跑案例、近期交付和项目证据", "项目详情、外部产品站、联系", "正式作品集", "P0", "保留已确认原版文案，逐条核对新增文案"],
        ["M03", "八大工具", "/tools", "6 个工作台 + 2 个案例页", 9, "获客、销售、验证、经营、行政、客服、海报、小红书", "登录、Slides、各工具模块", "工具演示与案例", "P0", "先修假按钮、模拟上传与硬编码数据"],
        ["M04", "课程 Deck", "/slides", "Webinar + D1/D2 四场", 6, "企业 AI 认知、案例、工具实操和商业转化", "5 套 Deck", "课程演示", "P1", "大量数字与强销售文案需事实复核"],
        ["M05", "Lusie 航模", "/lusie", "16 个 Showcase + 12 个 AI 工作台界面", 29, "赛事展示、航模概念图、3D 建模与 STL 交付", "Showcase、AI 工作台", "独立产品系统", "P0", "下载资源、子路由和文案需统一"],
        ["M06", "Now", "/now", "无独立子路由", 1, "当前项目、服务、背书和项目证据", "联系、作品证据", "个人展示页", "P1", "需要确定是动态近况还是完整个人首页"],
        ["M07", "旧作品集", "/portfolio", "页面内 AILA / Antios / QuantMAx", 1, "旧版企业工具、iOS 产品和量化实验", "联系、GitHub", "旧档案", "P2", "访问码不是安全鉴权"],
        ["M08", "旧空间首页", "/spatial", "Canvas 内 4 个入口", 1, "作品、工具、陪跑、联系的空间导航实验", "work、tools、training、contact、Taiga", "旧交互实验", "P2", "与正式宇宙首页功能重复"],
        ["M09", "联系", "/contact", "无站内子界面", 1, "业务现场、联系渠道与 Lotus 开源入口", "Email、GitHub、二维码", "正式联系页", "P0", "需要统一为企业 FDE 身份"],
        ["M10", "Taiga", "/pet/taiga", "聊天与生图状态", 1, "西伯利亚森林猫 Agent 互动房间", "返回宇宙", "个人彩蛋 / 功能页", "P1", "保留角色细节，压缩解释型气泡"],
        ["M11", "登录", "/login", "邀请码 + 业务资料两步", 1, "工具访问权限和用户资料", "tools、slides 或 next", "访问控制", "P0", "错误和同步状态需清楚"],
        ["M12", "T0 预习包", "/ai-pm-prep", "页面内视频、工具、API、作业锚点", 1, "Agent Coding 课前准备", "外部课程与工具链接", "课程专题", "P1", "内容较长，适合改成清单型页面"],
    ]


def make_route_rows(universe):
    rows = []

    def add(main, parent, name, route, level, theme, nature, access, target, issue=""):
        rows.append([main, parent, name, route, level, theme, nature, access, target, issue, route_preview(route)])

    add("宇宙首页与 FDE", "—", "企业 FDE 宇宙图谱", "/、/toni-universe", "L1", "企业 FDE 关系图谱", "三维导航首页", "公开", "各节点目标页", "两个 URL 为同一界面")
    add("宇宙首页与 FDE", "/", "企业 FDE 总页", "/aila", "L2", "十大业务模块、五层底座、服务节奏、非业务 KPI、两种合作方式、双飞轮与商务边界", "业务展示页", "公开", "/contact、/、下载文件", "")
    add("宇宙首页与 FDE", "/aila", "图生 3D 等待动画", "/aila/print-loading-animation", "L3", "长任务等待动画", "媒体档案", "公开", "/aila", "保留为作品素材档案")

    node_natures = {
        "core": "核心节点档案",
        "delivery": "交付节点档案",
        "capability": "业务节点档案",
        "commercial": "商业节点档案",
        "proof": "项目关系档案",
    }
    for node in universe["nodes"]:
        route = f"/toni-universe/{node['id']}"
        if node.get("href"):
            target = f"{node['href']}（主入口）"
        elif node["layer"] == "core":
            target = "/aila"
        else:
            target = "关联节点、/contact"
        add(
            "宇宙首页与 FDE",
            "/、/toni-universe",
            f"节点档案：{node['title']}",
            route,
            "L2",
            node["summary"],
            node_natures[node["layer"]],
            "公开",
            target,
            "",
        )

    work_routes = [
        ("作品总页", "/work", "自有项目、陪跑、近期案例、项目档案"),
        ("问卷决策系统", "/work/survey-decision-system", "问卷、统计、洞察、报告"),
        ("爆品筛查雷达", "/work/ecommerce-product-radar", "电商内容筛查与候选池"),
        ("商业海报工坊", "/work/commercial-poster-workshop", "商业素材批量生产"),
        ("AILA 项目档案", "/work/aila", "企业工具矩阵"),
        ("Antios", "/work/antios", "健康状态运行时"),
        ("QuantMAx", "/work/quantmax", "量化信号产品实验"),
        ("闭门训练系统", "/work/training-system", "课程与企业路线图"),
        ("Lusie 项目档案", "/work/lusie", "航模生产与交付链路"),
        ("Lotus × Toni", "/work/lotus", "Agent Operating Layer"),
        ("Cosic", "/work/cosic", "桌面音乐系统"),
        ("AntiAnxiety", "/work/antianxiety", "个人健康管理闭环"),
        ("智能招标智能体", "/work/bid-agent", "投标资料与标书工作台"),
    ]
    for index, (name, route, theme) in enumerate(work_routes):
        add("作品与项目", "—" if index == 0 else "/work", name, route, "L1" if index == 0 else "L2", theme, "作品页" if index == 0 else "项目详情", "公开", "/contact 或项目目标", "")

    tool_routes = [
        ("八大工具总入口", "/tools", "8 个工具模块", "目录"),
        ("获客中心", "/tools/acquisition", "文案、海报、短视频、素材", "工作台"),
        ("海报方案助手", "/tools/activity-plan", "活动方案交付案例", "静态案例"),
        ("行政效率", "/tools/admin", "合同、纪要、排班、流程", "工作台"),
        ("小红书自动二创", "/tools/auto-red-book", "内容矩阵案例", "静态案例"),
        ("老板仪表盘", "/tools/operations", "经营数据、报告、回访", "工作台"),
        ("验证工坊", "/tools/research", "评审、原型、市场、资产", "工作台"),
        ("销售助手", "/tools/sales", "实时对话、知识、回访、教练", "工作台"),
        ("智能客服", "/tools/service", "客服、回访、舆情、客户之声", "工作台"),
    ]
    for index, (name, route, theme, nature) in enumerate(tool_routes):
        access = "邀请码" if nature in {"目录", "工作台"} else "公开"
        add("八大工具", "—" if index == 0 else "/tools", name, route, "L1" if index == 0 else "L2", theme, nature, access, "/tools 或 /slides", "")

    slide_routes = [
        ("课程 Deck 总入口", "/slides", "5 套课程入口"),
        ("企业主 Webinar", "/slides/webinar", "60 分钟转化型讲演"),
        ("D1 上午", "/slides/d1-morning", "AI 发展全景与认知重塑"),
        ("D1 下午", "/slides/d1-afternoon", "行业渗透与 Live Coding"),
        ("D2 上午", "/slides/d2-morning", "六大降本提效引擎"),
        ("D2 下午", "/slides/d2-afternoon", "落地工作坊与商业赋能"),
    ]
    for index, (name, route, theme) in enumerate(slide_routes):
        add("课程 Deck", "—" if index == 0 else "/slides", name, route, "L1" if index == 0 else "L2", theme, "课程索引" if index == 0 else "幻灯片", "按权限", "/slides", "")

    add("Lusie 航模", "—", "Lusie 双入口", "/lusie", "L1", "展示与 AI 生成两条路径", "产品入口", "公开", "/lusie/showcase、/lusie/ai", "")
    showcase_routes = [
        ("Showcase 首页", "/lusie/showcase", "赛事服务入口"),
        ("赛事中心", "/lusie/showcase/competitions", "赛事筛选与列表"),
        ("赛事详情", "/lusie/showcase/competitions/[id]", "报名、规则、成绩与支持"),
        ("公告与成绩", "/lusie/showcase/news", "新闻与成绩公示"),
        ("文章详情", "/lusie/showcase/news/[id]", "文章、附件与目录"),
        ("资料下载", "/lusie/showcase/downloads", "规程、手册、成绩与标识包"),
        ("报名指南", "/lusie/showcase/guide/registration", "6 步报名流程"),
        ("常见问题", "/lusie/showcase/faq", "账号、报名、审核、成绩、证书"),
        ("Model 学院", "/lusie/showcase/academy", "首次参赛学习入口"),
        ("关于 Lusie", "/lusie/showcase/about", "平台定位"),
        ("联系方式", "/lusie/showcase/contact", "赛务、技术、合作与媒体"),
        ("隐私政策", "/lusie/showcase/privacy", "隐私说明"),
        ("使用条款", "/lusie/showcase/terms", "使用规则"),
        ("防诈骗提醒", "/lusie/showcase/anti-fraud", "风险提醒"),
        ("组织架构", "/lusie/showcase/organization", "组织说明"),
        ("宣传规范", "/lusie/showcase/brand", "品牌与宣传规则"),
    ]
    for name, route, theme in showcase_routes:
        add("Lusie 航模", "/lusie/showcase", name, route, "L2/L3", theme, "Showcase", "公开", "Showcase 内部路由", "")

    ai_routes = [
        ("参数配置", "/lusie/ai", "模型方向、尺寸、涂装和约束"),
        ("概念图选择", "/lusie/ai/concept", "选择与修改建模输入图"),
        ("STL 生成进度", "/lusie/ai/generate", "真实任务事件与日志"),
        ("成品下载", "/lusie/ai/download/[runId]", "STL、视角、尺寸和打印建议"),
        ("生成失败", "/lusie/ai/failed/[runId]", "失败原因与重试"),
        ("文件中枢", "/lusie/ai/files", "项目文件管理"),
        ("系统设置", "/lusie/ai/settings", "生成链路配置"),
        ("提问中心", "/lusie/ai/help", "问题与使用帮助"),
        ("个人空间", "/lusie/ai/profile", "创作者工作台"),
        ("历史记录", "/lusie/ai/history", "可恢复的 STL 历史"),
        ("本地存储与会员", "/lusie/ai/storage", "Free / Pro 与存储状态"),
        ("邀请联盟", "/lusie/ai/invite", "邀请码与邀请奖励"),
    ]
    for name, route, theme in ai_routes:
        add("Lusie 航模", "/lusie/ai", name, route, "L2/L3", theme, "AI 工作台", "公开/依赖配置", "Lusie AI 内部路由", "")

    other_routes = [
        ("Now", "当前项目、服务与证据", "/now", "个人展示页"),
        ("旧作品集", "AILA、Antios、QuantMAx 旧档案", "/portfolio", "旧档案"),
        ("旧空间首页", "Canvas 空间导航", "/spatial", "交互实验"),
        ("联系", "业务现场与联系渠道", "/contact", "联系页"),
        ("Taiga", "像素猫 Agent 与生图", "/pet/taiga", "互动功能"),
        ("登录", "邀请码和业务资料", "/login", "访问控制"),
        ("T0 预习包", "Agent Coding 课前准备", "/ai-pm-prep", "课程专题"),
    ]
    for main, theme, route, nature in other_routes:
        add(main, "—", main, route, "L1", theme, nature, "公开/按权限", "站内或外部链接", "")

    return rows


def make_copy_rows(universe):
    rows = [
        copy_row("宇宙首页与 FDE", "/、/toni-universe", "宇宙首页", "顶部导航", "导航", "Toni\nTONI // FDE DELIVERY GALAXY\n作品｜工具｜陪跑｜关于 / 联系", "保留"),
        copy_row("宇宙首页与 FDE", "/、/toni-universe", "宇宙首页", "主标题", "标题", "企业 FDE 图谱", "保留"),
        copy_row("宇宙首页与 FDE", "/、/toni-universe", "宇宙首页", "搜索与筛选", "功能文案", "搜索板块、流程、模式或项目\n全部｜交付｜业务｜商业｜项目", "保留"),
        copy_row("宇宙首页与 FDE", "/、/toni-universe", "宇宙首页", "数量", "数据文案", "05 交付阶段\n10 业务板块\n02 商业模式\n10 项目", "保留"),
        copy_row("宇宙首页与 FDE", "/、/toni-universe", "宇宙首页", "详情面板", "按钮与状态", "运行中｜已交付｜原型｜归档\n进入对应页面｜节点档案｜邀请码访问｜进入受邀工具", "保留", status="已完成", note="节点档案已恢复为独立页面，入口语义已分开"),
        copy_row("宇宙首页与 FDE", "/、/toni-universe", "宇宙首页", "操作提示", "说明文案", "返回全局\n拖动旋转 · 滚轮缩放 · 首次聚焦 · 再次进入", "精简"),
        copy_row("宇宙首页与 FDE", "/、/toni-universe", "宇宙首页", "个人轨道", "入口文案", "PERSONAL ORBIT\nTAIGA / Taiga\nLUSIE / 航模项目", "保留"),
        copy_row("宇宙首页与 FDE", "/、/toni-universe", "宇宙首页", "加载失败", "错误文案", "当前设备无法加载三维宇宙。\n仍可通过页面下方的节点索引浏览全部内容。", "保留"),
    ]

    for node in universe["nodes"]:
        archive_route = f"/toni-universe/{node['id']}"
        destination = node.get("href") or ("/aila" if node["layer"] == "core" else archive_route)
        is_confirmed_fde = node["layer"] in {"core", "delivery", "capability", "commercial"}
        rows.append(copy_row(
            "宇宙首页与 FDE",
            archive_route,
            f"图谱节点：{node['title']}",
            "节点详情",
            "节点文案",
            f"英文：{node['english']}\n摘要：{node['summary']}\n详情：{node['detail']}\n标签：{'、'.join(node['tags'])}\n节点档案：{archive_route}\n二次进入：{destination}",
            "保留",
            status="已确认" if is_confirmed_fde else "未处理",
            note="FDE 节点已按用户确认口述同步" if is_confirmed_fde else "项目节点主入口仍进入对应作品或工具页面",
        ))

    rows.extend([
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "Hero", "标题与数字", "企业 FDE\n进现场，接数据，改流程，交付生产系统。\n10 业务模块｜03 交付周｜02 合作方式", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "业务板块 01", "业务文案", "智能问答\n统一对客口径下限，缩短新员工上手时间。\n企业知识库｜内部培训｜岗位问答｜来源与版本", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "业务板块 02", "业务文案", "智能客服机器人\n产品说明、询价报价、客户维系和售后进入可追踪流程。\nMCP + OCR + Agent｜产品说明｜询价报价｜客户维系｜人工监控", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "业务板块 03", "业务文案", "CRM 客情追踪\n完整记录曝光、跟进、报价、失单和复购。\n客户资源｜关键人｜下一动作｜转化与失单", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "业务板块 04", "业务文案", "BI 数据看板\n先保证数据真实采入，再谈经营判断。\n数据管道｜异构接入｜清洗解析｜指标口径｜决策与预警", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "业务板块 05", "业务文案", "税务流程优化与智能报税\n在合法合规前提下，降低材料整理和申报准备成本。\n材料归集｜规则校验｜风险提示｜人工复核", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "业务板块 06", "业务文案", "智能招投标\n从全国标讯里筛出适合企业的机会，并管住交付风险。\n标项匹配｜文件拆解｜资料复用｜风险检查", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "业务板块 07", "业务文案", "竞争格局与竞品分析\n持续追踪价格、渠道、竞品动作和市场变化。\n竞品档案｜价格追踪｜渠道动态｜机会与风险", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "业务板块 08", "业务文案", "AIGC 推广与 IP 打造\n围绕热点二创、审核和分发，稳定完成内容交付。\n选题池｜图文视频｜数字人｜多渠道分发", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "业务板块 09", "业务文案", "团队 Agent 分发与生产\n把 Agent、知识、工具和生产任务分发到具体岗位。\nAgent 目录｜任务编排｜生产队列｜审核发布", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "业务板块 10", "业务文案", "高净值客户 B2B2C 智能体\n沉淀专业知识，连接顾问服务、客户记录与业务工具。\n律师与保险｜移民留学｜咨询与地产｜顾问接管｜BM25 + Rerank + Vector RAG", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "统一交付底座", "方法文案", "数据底座｜知识底座｜执行底座｜约束底座｜业务底座\n采入、版本、权限、工具调用、回退、评测、人工复核、日志与 KPI", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "售前服务节奏", "流程文案", "01 免费诊断：线上 60 至 90 分钟\n02 业务流解析：进入真实流程\n03 报价组队：范围写进文件\n免费诊断不接生产系统；敏感资料先签保密协议。", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "三周交付", "周期文案", "W1 接入与首版：驻场 2 至 3 次\nW2 打磨与调试：补异常路径、跑评测\nW3 跑通与交割：真实任务端到端验收", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "非业务 KPI", "验收文案", "数据：接入完成率、缺失率、更新延迟、口径一致率\n系统：可用率、任务成功率、恢复时间、日志完整率\nAgent：任务通过率、工具成功率、人工接管率、风险拦截率\n使用：岗位启用率、流程完成率、培训通过率、返工率\n效率：处理时长、查找时间、重复动作减少量", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "合作方式 A", "商业文案", "源码一次性交付\n源码与部署材料｜接口与数据结构｜运维与异常手册｜交割培训\n可接年度框架与月度支持；抵扣方式写入报价单。", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "合作方式 B", "商业文案", "季度模块交付\n约定模块与非业务 KPI｜季度交付节奏｜3 至 5 次附带功能｜培训与复盘\n新增模块、主要系统或数据源进入变更单。", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "双反馈飞轮", "方法文案", "企业增长飞轮：真实业务信号 → 数据采入与清洗 → 工作流与 Agent → 评测与人工复核 → 生产使用 → 结果与异常 → 知识与组件沉淀\nFDE 中枢复用：客户项目 → 脱敏问题模式 → 连接器与数据模型 → Harness 与评测集 → 可复用模块 → 下一次交付", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "持续优化", "服务文案", "运行监控｜数据修正｜知识迭代｜评测回归｜使用推动", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "项目画面", "展示文案", "BI 与经营中台｜智能客服与知识｜工业现场与终端｜内容生产与分发", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "商务边界与下载", "商务文案", "范围以工作说明书和变更单为准｜企业保留原始数据｜最小权限｜高风险动作人工复核｜只以非业务 KPI 验收｜交割全部留痕\n下载对外方案｜下载销售 Deck｜下载一页式宣传单", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila", "企业 FDE", "底部 CTA", "CTA", "提交一个真实业务现场。\n开始免费诊断", "保留", status="已确认"),
        copy_row("宇宙首页与 FDE", "/aila/print-loading-animation", "等待动画档案", "页面说明", "说明文案", "图生 3D 模型的等待过程。\n这段循环视频已放进 AILA 的 Vercel 发布路径，用于长时间生成任务里的进度背景。素材使用 WebM 优先、H.264 MP4 兜底，并保留四边羽化。", "重写", note="实现说明不应成为作品展示正文"),
    ])

    work_projects = [
        ("Cosic", "Product", "个人电台和桌面音乐助手，重点是听歌、找歌、整理歌单。", "/work/cosic"),
        ("智能招标智能体", "Product", "本地招标工作台，处理资料、标书和项目知识库。", "/work/bid-agent"),
        ("Lotus × Toni", "Open source", "Toni 的 Agent Operating Layer，把协作规则、质量门禁和项目启动协议沉淀成可复用系统。", "/work/lotus"),
        ("AntiAnxiety", "Experiment", "健康记录和状态提醒实验，用真实使用反馈打磨方向。", "/work/antianxiety"),
        ("Lusie", "Production", "从概念图、3D 建模、任务进度到 STL 下载的航模交付链路。", "/work/lusie"),
    ]
    rows.extend([
        copy_row("作品与项目", "/work", "作品总页", "Hero", "标题", "Work archive / delivery evidence\n自己的作品，放在最前面。\nWORK", "精简"),
        copy_row("作品与项目", "/work", "作品总页", "板块标题", "标题", "自己的作品，都放在这里。\n陪跑项目的价值，是把想法推到可打开。\n近期案例，看判断方式。\n早期档案，沉淀可复用路径。", "精简", note="四个标题均为解释型句式，可改成名词型标题"),
    ])
    for title, kind, description, destination in work_projects:
        rows.append(copy_row("作品与项目", "/work", f"自有项目：{title}", "项目卡", "项目文案", f"{kind}\n{description}\n查看项目档案\n跳转：{destination}", "保留"))

    escort_cases = [
        ("MoviePainter", "电影海报风格生图", "把“想做海报生成器”拆成风格输入、生成路径和公开站点，先上线可试用版本。"),
        ("PathPilot", "小红书高精准职位投递", "把内容平台线索、职位匹配和投递动作收成一条可复盘的求职工作流。"),
        ("JobPath", "职场天赋定位产品", "把职业判断、问答路径和结果页做成能被分享、能被追问的产品原型。"),
    ]
    for title, tag, description in escort_cases:
        rows.append(copy_row("作品与项目", "/work", f"陪跑项目：{title}", "项目行", "项目文案", f"{tag}\n{description}", "保留"))

    recent_cases = [
        ("Sparkooo", "公益项目 / 宠物防走失小程序", "从“宠物走失后谁能马上联系到主人”反推入口，把扫码、联系和传播链路压短。"),
        ("GROUD", "中俄物流集散管理平台", "把跨境物流里容易靠人记、靠表传的订单、节点和角色关系放进系统。"),
        ("免安装小龙虾", "硬件 + 轻量 IDE + speaking coding", "从硬件原型迭代到轻量开发环境，让设备真正进入 AI coding 工作流。"),
        ("量化策略分析", "信号分析 / 候选筛选 / 风险提示", "策略核心不外放，公开页面只展示信号解释、筛选逻辑和结果阅读方式。"),
        ("全国门店管理系统", "头部咨询顾问公司", "把门店填报、总部汇总和顾问复盘接成可检查的系统链路。"),
        ("电商贸易 RPA", "自动化执行工具", "从重复操作里拆出稳定步骤，让脚本、浏览器和人工复核各归其位。"),
        ("LLM + Obsidian", "个人知识库 1 天速通版", "一天内搭起输入、索引、检索和输出路径，先跑通，再优化。"),
        ("私有项目档案", "企业内部使用 / 截图展示", "私有交付不公开源码，能展示的是截图、流程和关键判断。"),
    ]
    for title, tag, description in recent_cases:
        rows.append(copy_row("作品与项目", "/work", f"近期案例：{title}", "案例卡", "案例文案", f"{tag}\n{description}", "保留"))

    detail_rows = [
        ("/work/survey-decision-system", "咨询行业问卷统计与智能决策系统", "把问卷回收、统计口径、增长洞察和报告生成收进一条可复用流程。", "原流程依赖人工整理问卷、判断数据口径、再手写报告。每次复用都要重新对齐字段和结论，速度慢，也容易在交接中走样。", "固定字段与口径｜串联统计、洞察和报告｜保留人工复核", "5 天完成搭建｜单次运行约 10 分钟｜可扩展轻量决策后台"),
        ("/work/ecommerce-product-radar", "电商爆品极速筛查雷达", "面向短视频选品，把人工刷内容压缩成可批量复核的候选池。", "团队过去靠人工刷内容、记链接、做表格，一天筛不到 10 个首品。真正的问题不在辛苦，而在样本太小，判断也不稳定。", "定义筛选条件｜批量进入候选池｜保留人工复核", "5 分钟锁定 300+ 候选｜团队可复盘｜可接素材和投放"),
        ("/work/commercial-poster-workshop", "商用级电商自动化海报工坊", "围绕商品图、模特图和投放尺寸搭建素材生产流程，让日常测试有稳定来源。", "电商投放需要大量图，但摄影棚、模特、设计排期都很重。需求不是做一张好看的图，而是稳定生产一批可投放、可测试、可迭代的物料。", "建立素材生产流程｜尺寸渠道参数化｜保留人工选片", "批量出品｜减少棚拍成本｜可接短视频与多平台文案"),
        ("/work/aila", "AILA", "把获客、销售、验证、行政、客服、老板仪表盘和内容项目整理成可演示的企业工具矩阵。", "AILA 承接旧工具区和旧作品集中的企业工具方向。重点不在堆功能名，而在让企业看到哪些流程可以先被接住、先被验证。", "拆成独立工作台｜保留操作界面｜真实落地再接客户系统", "可进入可试用｜第一层方案地图｜后续统一动态模板"),
        ("/work/antios", "Antios", "以 Apple Watch 生理参数为输入，探索个人健康状态的记录、解释和提醒方式。", "Antios 来自旧作品集里的健康产品方向。它关心的不是聊天入口，而是怎样让设备持续记录的身体信号形成可理解、可反馈的状态。", "传感器输入｜本地强类型状态｜移动端反馈", "形成产品叙事｜健康 Agent 原型｜仍处产品实验"),
        ("/work/quantmax", "QuantMAx", "把量化信号的观察、解释和风险提示做成产品界面实验。", "QuantMAx 是旧作品集里的量化策略实验，重点展示产品叙事、信号解释和界面方向，不公开策略核心，也不作为投资建议。", "观察错位｜参数产品化｜不暴露策略代码", "产品实验档案｜展示跨领域能力｜现场演示"),
        ("/work/training-system", "2026 闭门课训练系统", "把两天闭门课沉淀成认知、案例、工具和企业路线图四个连续环节。", "课程不应该只是热闹场。它要让企业主知道自己先改哪条业务链、谁负责、用什么工具、下一步怎么推进。", "第一天建立判断｜第二天工具实操｜课后接入企业诊断", "可复用训练系统｜讲义案例工具同页｜不再保留独立 training"),
        ("/work/lusie", "Lusie", "从概念输入走到图像、3D 模型、任务进度、历史记录和 STL 下载。", "概念生成只是起点。真正可交付的航模工作台还要处理任务状态、模型来源、失败恢复、历史记录和最终文件下载。", "展示与工作台分开｜站内 API 协调｜保存来源和历史", "展示生成历史同站｜任务反馈清楚｜可承接赛事和资产管理"),
        ("/work/lotus", "Lotus × Toni", "把工程协议、质量门禁、技能路由和验证方式沉淀成可复用的项目启动系统。", "Agent 协作容易把规则留在聊天里，换项目、换会话后就丢失。Lotus 的目标是把稳定约束写进项目可读取、可执行、可验证的表面。", "项目规则｜按需技能｜测试基线与交付契约", "统一启动协议｜持续复用｜FDE 工程资产层"),
        ("/work/cosic", "Cosic", "围绕听歌、找歌、歌单策划和本地播放控制构建的桌面音乐产品。", "音乐产品不能只停在推荐文本。Cosic 需要进入桌面环境，理解用户当前场景，并真正控制本地播放与歌单组织。", "音乐模块拆解｜天气时间偏好输入｜桌面实时反馈", "可运行桌面系统｜推荐与播放一体｜真实验证运行环境"),
        ("/work/antianxiety", "AntiAnxiety", "围绕训练计划、身体状态、复盘反馈和行动提醒构建的健身智能体产品。", "健康产品最容易停在泛化建议。AntiAnxiety 把计划、训练记录、身体状态和复盘放在一起，要求每次反馈都能落到下一步行动。", "状态结构｜连续看板｜真实反馈修正节奏", "计划到复盘闭环｜连续状态界面｜持续迭代"),
        ("/work/bid-agent", "智能招标智能体", "覆盖招标文件解析、评分规则、强制条款、项目知识库和方案材料的本地工作台。", "投标资料多、版本多、强制条款密集。只做文档问答无法承担交付风险，系统必须把文件来源、评分规则和核对动作组织清楚。", "资料分层｜评分与强制条款核对｜方案回到材料依据", "资料规则方案同台｜漏项核对路径｜可接企业权限模板"),
    ]
    for route, title, summary, context, path_text, result in detail_rows:
        rows.append(copy_row("作品与项目", route, title, "项目详情", "项目文案", f"摘要：{summary}\n现场卡点：{context}\n拆解路径：{path_text}\n结果：{result}", "待确认", note="原版已确认文案优先，不要擅自优化"))

    rows.extend([
        copy_row("八大工具", "/tools", "工具总入口", "Hero", "标题与搜索", "AILA · Tool Console\n8 Tool Modules\n8 大 / 工具模块.\nGLOBAL SEARCH", "重写", note="GLOBAL SEARCH 无实际功能"),
    ])
    tool_cards = [
        ("获客中心", "批量海报｜短视频｜文案矩阵｜素材编辑"),
        ("销售助手", "实时对话｜话术提示｜智能回访｜灵感追问"),
        ("验证工坊", "多角色评审｜原型验证｜市场线索｜资产盘点"),
        ("老板仪表盘", "经营看板｜经营报告｜回访追踪｜成交分析"),
        ("行政效率", "合同助手｜会议纪要｜排班优化｜流程诊断"),
        ("智能客服", "智能客服｜回访话术｜舆情监控｜客户之声"),
        ("海报方案助手", "活动方案｜宣传文案｜海报提示词｜PPTX 导出"),
        ("小红书自动二创", "矩阵草稿｜热点参考｜质量检查｜客服线索"),
    ]
    for title, modules in tool_cards:
        rows.append(copy_row("八大工具", "/tools", f"模块卡：{title}", "模块卡", "模块文案", f"{title}\n{modules}", "保留"))

    tool_module_copies = [
        ("/tools/acquisition", "文案矩阵", "文案矩阵生成器\n产品/服务名称｜产品描述 / 核心卖点｜所属行业｜目标平台｜语气风格\n一键生成全平台文案\n生成多平台适配的营销文案草稿，便于人工筛选和二次修改"),
        ("/tools/acquisition", "批量海报", "批量海报草稿\n输入产品信息，生成多风格海报方向，再由人工筛选和修正\n极简科技｜暗黑高端｜活力橙色｜商务蓝灰\n生成 4 张海报"),
        ("/tools/acquisition", "短视频脚本", "短视频脚本 + 分镜\n描述产品卖点，生成完整分镜表，每行可编辑拖拽排序\n生成脚本｜导出分镜｜新增分镜"),
        ("/tools/acquisition", "素材编辑", "素材合成工作台\n上传模特图+产品图，合成后批量生成海报\n模特+产品合成｜智能抠图｜批量换背景｜多尺寸适配｜修图增强｜文字海报合成"),
        ("/tools/sales", "实时对话", "实时对话｜实时战况摘要｜话术支援 (实时打补丁)\n演示模式｜开始录音｜停止录音\n客户需求｜异议/顾虑｜突破机会｜下一步行动"),
        ("/tools/sales", "知识库预训练", "销售知识库预训练\n录入核心卖点与参考资料，实时监听时会自动匹配对应的关键话术。\n点击或拖拽文件上传｜支持 PDF, DOCX, TXT｜向量化已完成"),
        ("/tools/sales", "智能回访", "智能回访策略\n客户名称｜背景信息 / 上次沟通记录\n生成高转化回访剧本\n最佳回访时间｜开场话术｜预判异议｜促成策略"),
        ("/tools/sales", "销售教练", "销售教练\n多轮深度分析 · 粘贴对话记录或直接提问\n分析一段客户对话｜如何应对价格异议｜客户说再考虑怎么办｜如何提高转化率"),
        ("/tools/research", "多角色评审", "多角色评审\nCEO视角｜产品经理｜技术专家｜市场营销｜财务分析｜客户代言\n生成评审便签｜采纳｜否决｜+1"),
        ("/tools/research", "原型验证", "原型验证\n描述要验证的原型：谁使用？输入什么？输出给谁？哪里需要人工确认？\n验证分析｜验证报告｜下一版 MVP 清单"),
        ("/tools/research", "市场线索", "市场线索研判\n先看需求、替代方案和落地风险，再决定是否继续投入原型。\n需求信号｜竞争替代｜落地风险"),
        ("/tools/research", "资产盘点", "企业资料盘点\n先确认材料分散在哪里、是否过期、能不能进入原型验证\n客户数据｜产品文档｜销售话术｜培训资料｜合同模板"),
        ("/tools/operations", "经营仪表盘", "初始化经营数据大屏\n填写业务规模与目标，生成一组可用于演示和复盘的经营指标。\n生成经营数据大屏｜销售漏斗｜最近成交｜重新推演"),
        ("/tools/operations", "经营报告", "经营报告\n日报｜周报｜月报\n输入本期工作要点...（不填则使用示例数据）\n一键生成报告"),
        ("/tools/operations", "成交分析", "经营数据洞察与建议\n请先在【经营仪表盘】配置大盘数据\n预警｜洞察｜建议"),
        ("/tools/operations", "回访追踪", "回访进度追踪\nNotion 式数据看板 · 行内编辑 · 状态管理 · 数据持久化\n同步最新大盘报表｜新建任务"),
        ("/tools/admin", "合同助手", "合同文档助手\n销售合同｜服务协议｜保密协议｜劳动合同｜采购合同\n生成合同草稿｜合同草稿 · 逐条编辑"),
        ("/tools/admin", "会议纪要", "会议纪要整理\n上传录音 (MP3/WAV/M4A)｜或粘贴文字记录\n生成结构化纪要\n决议事项｜行动项｜存疑待确认"),
        ("/tools/admin", "排班优化", "排班优化演示\n点击班次循环切换 · 右键锁定 · 数据自动保存\n早班｜中班｜晚班｜休息"),
        ("/tools/admin", "流程诊断", "流程自动化诊断\n描述现有流程\n耗时长｜易出错｜依赖人工｜信息断层｜重复劳动｜难追踪\n诊断并推荐方案"),
        ("/tools/service", "Agent 配置", "Agent 配置\n小智\n亲切专业｜正式严谨｜活泼可爱｜简洁高效\n保存配置｜更新配置｜请先验证并训练好 Agent"),
        ("/tools/service", "回访话术", "回访话术建议\n售后满意度｜续费提醒｜沉默客户激活｜升级推荐｜投诉安抚｜生日关怀\n生成回访脚本"),
        ("/tools/service", "舆情监控", "舆情公关监控\n评价样本 · 回复建议 · 标记处理状态\n大众点评｜小红书｜微博｜抖音评论｜知乎\n生成回复｜标记已处理"),
        ("/tools/service", "客户之声", "客户之声分析\n基于 1,247 条客户评价 · 点击关键词查看原始评价\n满意度分布｜客户洞察报告｜核心优势｜改进机会｜增长信号"),
    ]
    for route, interface, text in tool_module_copies:
        action = "重写" if interface in {"知识库预训练", "市场线索", "会议纪要", "流程诊断", "客户之声"} else "精简"
        rows.append(copy_row("八大工具", route, interface, "模块正文", "工具文案", text, action))

    rows.extend([
        copy_row("八大工具", "/tools/activity-plan", "海报方案助手案例", "Hero", "案例文案", "把活动方案做成一套能交付的出品包。\n活动信息、品牌物料、预算人数先被整理成结构，再进入文案、海报和演示文件。重点不是“写得快”，而是让每份输出都能继续评审和修改。", "重写"),
        copy_row("八大工具", "/tools/activity-plan", "海报方案助手案例", "方法说明", "说明文案", "不是再写一份方案，而是先把交付顺序排清楚。\n先读品牌资产，再谈海报方向。\n用真实页面和成片说明完成度。\n一份活动输入，拆成四种真正能接着用的结果。", "删除"),
        copy_row("八大工具", "/tools/activity-plan", "海报方案助手案例", "边界", "边界文案", "系统负责整理，人负责拍板。\n不自动发布｜不伪造数据｜不替代品牌判断", "精简"),
        copy_row("八大工具", "/tools/auto-red-book", "小红书自动二创案例", "Hero", "案例文案", "五个账号，不是把同一篇内容改写五遍。\n这套流程把选题、证据、图片、候选草稿和审核记录放进同一条内容生产线。系统负责整理候选，人负责判断什么值得发、哪里还需要查证。", "重写"),
        copy_row("八大工具", "/tools/auto-red-book", "小红书自动二创案例", "方法说明", "说明文案", "先把问题查深，再决定如何表达。\n展示页面必须能回到真实项目。\n内容生产线的价值，是减少失真，不是增加产量。\n候选稿可以批量，结论不能批量。", "删除"),
        copy_row("八大工具", "/tools/auto-red-book", "小红书自动二创案例", "账号与流程", "案例文案", "FDE 现场笔记｜模型验真实验室｜Harness 工程手册｜项目拆解｜客户问题库\n选题建档｜资产配对｜分账号改写｜质量检查｜人工确认", "保留"),
    ])

    slide_sets = [
        ("/slides", "Deck 总入口", "AI Camp · Decks\n[Space] To Navigate\nMaster Presentations\n核心沙盘。"),
        ("/slides/webinar", "22 张 Webinar", "AI造浪营｜为什么叫造浪营｜90% 的 AI 培训在骗你的钱｜我们不一样｜24 MONTHS AGO vs NOW｜数字军团｜冲击数字｜效率对比｜三个真实案例｜PYXL｜AI 模特｜小红书｜两种未来｜员工没跟上｜三层心理｜放大人｜硅基军团｜AI 基建｜路线图｜金句｜扫码福利｜Q&A"),
        ("/slides/d1-morning", "30 张 D1 上午", "AI 发展全景｜大语言模型｜进化简史｜认知革命｜能力时间线｜企业案例｜效率差距｜员工抗拒｜老板误区｜碳基×硅基｜5 人干 50 人｜两天安排｜现场问答"),
        ("/slides/d1-afternoon", "14 张 D1 下午", "行业渗透 & Live Coding｜工业制造｜跨境出海｜泛服务业｜内容传媒｜AI 基建｜三大利润出血点｜6 套工具｜路线图｜45 分钟实战"),
        ("/slides/d2-morning", "10 张 D2 上午", "硅基员工全景阅兵｜不改变员工习惯｜六大降本提效引擎｜获客｜销售｜客服｜运营｜企微飞书钉钉｜现场实操"),
        ("/slides/d2-afternoon", "8 张 D2 下午", "落地工作坊｜给公司开刀｜5 分钟诊断｜三步落地法｜投资回报率｜专属赋能方案｜1v1 商业规划｜收官"),
    ]
    for route, interface, text in slide_sets:
        rows.append(copy_row("课程 Deck", route, interface, "页面 / 幻灯片结构", "课程文案", text, "重写" if route != "/slides" else "精简", note="数字、案例和价格需要事实复核"))

    rows.extend([
        copy_row("T0 预习包", "/ai-pm-prep", "T0 课预习包", "Hero", "课程文案", "Internal Builder Sprint · T0\nT0 课预习包\n用 Low-code 和 Agent coding，把一个想法压成可运行、可验证、可复盘的项目产物。", "精简"),
        copy_row("T0 预习包", "/ai-pm-prep", "课前完成", "清单", "操作文案", "看 1–2 个基础视频｜安装 Node.js、Git、Codex、Claude Code｜准备 5 句话项目卡片｜提交环境自检结果", "保留"),
        copy_row("T0 预习包", "/ai-pm-prep", "六个概念", "课程内容", "课程文案", "Agent coding：把任务变成可执行回路｜编排：先排路径，再排工具｜抽象泄露｜封装｜多态｜规格", "保留"),
        copy_row("T0 预习包", "/ai-pm-prep", "项目卡片", "作业", "表单文案", "我想做的项目是：\n目标用户是：\n用户现在的痛点是：\n我准备用系统帮用户完成：\n第一个可展示版本长这样：", "保留"),
    ])

    rows.extend([
        copy_row("Lusie 航模", "/lusie", "Lusie 双入口", "Hero", "标题与说明", "Lusie AI / 航模项目\n航模项目分成展示与生成两条路径。\n两个入口，各自承担清楚的任务。", "重写"),
        copy_row("Lusie 航模", "/lusie", "静态展示页入口", "入口卡", "入口文案", "静态展示页\n先看 Lusie 的公开展示、赛事入口和项目介绍。适合给外部用户快速了解。\n看展示页｜进入展示页", "精简"),
        copy_row("Lusie 航模", "/lusie", "AI 工作台入口", "入口卡", "入口文案", "AI 工作台\n用文字和参数生成概念图，再转成可下载的 3D 航模文件。\n进 AI 工作台｜进入工作台", "精简"),
        copy_row("Lusie 航模", "/lusie", "状态模块", "状态", "说明文案", "生成链路：概念图到 STL 贯穿同一流程。\n项目记录：保存历史、版本与模型来源，便于回溯。", "删除"),
        copy_row("Lusie 航模", "/lusie/showcase", "Showcase 首页", "Hero", "赛事文案", "2026 全国航空模型公开赛（南京站）\n面向航空模型运动员和青少年队伍，集中发布报名、规程、赛程和成绩入口。\n2026-07-12 至 2026-07-16｜南京市建邺区青奥航空运动场｜截止 2026-06-20 23:59", "精简"),
        copy_row("Lusie 航模", "/lusie/showcase", "Showcase 首页", "服务入口", "功能文案", "查看报名入口｜查看赛事详情｜先看报名流程\n找赛事｜下规则｜查成绩｜取证书｜问问题\n成绩与证书｜Model 学院｜机构组织报名", "保留"),
        copy_row("Lusie 航模", "/lusie/showcase/competitions", "赛事中心", "赛事列表", "赛事文案", "2026 全国航空模型公开赛（南京站）｜2026 中国无人机竞速公开赛（上海站）｜2026 全国青少年航空航天模型锦标赛｜2025 航天模型创新邀请赛总决赛\n去报名｜看实时成绩｜查看赛程｜看最终成绩", "保留"),
        copy_row("Lusie 航模", "/lusie/showcase/competitions/[id]", "赛事详情", "详情模块", "功能文案", "参赛前先确认这些信息｜规则与报名材料｜关键日程｜成绩与奖项｜相关通知｜赛事支持｜成绩尚未发布", "保留"),
        copy_row("Lusie 航模", "/lusie/showcase/news", "公告与成绩", "筛选与列表", "新闻文案", "官方通知｜赛事资讯｜成绩公示｜资料下载｜媒体回顾\n搜索公告、成绩或附件", "保留"),
        copy_row("Lusie 航模", "/lusie/showcase/news/[id]", "文章详情", "正文结构", "新闻文案", "分类｜发布日期｜来源｜摘要｜附件｜正文目录｜相关内容｜暂无同类内容。", "保留"),
        copy_row("Lusie 航模", "/lusie/showcase/downloads", "资料下载", "文件列表", "下载文案", "南京站竞赛规程｜个人与机构报名操作手册｜上海站实时成绩单｜裁判评分系统操作手册｜赛事宣传规范与合作标识包\n下载文件", "重写", note="仓库缺少 public/downloads 实体文件"),
        copy_row("Lusie 航模", "/lusie/showcase/guide/registration", "报名指南", "主流程", "操作文案", "先准备材料，再提交报名\n注册 / 登录｜选择赛事与项目｜阅读规则并准备材料｜提交报名资料｜等待审核 / 评审｜查询成绩 / 下载证书", "精简"),
        copy_row("Lusie 航模", "/lusie/showcase/faq", "FAQ", "问题列表", "问答文案", "忘记登录密码怎么办？｜个人和机构报名有什么区别？｜上传后还能修改吗？｜审核状态没变化怎么办？｜公示和最终成绩有何区别？｜证书在哪里下载？｜学校如何批量报名？", "保留"),
        copy_row("Lusie 航模", "/lusie/showcase/academy", "Model 学院", "学习入口", "课程文案", "第一次参赛，从选项目开始\n先报哪个项目｜需要哪些器材｜评审看什么｜优秀作品怎么准备", "保留"),
        copy_row("Lusie 航模", "/lusie/showcase/about", "关于 Lusie", "平台介绍", "说明文案", "关于 Lusie\n平台做什么\n登录、报名、证书、机构后台由既有系统承接", "精简"),
        copy_row("Lusie 航模", "/lusie/showcase/contact", "联系方式", "联系信息", "联系文案", "报名与赛务 reg@lusie.org\n账号与技术 tech@lusie.org\n机构合作 bd@lusie.org\n媒体联系 pr@lusie.org\n工作日 09:00 - 18:00 (GMT+8)", "保留"),
        copy_row("Lusie 航模", "/lusie/showcase/privacy、/lusie/showcase/terms、/lusie/showcase/anti-fraud、/lusie/showcase/organization、/lusie/showcase/brand", "政策页面", "政策正文", "政策文案", "Lusie 隐私政策｜Lusie 使用条款｜防诈骗提醒｜组织架构说明｜宣传规范\n目录｜更新时间｜分节正文｜下载附件版本", "保留"),
        copy_row("Lusie 航模", "/lusie/ai", "参数配置", "主内容", "产品文案", "先定模型方向\n选原型、尺寸、涂装和打印约束，生成更接近真实载具的概念图。\n车辆｜飞行器｜舰船\n生成概念图｜正在生成概念图...", "精简"),
        copy_row("Lusie 航模", "/lusie/ai/concept", "概念图选择", "主内容", "产品文案", "确认建模输入图\n系统默认选中这张建模图。你也可以继续用一句话调整外形、颜色或局部结构。\n当前建模图｜历史修改版｜当前使用｜改用这一版\n提交修改｜使用这张图生成 STL", "精简"),
        copy_row("Lusie 航模", "/lusie/ai/generate", "STL 生成进度", "进度状态", "状态文案", "正在生成 STL 模型\n图像提交｜Tripo 建模｜STL 校验｜局部渲染与细节取样\n真实任务进度｜生成日志｜活跃任务词元｜继续等待", "保留"),
        copy_row("Lusie 航模", "/lusie/ai/download/[runId]", "成品下载", "成功状态", "状态文案", "STL 文件已生成\n下载成品文件\n概念图仅作建模参考\n下载 STL 文件｜再做一版\n正视｜侧视｜俯视｜连接位", "保留"),
        copy_row("Lusie 航模", "/lusie/ai/failed/[runId]", "生成失败", "错误状态", "错误文案", "这次没有生成成功\n先看原因，再回到参数页减少细节或调整外形。\n调整参数重试｜返回参数页", "精简"),
        copy_row("Lusie 航模", "/lusie/ai/files、/lusie/ai/settings、/lusie/ai/help、/lusie/ai/profile", "辅助工作台", "标题", "产品文案", "把灵感收拢成可交付文件｜让生成链路保持可控｜问清楚，再把模型做出来｜创作者工作台", "重写"),
        copy_row("Lusie 航模", "/lusie/ai/storage", "本地存储与会员", "套餐", "商业文案", "Free ¥0｜Pro ¥29/月\nSupabase 已绑定 / 未配置\nFree 保留 10 条｜Pro 30 条", "重写", note="底层固定最多 30 条，会员没有改变容量逻辑"),
        copy_row("Lusie 航模", "/lusie/ai/invite", "邀请联盟", "邀请", "商业文案", "邀请码 LUSIE-PILOT\n1 位好友｜3 位好友｜10 位好友\n复制链接", "待确认"),
    ])

    rows.extend([
        copy_row("Now", "/now", "Now", "Hero", "个人定位", "企业专家模型搭建与 AI 项目落地\n私聊一个业务现场｜看项目证据", "重写"),
        copy_row("Now", "/now", "Now", "背书", "数据文案", "自有全功能项目 6 个｜B 端 AI 赋能 2 年｜NVIDIA AI 课程认证｜从业务现场到线上产品", "待确认"),
        copy_row("Now", "/now", "Now", "本周进展", "动态文案", "AntiAnxiety 产品截图更新｜ShipModel 自动同步主站｜陪跑案例上架", "待确认"),
        copy_row("Now", "/now", "Now", "服务", "服务文案", "企业专家模型搭建｜Agentic Coding 陪跑｜AI 项目从 0 到上线｜业务流程 AI 化", "重写"),
        copy_row("旧作品集", "/portfolio", "访问门", "首屏", "访问文案", "Toni Studio\n输入访问码查看旧作品集和演示档案\n进入作品集｜访问码错误", "待确认"),
        copy_row("旧作品集", "/portfolio", "旧作品集", "Hero", "标题", "AI Workflow × Product Prototyping\n企业工具、iOS 产品与量化界面原型。", "重写"),
        copy_row("旧空间首页", "/spatial", "空间首页", "Hero 与入口", "入口文案", "欢迎来到 Toni 的主页\n看案例 / 作品档案｜试工具 / 8 个模块｜做方案 / 训练陪跑｜聊合作 / 发来场景\n八大工具 / TOOLS｜陪跑方案 / PLAN｜关于 / 联系 / CONTACT", "重写"),
        copy_row("联系", "/contact", "联系页", "Hero", "个人定位", "Toni / AI workflow companion\n把你卡住的业务现场发给我。", "重写", note="应统一为企业 FDE 身份"),
        copy_row("联系", "/contact", "联系页", "原则", "原则文案", "先看现场｜先做雏形｜先让人用", "保留"),
        copy_row("联系", "/contact", "Lotus 卡", "开源项目", "项目文案", "Agent Operating Layer\nBronc-X/Lotus\n把工程协议、质量门禁和协作规则沉淀成可复用的项目启动层。", "精简"),
        copy_row("Taiga", "/pet/taiga", "Taiga 房间", "开场", "角色文案", "我叫 Taiga，来自西伯利亚，是一只西森猫~\n有什么问题我帮你解决", "保留"),
        copy_row("Taiga", "/pet/taiga", "Taiga 房间", "随机气泡", "角色文案", "拆问题、写代码、改文案都可以。\n一句话也能先变成图。\n复杂一点没关系，我先找路径。\n产品判断、agent 流程，我可以陪你推。\n把问题丢给我，我先给你下一步。\n我不记仇，也不记忆，这次只看当前问题。", "精简"),
        copy_row("Taiga", "/pet/taiga", "Taiga 聊天", "输入与状态", "功能文案", "Taiga / opentaiga\n问问题，或让 Taiga 生一张图\nSend\n我在想，等我一下。\n我这次没连上那边的模型。你再发一次，我继续接。\nBack to orbit", "保留"),
        copy_row("登录", "/login", "邀请码", "第一步", "登录文案", "输入演示邀请码。\n工具演示区采用邀请制，请输入你收到的访问码。\nPROTOTYPE-CODE\n进入演示区｜VERIFYING...\n邀请码校验失败", "精简"),
        copy_row("登录", "/login", "业务资料", "第二步", "表单文案", "先补充你的业务背景。\n姓名｜公司｜行业｜公司规模｜最多 3 个痛点｜工具使用经验\n进入工具控制台", "保留"),
        copy_row("登录", "/login", "同步错误", "错误状态", "错误文案", "资料已保存在本机，云端同步失败，但不影响进入工具。", "保留"),
    ])

    return rows


def make_fde_rows():
    return [
        ["业务板块", "智能问答", "统一对客口径下限，解决员工水平参差不齐", "知识库、内训、岗位问答、来源与版本", "独立节点档案", "一致", "", "已确认"],
        ["业务板块", "智能客服机器人", "MCP + OCR + Agent；产品说明、询价报价、客户维系售后、人工接入监控", "已完整呈现", "独立节点档案", "一致", "", "已确认"],
        ["业务板块", "CRM 客情追踪", "记录曝光、跟进、报价、失单、复购，为决策补齐数据", "已完整呈现", "独立节点档案", "一致", "", "已确认"],
        ["业务板块", "BI 数据看板", "真实采入、异构接入、聚合、清洗、解析、决策建议与风险预警", "重点板块，已完整呈现", "独立节点档案", "一致", "", "已确认"],
        ["业务板块", "税务流程优化与智能报税", "合法合规前提下降低材料整理和申报准备成本", "材料归集、规则校验、风险提示、人工复核", "独立节点档案", "一致", "", "已确认"],
        ["业务板块", "智能招投标", "筛选匹配标项，拆解文件，复用资料并检查风险", "已完整呈现", "独立节点档案", "一致", "", "已确认"],
        ["业务板块", "竞争格局与竞品分析", "持续追踪价格、渠道、竞品动作和市场变化", "已完整呈现", "独立节点档案", "一致", "", "已确认"],
        ["业务板块", "AIGC 推广与 IP 打造", "热点二创、审核、数字人和多渠道分发", "已完整呈现", "独立节点档案", "一致", "", "已确认"],
        ["业务板块", "团队 Agent 分发与生产", "团队内部 Agent 分发；数字人或自有模块自动化生产", "Agent 目录、任务编排、生产队列、审核发布", "独立节点档案", "一致", "", "已确认"],
        ["业务板块", "高净值客户 B2B2C 智能体", "律师、保险、移民留学、企业咨询、地产、身心灵、堪舆风水等；BM25 + Rerank + 向量 RAG", "已完整呈现并保留顾问接管", "独立节点档案", "一致", "", "已确认"],
        ["方法底座", "统一交付底座", "数据、知识、Agent、Harness、业务五层底座", "已独立呈现", "相关节点通过关系图连接", "一致", "", "已确认"],
        ["售前流程", "诊断与方案落地", "免费诊断 → 业务流解析 → 报价组队", "已完整呈现，免费诊断边界单列", "5 个交付节点独立成页", "一致", "", "已确认"],
        ["交付周期", "三周交付", "W1 驻场 2 至 3 次完成首版；W2 打磨调试；W3 跑通交割", "已完整呈现", "三周交付节点独立成页", "一致", "", "已确认"],
        ["验收", "非业务 KPI", "数据、系统、Agent、使用、效率五类指标", "已完整呈现", "节点档案保留相关范围", "一致", "", "已确认"],
        ["商业模式", "源码一次性交付", "源码与部署材料交割；后续可接年框与月度支持；抵扣方式写入报价单", "已完整呈现", "独立商业节点档案", "一致", "", "已确认"],
        ["商业模式", "季度模块交付", "季度内交付约定模块和非业务 KPI；包含 3 至 5 次附带功能；超范围走变更单", "已完整呈现", "独立商业节点档案", "一致", "", "已确认"],
        ["持续服务", "企业增长飞轮", "真实业务信号、数据、工作流、评测、人工复核、生产使用、异常反馈形成闭环", "已完整呈现", "迭代飞轮节点承接", "一致", "", "已确认"],
        ["内部复用", "FDE 中枢复用", "只回收授权且脱敏的问题模式、连接器、数据模型、Harness、评测集和模板", "已完整呈现复用门禁", "关系图承接复用路径", "一致", "", "已确认"],
        ["商务文件", "对外方案与合同边界", "范围、费用、付款、验收、数据、权限、知识产权、变更、保密、终止和责任全部书面化", "页面提供三项下载；正式 PDF/DOCX/PPTX 已生成", "商务节点与总页互相连接", "一致", "", "已确认"],
    ]


def make_issue_rows():
    return [
        ["P0", "/aila", "内容遗漏", "缺 Harness", "现已补齐数据、知识、Agent、Harness 与业务底座", "已闭环", "保留当前交付底座", "已处理", ""],
        ["P0", "/aila", "流程口径", "诊断、业务流解析、报价组队与三周交付", "已按用户确认口述拆成售前节奏与项目交付周期", "已闭环", "保留当前结构", "已处理", ""],
        ["P0", "/services", "聚合入口", "跳转 /aila#modules", "作为 FDE 服务总入口进入十大模块，不冒充独立模块页", "已闭环", "保留聚合入口", "已处理", ""],
        ["P0", "/aila", "对外文件", "正式方案、销售 Deck、一页式宣传单", "3 个下载入口均返回真实文件", "已闭环", "保留并定期更新版本日期", "已处理", ""],
        ["P0", "/tools", "假功能", "GLOBAL SEARCH", "输入框没有搜索或筛选逻辑", "误导用户", "实现搜索或移除", "未处理", ""],
        ["P0", "/tools/acquisition", "假功能", "海报下载", "灯箱下载按钮没有 onClick", "用户无法下载", "实现下载或移除按钮", "未处理", ""],
        ["P0", "/tools/sales", "能力误导", "文档上传、向量化已完成", "实际只是生成随机文件名", "伪装真实知识库能力", "接真实上传或明确演示", "未处理", ""],
        ["P0", "/tools/admin", "假功能", "上传录音", "没有文件输入或点击处理", "用户无法使用", "实现上传或移除", "未处理", ""],
        ["P0", "/tools/admin", "输入失效", "流程诊断输入", "processInput 没有传入请求", "输出与输入无关", "传递真实输入", "未处理", ""],
        ["P0", "/tools/service", "硬编码数据", "基于 1,247 条客户评价", "没有真实评价导入或分析", "数据真实性风险", "接真实数据或明确演示", "未处理", ""],
        ["P0", "/lusie/showcase/downloads", "资源缺失", "下载文件", "仓库没有 public/downloads", "所有下载可能失败", "补文件并校验", "未处理", ""],
        ["P0", "/toni-universe/[nodeId]", "重复跳转", "节点档案", "28 个动态节点档案已恢复；流程、能力和商业节点不再统一跳到 /aila", "已闭环", "保留独立节点档案与关系导航", "已处理", ""],
        ["P1", "/slides", "数量不一致", "BLOCKS 标注", "27/8/6/5 与实际 30/14/10/8 不一致", "课程目录不准确", "同步真实数量", "未处理", ""],
        ["P1", "/slides/*", "事实风险", "大量企业案例和效率数字", "未在本次盘点中验证来源", "对外可信度风险", "逐条加来源或删除", "未处理", ""],
        ["P1", "/slides/d2-afternoon", "商业冲突", "1980/40000 课程价格", "与 PDF 的两套商业模式不同", "全站商业口径冲突", "确认课程产品与 FDE 产品关系", "未处理", ""],
        ["P1", "/lusie/showcase", "错误路由", "顶部联系我们", "实际跳到 /about", "离开 Lusie 联系页", "改到 /lusie/showcase/contact", "未处理", ""],
        ["P1", "/lusie/showcase/[...path]", "错误回退", "未知赛事或文章 ID", "回退第一条而不是 404", "展示错误内容", "增加 not found 状态", "未处理", ""],
        ["P1", "/lusie/ai/history", "行为不一致", "站内与刷新后历史不同", "pushState 与服务端页面逻辑不同", "用户状态混乱", "统一路由与数据源", "未处理", ""],
        ["P1", "/lusie/ai/storage", "权益不一致", "Free 10 条 / Pro 30 条", "底层固定最多保存 30 条", "套餐承诺不真实", "实现会员容量或修改文案", "未处理", ""],
        ["P1", "/portfolio", "弱鉴权", "访问码 2026", "完全在客户端源码中", "不能作为安全控制", "改真实权限或改成公开旧档案", "未处理", ""],
        ["P1", "/now", "硬编码数据", "Lotus 216 Stars", "不是实时数据", "数据可能过期", "改实时或去掉数字", "未处理", ""],
        ["P1", "/contact", "加载状态不清", "实时获取中", "GitHub 请求失败也显示同一状态", "用户无法区分失败", "增加失败状态和缓存", "未处理", ""],
        ["P2", "/spatial", "重复入口", "旧空间首页", "与正式宇宙首页承担相同导航功能", "信息架构重复", "归档或下线", "未处理", ""],
        ["P2", "/now", "未渲染数据", "intro 4 段", "JSON 定义但页面未显示", "内容维护混乱", "删除无用数据或明确展示", "未处理", ""],
        ["P2", "/spatial", "未渲染数据", "gate.copy 与 proofStats", "源码有数据但界面不显示", "维护成本与误判", "删除或渲染", "未处理", ""],
        ["P2", "全站", "文案风格", "说明性副标过多", "项目展示被方法解释淹没", "AI 味和模板感明显", "改为事实、结果、媒体和 CTA", "未处理", ""],
    ]


def add_validations(ws, last_row, action_col=None, status_col=None, priority_col=None):
    if action_col:
        validation = DataValidation(type="list", formula1='"保留,精简,重写,删除,待确认"', allow_blank=True)
        ws.add_data_validation(validation)
        validation.add(f"{action_col}5:{action_col}{last_row}")
    if status_col:
        validation = DataValidation(type="list", formula1='"未处理,修改中,已确认,已完成,已处理,暂不处理"', allow_blank=True)
        ws.add_data_validation(validation)
        validation.add(f"{status_col}5:{status_col}{last_row}")
    if priority_col:
        validation = DataValidation(type="list", formula1='"P0,P1,P2,P3"', allow_blank=True)
        ws.add_data_validation(validation)
        validation.add(f"{priority_col}5:{priority_col}{last_row}")


def style_edit_columns(ws, columns: list[str], start_row: int, end_row: int):
    for column in columns:
        for row in range(start_row, end_row + 1):
            ws[f"{column}{row}"].fill = PatternFill("solid", fgColor=COLORS["edit"])


def add_preview_links(ws, route_col: str, link_col: str, start_row: int, end_row: int):
    for row in range(start_row, end_row + 1):
        url = ws[f"{link_col}{row}"].value
        if not url:
            continue
        route_text = ws[f"{route_col}{row}"].value
        ws[f"{link_col}{row}"] = "打开本地页面"
        ws[f"{link_col}{row}"].hyperlink = url
        ws[f"{link_col}{row}"].style = "Hyperlink"
        ws[f"{link_col}{row}"].alignment = Alignment(vertical="top")
        if route_text and route_text.startswith("/、"):
            ws[f"{link_col}{row}"].hyperlink = "http://localhost:3420/"


def build_workbook():
    universe = read_universe()
    main_rows = make_main_interfaces()
    route_rows = make_route_rows(universe)
    copy_rows = make_copy_rows(universe)
    fde_rows = make_fde_rows()
    issue_rows = make_issue_rows()
    wb = Workbook()
    wb.remove(wb.active)
    wb.properties.title = "AILA 页面路由与文案总表"
    wb.properties.subject = "主界面、子界面、路由、主题、文案和修改状态"
    wb.properties.creator = "Codex"
    wb.properties.description = f"基于 {SNAPSHOT_DATE} AILA 当前源码和用户确认的 FDE 标准生成"

    guide_rows = [
        ["当前快照", SNAPSHOT_DATE, "以当前磁盘源码为准，不代表未来提交后的状态"],
        ["主界面", f"{len(main_rows)} 个", "按业务系统和一级入口分组"],
        ["路由与界面类型", f"{len(route_rows)} 个", "包含 28 个宇宙节点档案、作品页、工具页、课程页与 Lusie 子界面"],
        ["文案验收项", f"{len(copy_rows)} 条", "黄色列可直接填写用户新文案和确认状态"],
        ["宇宙节点", "28 个", "1 核心 + 5 交付 + 10 业务 + 2 商业 + 10 项目"],
        ["FDE 业务真源", "用户确认口述 + 标准化指引", "不再使用 OCR 逐字稿作为业务、报价或网页文案依据"],
        ["怎么修改", "优先编辑黄色列", "在“用户新文案”“确认状态”“备注”中直接填写"],
        ["建议操作", "保留 / 精简 / 重写 / 删除 / 待确认", "下拉选择"],
        ["确认状态", "未处理 / 修改中 / 已确认 / 已完成 / 已处理 / 暂不处理", "下拉选择"],
        ["P0", "上线前必须处理", "事实、跳转、假功能、资源缺失"],
        ["P1", "重要体验问题", "商业口径、事实来源、状态一致性"],
        ["P2", "结构与清理", "旧页面、重复入口、未渲染数据"],
    ]
    guide = add_sheet(
        wb,
        "00_使用说明",
        "AILA 页面路由与文案总表",
        "先看主界面总览，再沿路由层级核对；文案修改请直接填写黄色列。",
        ["项目", "当前值", "说明"],
        guide_rows,
        [24, 25, 80],
        COLORS["accent"],
    )
    guide.freeze_panes = "A5"

    main = add_sheet(
        wb,
        "01_主界面总览",
        "12 个主界面总览",
        "主界面是业务系统或一级内容入口；“子界面数”按用户能看到的界面类型统计。",
        ["编号", "主界面", "主入口路由", "子路由 / 模块", "界面数", "核心主题", "主要出口", "当前定位", "优先级", "用户修改备注"],
        main_rows,
        [9, 20, 24, 45, 10, 48, 34, 22, 10, 42],
        "B7791F",
    )
    add_validations(main, 4 + len(main_rows), priority_col="I")
    style_edit_columns(main, ["J"], 5, 4 + len(main_rows))

    routes = add_sheet(
        wb,
        "02_路由层级",
        "主界面 → 子界面路由树",
        f"共 {len(route_rows)} 个界面类型。28 个宇宙节点档案已逐条展开；动态 ID 页面按模板列出。",
        ["主界面", "父级路由", "子界面 / 模块", "路由", "层级", "主题", "页面性质", "访问方式", "主要跳转", "已知问题", "本地预览"],
        route_rows,
        [20, 26, 28, 38, 10, 45, 18, 16, 32, 48, 18],
        "5F8178",
    )
    add_preview_links(routes, "D", "K", 5, 4 + len(route_rows))

    copies = add_sheet(
        wb,
        "03_文案明细",
        "逐条文案修改表",
        "“当前文案”来自现有源码；请在黄色“用户新文案”列填写最终版本，不要直接覆盖当前文案。",
        ["主界面", "路由", "界面 / 模块", "文案位置", "文案类型", "当前文案", "建议操作", "用户新文案", "确认状态", "备注 / 依据", "本地预览"],
        copy_rows,
        [20, 34, 30, 22, 16, 82, 13, 82, 14, 48, 18],
        "D97706",
    )
    add_validations(copies, 4 + len(copy_rows), action_col="G", status_col="I")
    style_edit_columns(copies, ["H", "I"], 5, 4 + len(copy_rows))
    add_preview_links(copies, "B", "K", 5, 4 + len(copy_rows))
    copies.conditional_formatting.add(
        f"G5:G{4 + len(copy_rows)}",
        FormulaRule(formula=['G5="删除"'], fill=PatternFill("solid", fgColor=COLORS["warn"])),
    )
    copies.conditional_formatting.add(
        f"I5:I{4 + len(copy_rows)}",
        FormulaRule(formula=['I5="已确认"'], fill=PatternFill("solid", fgColor=COLORS["ok"])),
    )

    fde = add_sheet(
        wb,
        "04_FDE确认口径",
        "FDE 已确认口径与网页逐项对照",
        "以用户确认口述和标准化指引为业务真源；“用户调整意见”和“确认状态”可继续修改。",
        ["类别", "项目", "用户确认口径", "/aila 当前呈现", "宇宙节点当前呈现", "对照结论", "用户调整意见", "确认状态"],
        fde_rows,
        [16, 28, 72, 58, 58, 48, 34, 16],
        "9B755E",
    )
    add_validations(fde, 4 + len(fde_rows), status_col="H")
    style_edit_columns(fde, ["G", "H"], 5, 4 + len(fde_rows))

    issues = add_sheet(
        wb,
        "05_问题清单",
        "上线前问题与文案真实性检查",
        "问题不只包括文案，也包括假按钮、硬编码数据、错误跳转和资源缺失。",
        ["优先级", "路由", "问题类型", "界面文案 / 功能", "实际行为", "风险", "建议处理", "状态", "负责人 / 备注"],
        issue_rows,
        [10, 34, 18, 38, 52, 32, 48, 16, 35],
        "A4472E",
    )
    add_validations(issues, 4 + len(issue_rows), status_col="H", priority_col="A")
    style_edit_columns(issues, ["H", "I"], 5, 4 + len(issue_rows))

    for ws in wb.worksheets:
        ws.sheet_view.zoomScale = 85
        ws.sheet_view.zoomScaleNormal = 85
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        ws.page_margins.left = 0.25
        ws.page_margins.right = 0.25
        ws.page_margins.top = 0.5
        ws.page_margins.bottom = 0.5

    wb.active = wb.sheetnames.index("01_主界面总览")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT)

    check = load_workbook(OUTPUT, read_only=True, data_only=False)
    summary = {
        "output": str(OUTPUT),
        "sheets": check.sheetnames,
        "main_rows": check["01_主界面总览"].max_row - 4,
        "route_rows": check["02_路由层级"].max_row - 4,
        "copy_rows": check["03_文案明细"].max_row - 4,
        "fde_rows": check["04_FDE确认口径"].max_row - 4,
        "issue_rows": check["05_问题清单"].max_row - 4,
    }
    check.close()
    return summary


if __name__ == "__main__":
    print(json.dumps(build_workbook(), ensure_ascii=False, indent=2))
