export type DeepEvolutionsCase = {
  slug: string;
  title: string;
  summary: string;
  industryGroup: string;
  kind: string;
  url: string;
  sourceRetrievedAt: string;
  verificationStatus: "not_independently_verified";
};

const sourceRetrievedAt = "2026-10-07";

const rows = [
  ["project-24desk", "24desk：信息管理助手", "以本地优先架构连接消息、邮件、日历与任务，将回复草稿、确认队列和端侧执行组织为可追溯的信息工作系统。", "企业与专业服务", "产品项目", "https://deepevolutions.com/cases/project-24desk"],
  ["project-aceclaw", "ACE Claw", "将企业增长诊断转成渐进式对话与报告工作台，区分事实、推断和待验证项，支持顾问带着上下文继续服务。", "企业与专业服务", "产品项目", "https://deepevolutions.com/cases/project-aceclaw"],
  ["project-aila", "AILA 企业工具矩阵", "以企业工具矩阵呈现获客、销售、运营与客服等工作路径，让团队通过实际操作识别适合验证的 AI 场景。", "企业与专业服务", "能力演示", "https://deepevolutions.com/cases/project-aila"],
  ["project-aipm-course", "AIPM 陪跑课程：以真实项目组织 AI 产品实践", "以真实项目贯穿问题验证、MVP、AI 方案、开发与测试，形成面向 AI 产品实践的项目制课程框架。", "文化、教育与创意", "工程方法", "https://deepevolutions.com/cases/project-aipm-course"],
  ["project-antianxiety", "AntiAnxiety 健康管理闭环", "连接训练计划、身体状态、恢复行动与阶段复盘，将持续反馈组织为具体的健康管理动作。", "健康科技", "产品项目", "https://deepevolutions.com/cases/project-antianxiety"],
  ["project-antios", "Antios 健康状态产品实验", "在 iOS 产品实验中，将可穿戴设备的心率与睡眠记录转成可理解的状态变量、解释与反馈路径。", "健康科技", "产品项目", "https://deepevolutions.com/cases/project-antios"],
  ["project-bid-agent", "智能招标工作台", "分层管理招标文件、企业资料与项目知识，提取评分规则和强制条款，生成带来源依据的方案材料。", "企业与专业服务", "企业交付工作台", "https://deepevolutions.com/cases/project-bid-agent"],
  ["project-commercial-poster-workshop", "商用级电商自动化海报工坊", "按商品、人物、场景、渠道与尺寸组织批量电商物料生产，将生成候选与人工选片、修正和版本确认衔接。", "零售与电商", "企业交付工作台", "https://deepevolutions.com/cases/project-commercial-poster-workshop"],
  ["project-cosic", "Cosic 桌面音乐系统", "在桌面音乐系统中连接音乐理解、搜索、歌单策划与本地播放控制，让场景输入对应实际播放行为。", "文化、教育与创意", "产品项目", "https://deepevolutions.com/cases/project-cosic"],
  ["project-crossborder-inquiry-quote", "通用电商协同 OS", "以跨境 B2B 询盘为教学场景，演示需求抽取、产品合规、库存物流、报价草稿与人工审批的协作设计。", "零售与电商", "教学案例", "https://deepevolutions.com/cases/project-crossborder-inquiry-quote"],
  ["project-dewu-image", "得物多模态模型 Cutout 1.1", "以商品批次组织背景匹配、上身图合成、异常重试与人工质检，让多模态素材生产与文件交付对应同一任务记录。", "零售与电商", "企业交付工作台", "https://deepevolutions.com/cases/project-dewu-image"],
  ["project-ecommerce-product-radar", "电商爆品筛查雷达", "以互动、增长与账号体量构建选品规则，批量组织内容候选池，并保留业务人员的二次筛选依据。", "零售与电商", "企业交付工作台", "https://deepevolutions.com/cases/project-ecommerce-product-radar"],
  ["project-efood-claw", "Efood Claw：食品贸易 AI 工作台", "围绕食品贸易的规格、库存、运税与合规规则，连接桌面任务、网站询盘、资料审批和持续执行的企业工作台。", "零售与电商", "产品项目", "https://deepevolutions.com/cases/project-efood-claw"],
  ["project-eshop-operations-expert", "E-Shop 运营专家", "围绕商品身份、数据版本与统一业务口径，构建可复现的电商分析工作台，让 AI 建议对应具体资料与审批记录。", "零售与电商", "产品项目", "https://deepevolutions.com/cases/project-eshop-operations-expert"],
  ["project-evo-agent", "Evo Agent：经营任务与审批工作台", "将经营台账、业务规则、Agent 任务和人工审批组织为 Windows 工作台，保留执行依据、版本与交付回执。", "企业与专业服务", "产品项目", "https://deepevolutions.com/cases/project-evo-agent"],
  ["project-expert-agent", "企业微信专家 Agent", "以企业微信承接业务诊断，将准备度、证据、风险和优先级组织为可复核的报告与行动清单。", "企业与专业服务", "企业交付工作台", "https://deepevolutions.com/cases/project-expert-agent"],
  ["project-folvar", "Folvar：纸质包装罐 SEO 独立站", "面向国际品牌采购，将包装搜索内容、产品方案、AI 需求澄清与制造工程依据连接为可持续运营的 B2B 项目入口。", "工业与制造", "产品项目", "https://deepevolutions.com/cases/project-folvar"],
  ["project-geoflow", "GEOFlow：开源内容工程与多站点分发", "以开源系统呈现知识检索、内容生成、审核与多站点分发的工程结构，为持续内容运营提供可研究的实践参考。", "企业与专业服务", "产品项目", "https://deepevolutions.com/cases/project-geoflow"],
  ["project-get-ai-coach", "AI Enterprise Coach：企业 AI 落地教练", "以客户、顾问与准客户三端组织企业 AI 服务，将成熟度诊断、场景扫描和六阶段路线图转成项目工作台。", "企业与专业服务", "产品项目", "https://deepevolutions.com/cases/project-get-ai-coach"],
  ["project-guangtuo", "广拓生物：产品目录与 3D 包装配置", "将产品目录与交互式 3D 包装配置结合，通过容量、材质、颜色和文字选项组织可视化产品沟通。", "健康科技", "能力演示", "https://deepevolutions.com/cases/project-guangtuo"],
  ["project-immigration-business-console", "移民服务公司 AI 中控教学案例", "以专业服务公司为教学场景，连接内容、销售、顾问、渠道与客户案件工作台，呈现有权限和审批的协作体系。", "企业与专业服务", "教学案例", "https://deepevolutions.com/cases/project-immigration-business-console"],
  ["project-justdoger", "苟住了：低压情绪陪伴互动 PWA", "围绕低压力打卡、呼吸练习与轻量互动设计移动 PWA，结合本地持久化、离线使用和用户分享。", "健康科技", "产品项目", "https://deepevolutions.com/cases/project-justdoger"],
  ["project-kemo", "Kemo 研究交付系统", "连接访谈录音、转写、术语复核与研究文章交付，让专业表达能够回到原始材料与审校记录。", "企业与专业服务", "产品项目", "https://deepevolutions.com/cases/project-kemo"],
  ["project-lotus", "Lotus Agent 运行层", "将项目规则、技能路由、现场判断与质量验证组织为 Agent 运行方法，形成可读取、可复核的工程资产。", "科技与金融", "工程方法", "https://deepevolutions.com/cases/project-lotus"],
  ["project-lusie", "国家体育总局 AI 工程赛事", "连接 AI 概念设计、3D 建模、长任务恢复与 STL 文件交付，将青少年工程赛事的创作过程转成可追溯的工作路径。", "工业与制造", "产品项目", "https://deepevolutions.com/cases/project-lusie"],
  ["project-master-connecter", "Master Connecter：生意伙伴与圈子协作平台", "连接 Web 与微信小程序，将业务画像、伙伴关系和圈子协作组织为带字段权限的资源对接平台。", "企业与专业服务", "产品项目", "https://deepevolutions.com/cases/project-master-connecter"],
  ["project-maxkyglobal", "Maxky：可持续餐旅产品供应链官网", "面向国际采购，以应用场景、材料、打样、质量与出口交付组织 B2B 供应链官网原型。", "工业与制造", "产品项目", "https://deepevolutions.com/cases/project-maxkyglobal"],
  ["project-moviepainter", "MoviePainter 电影海报风格生成器", "将海报参考、场景、年代、构图与人物位置转成可调生成参数，支持多图比较、历史版本与图像下载。", "文化、教育与创意", "产品项目", "https://deepevolutions.com/cases/project-moviepainter"],
  ["project-new-media-copilot", "NewMediaCopilot：TikTok AI 视频助手", "以本地优先工作台组织 TikTok 选题、分段脚本、视觉素材和发布复盘，保留候选审核与单集版本快照。", "文化、教育与创意", "产品项目", "https://deepevolutions.com/cases/project-new-media-copilot"],
  ["project-pathpilot", "PathPilot 求职 Agent 与面试知识库", "以求职者档案组织岗位线索、简历版本、申请进度与面试知识，让准备、执行和复盘形成持续工作路径。", "企业与专业服务", "产品项目", "https://deepevolutions.com/cases/project-pathpilot"],
  ["project-primary-literacy-assistant", "词语大爆炸：小学 AI 识字助手", "将识字、组词、表达和故事创作连接为自适应学习路径，配套家长报告、多儿童档案与作品版本管理。", "文化、教育与创意", "产品项目", "https://deepevolutions.com/cases/project-primary-literacy-assistant"],
  ["project-quantmax", "QuantMAx 量化信号产品实验", "围绕市场变量、候选信号和风险提示设计量化产品实验，通过解释界面呈现信号依据与策略边界。", "科技与金融", "产品项目", "https://deepevolutions.com/cases/project-quantmax"],
  ["project-senze", "森泽：服装 AI 内容生产中台", "将商品素材、图像与视频任务、品牌版本、人工质检和发布协作组织为企业级内容生产系统，支持批量处理与中断恢复。", "零售与电商", "企业交付工作台", "https://deepevolutions.com/cases/project-senze"],
  ["project-sinceforge-os", "SinceForge OS：把目标，变成系统", "以本地优先架构统一企业 AI 应用、知识、数据与长任务，通过权限审批和运行合同管理从目标到成果的执行过程。", "企业与专业服务", "产品项目", "https://deepevolutions.com/cases/project-sinceforge-os"],
  ["project-survey-decision-system", "咨询行业问卷统计与智能决策系统", "将问卷字段、评分口径、统计分析与报告生成标准化，建立能够重复运行并由顾问复核的咨询交付流程。", "企业与专业服务", "企业交付工作台", "https://deepevolutions.com/cases/project-survey-decision-system"],
  ["project-training-system", "2026 闭门课训练系统", "将认知判断、案例拆解、工具实践与企业路线图结合，组织从课堂理解到负责人行动的闭门训练。", "企业与专业服务", "工程方法", "https://deepevolutions.com/cases/project-training-system"],
  ["project-tubexpert", "TubeXpert：纸管在线配置与询价站", "面向全球采购，将纸管尺寸、材质、印刷与数量组织为带 3D 预览的配置器，并衔接询盘和工厂确认。", "工业与制造", "产品项目", "https://deepevolutions.com/cases/project-tubexpert"],
  ["project-vibe-control", "Vibe Control：Windows 语音与遥控操作入口", "为 Windows AI 编程流程设计语音与遥控入口，将设备、录音、按键和工具动作转成可配置的本地操作路径。", "企业与专业服务", "产品项目", "https://deepevolutions.com/cases/project-vibe-control"],
  ["project-video-platform", "图生视频一致性工作台", "以产品四视图、一致性规则和分镜约束图生视频，再通过任务管理、后期检查与交付保留产品形态。", "零售与电商", "企业交付工作台", "https://deepevolutions.com/cases/project-video-platform"],
  ["project-violinmaster", "ViolinMaster 练习诊断工作台", "将练习录音与曲谱段落对齐，把诊断反馈转成可定位的练习动作，并记录持续练习与复盘。", "文化、教育与创意", "产品项目", "https://deepevolutions.com/cases/project-violinmaster"],
  ["project-weld-vision", "焊缝视觉检测工作台原型", "将点云与高度图的焊缝测量、基准平面和规则版本结合，输出可定位的检测结果与人工复核状态。", "工业与制造", "能力演示", "https://deepevolutions.com/cases/project-weld-vision"],
  ["project-xhs-automation", "小红书内容生产与审核工具", "将选题、授权素材、渠道草稿、质量检查和发布确认组织为内容工作台，保留审核责任与版本记录。", "零售与电商", "企业交付工作台", "https://deepevolutions.com/cases/project-xhs-automation"],
] as const;

export const deepEvolutionsCases: readonly DeepEvolutionsCase[] = rows.map(
  ([slug, title, summary, industryGroup, kind, url]) => ({
    slug,
    title,
    summary,
    industryGroup,
    kind,
    url,
    sourceRetrievedAt,
    verificationStatus: "not_independently_verified" as const,
  }),
);

export const deepEvolutionsCaseGroups = [
  "全部行业",
  "企业与专业服务",
  "零售与电商",
  "工业与制造",
  "健康科技",
  "科技与金融",
  "文化、教育与创意",
] as const;
