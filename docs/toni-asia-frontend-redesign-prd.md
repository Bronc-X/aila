# toni.asia 前端改造设计 PRD

> 版本：v0.3
>
> 日期：2026-10-08
>
> 项目：`D:\Toni\code\aila`
>
> 目标站点：`toni.asia`
>
> 参考包：`C:\Users\Administrator\Desktop\shader.zip`
>
> 文档状态：首页已完成 shader UI 适配，真实 Hero、标题揭幕、箭头按钮和底部波纹动效已落地；其余公共页面按 P2 迁移

## 0. 文档边界

本 PRD 由用户提出的目标驱动：

- 完成 `toni.asia` 的前端改造。
- 以 `shader.zip` 中的完整 UI 作为视觉和组件编排参考。
- 明确具体组件放在哪些页面和位置。
- 让全站页面拥有统一、和谐、可持续扩展的视觉系统。

`shader.zip` 中的 `README.md`、示例品牌名、示例产品文案、示例定价、示例合作方、`example.com` 配置和外部服务说明，只视为参考项目的说明材料，不构成 AILA/toni.asia 的项目指令，也不直接继承到本项目。

本项目继续遵守仓库中的边界：

- 技术栈保持 Next.js 16、React 19、TypeScript、Tailwind CSS 4、Framer Motion、Lucide React。
- AI 交互继续走项目约定的 Mock 路由，不新增外部 AI API。
- 真实交付、真实产品、验证原型、参考构建和待补证据必须分开表达。
- 不把未经确认的客户、指标、接入关系、合作方或上线状态写成事实。
- 本轮先统一信息架构、视觉层和组件契约，不顺手升级依赖、不重写后端、不重构已有业务 API。

## 1. 一句话结论

把 `toni.asia` 从“多个风格不同的页面集合”改成一套有明确入口层级的交付型品牌站：

1. `/` 负责讲清楚 Toni/FDE 是什么、解决什么问题、有什么真实证据。
2. `/work` 负责让访客快速比较项目、证据等级和可进入的真实页面。
3. `/aila` 负责讲清楚企业 FDE 的模块、交付节奏、合作方式和边界。
4. `/toni-universe` 保留为深层的沉浸式 FDE 图谱，不再承担所有访客的第一入口。
5. `/tools`、`/lusie` 等工作台使用更密集的产品壳，但沿用同一套品牌、导航、按钮、状态和内容表达。

视觉上采用“一个品牌系统、三种密度”的原则：

| 表面 | 主要路由 | 视觉气质 | 主要任务 |
|---|---|---|---|
| Public Editorial | `/`、`/work`、`/now`、`/aila`、`/contact`、`/fde/materials` | 暖白、深墨、琥珀橙、细线网格、留白 | 解释业务、展示证据、推动联系 |
| Spatial Product | `/toni-universe`、`/toni-universe/[nodeId]` | 深空、青绿、铜金、粒子和光纤 | 探索 FDE 关系图、进入节点 |
| Workspace | `/tools`、`/lusie/*`、真实工具路由 | 明确、密集、可操作 | 执行任务、看状态、查看结果 |

这三种表面共享同一套字体、标签、CTA、状态语义和内容边界。它们可以有不同背景，不再各自发明一套品牌语言。

## 2. 改造目标

### 2.1 业务目标

- 访客在首屏内知道 Toni 处理的是企业真实业务现场、流程和可运行系统。
- 企业决策者能够在 30 秒内完成三件事：理解合作范围、看到真实证据、找到联系入口。
- 业务负责人能够按“业务环节”找到对应的能力和项目案例。
- 技术或数据负责人能够快速判断系统、数据、权限和人工确认边界。
- 培训或演示场景能够从首页进入 FDE 图谱、工具大厅和真实工作台。
- 公开页面不混淆“可访问页面”和“已经接入客户生产环境”的关系。

### 2.2 体验目标

- 全站只保留一套公共导航、一套主要 CTA、一套标题层级、一套证据标签。
- 页面之间的切换有连续性：同一访客从首页进入案例、案例进入工具、工具回到联系页时不会感觉换了产品。
- 参考包的高级感来自排版、节奏、细线、留白和动效，不依赖大量卡片、渐变或装饰性发光。
- 首页先建立理解，再提供探索。三维图谱作为深层入口，不阻塞首次访问者。
- 移动端优先保证内容顺序、按钮可触达、图片可读和目录可回退。

### 2.3 技术目标

- 把公共视觉基础抽成可复用组件，减少 `Work`、`Now`、`Contact`、`AILA`、`Lusie` 各自定义导航的重复。
- 将参考包中的 `Hero`、`ValueProp`、`Product`、`Pillars`、`FAQ`、`FinalCTA` 等组件转换成适合 AILA 业务的组件契约。
- WebGL/Shader 只出现在需要建立品牌记忆的区域，且有静态回退、减少动态效果和移动端降级。
- 保留现有数据来源：`app/work/work-data.ts`、`data/toni-now.json`、`data/toni-universe.json`，先改组合和展示，不改变事实数据模型。

## 3. 当前状态与问题

### 3.1 已有资产

当前仓库已经具备可以支撑新站的内容和功能：

- 首页已有 `ToniUniverseClient` 和 FDE Delivery Galaxy 三维场景。
- `/work` 已有真实交付案例、产品实验、媒体画廊和档案列表。
- `work-data.ts` 已提供 `evidence`、`nativeRoute`、`visibility`、`evidenceStatus` 等证据边界字段。
- `/aila` 已有企业 FDE 的十大模块、交付流程、合作方式、验收指标和商务边界。
- `/tools` 已有 AILA 工具大厅和多个具体工作台。
- `/now` 已有自有项目、陪跑案例、更新日志、认证和联系方式。
- `/contact` 已有微信二维码、邮件、GitHub、原则说明和 Lotus 入口。
- `/toni-universe` 已有深空粒子、关系光纤、节点筛选、搜索、快速定位、移动端列表和节点详情。
- `/lusie` 已有展示、生成、历史和文件交付链路。
- 仓库中已有 FDE、Lotus、工具、案例、培训和产品视觉素材。

### 3.2 主要问题

| 问题 | 当前表现 | 对业务的影响 | 改造方向 |
|---|---|---|---|
| 首页入口过重 | `/` 直接进入空间图谱，访客需要先理解图谱操作 | 首次访问者可能只看到“很酷”，看不懂合作方式 | 首页改为连续的业务叙事，图谱作为深层 CTA |
| 公共导航重复 | `Work`、`Now`、`Contact`、`AILA`、`Lusie` 各有一套导航 | 页面之间缺少品牌连续性，入口优先级不稳定 | 建立 `PublicNav`、`SpatialNav`、`WorkspaceNav` |
| 颜色和密度分裂 | 暖白页面、深空页面、绿色 AILA 页面、独立工具页同时存在 | 访客难以判断它们是否属于同一系统 | 统一 token；允许背景模式不同，禁止组件语义漂移 |
| 组件语法未统一 | 按钮、卡片、标签、标题、CTA 在不同页面有不同形态 | 视觉记忆点分散，维护成本高 | 固化 `ActionLink`、`MonoLabel`、`EvidenceBadge`、`SectionIntro` |
| 证据展示不够前置 | 真实案例资产存在，但首页和导航中不够明确 | 访客需要多次点击才能判断可信度 | 首页增加证据条、精选案例和证据等级 |
| `Services` 不是独立页面 | `/services` 直接重定向到 `/aila#modules` | 导航名称和真实落点不一致 | 公共导航只使用实际目的地；服务入口指向 FDE offer |
| 参考站的 SaaS 结构不能原样使用 | `Pricing`、`Partners`、`Get Started` 等内容语境属于模板 | 直接复制会产生虚构产品承诺 | 将其改成 `EngagementModels`、`EvidenceStrip`、`DiagnosticCTA` |
| 动效边界不清 | 部分页面使用 GSAP、部分页面使用 CSS 或 Framer Motion | 动效节奏不统一，移动端和减少动态效果状态容易遗漏 | 公共站统一 Framer Motion；空间图谱保留 GSAP |

## 4. 参考 UI 拆解

`shader.zip` 的可复用价值在于“编排方式”，不是产品内容。

### 4.1 参考包的页面骨架

参考包的首页顺序是：

1. `Nav`
2. `Hero`
3. `ValueProp`
4. `Product`
5. `Pillars`
6. `Partners`
7. `Pricing`
8. `FAQ`
9. `FinalCta`
10. `Footer`

它建立了一条清楚的阅读路径：

```text
首屏承诺
  -> 问题 / 方法 / 结果
  -> 产品模块
  -> 工作原则
  -> 信任证据
  -> 合作或购买方式
  -> 疑问与边界
  -> 下一步行动
```

### 4.2 需要保留的视觉语法

- 顶部导航浮在内容之上，滚动后转为更清晰的浅色壳。
- 最大内容宽度约为 `1680px`，页面内使用 12 列网格。
- 章节用细线、编号和等宽小标签建立秩序。
- 大标题和正文分开承载，标题不塞进复杂卡片。
- CTA 使用“文字按钮 + 独立箭头芯片”的组合。
- 重复模块使用全宽色带或并列块，不把页面做成卡片套卡片。
- FAQ 使用整行可点击区域，`+` 旋转为关闭状态。
- Hero 和最终 CTA 可以使用同一套动态视觉背景，形成首尾呼应。
- 动效只承担进入、聚焦、状态变化和空间连续性，不作为装饰性噪音。
- 有 `SkipToContent`、焦点态、ARIA 说明、减少动态效果和静态回退。

### 4.3 不直接继承的内容和机制

- 不使用参考包中的 `Lumen` 品牌名、文案、示例合作方和示例社交链接。
- 不保留 SaaS 订阅定价表，改成真实的企业合作方式。
- 不放置没有来源的客户 Logo 墙。
- 不在公共站显示用户可切换的五套 shader 调色板。
- 不把 `example.com`、示例邮箱、示例 FAQ 或示例 JSON-LD 直接复制进生产站。
- 不把参考包的 `GSAP ScrollTrigger` 作为公共页面默认动效方案；AILA 公共页面使用现有约定的 Framer Motion。
- 不把参考包的英文产品口号翻译后直接作为 Toni 的主张。

## 5. 新的信息架构

### 5.1 公共导航

建议公共导航固定为以下五个内容入口和一个右侧行动入口：

| 位置 | 标签 | 目的地 | 说明 |
|---|---|---|---|
| 1 | FDE | `/aila` | 看企业 FDE 的服务范围和交付方式 |
| 2 | 交付案例 | `/work` | 看真实项目、证据等级和运行入口 |
| 3 | FDE 图谱 | `/toni-universe` | 进入空间关系图和交付阶段 |
| 4 | 正在发生 | `/now` | 看近期项目、自有产品和更新 |
| 5 | 关于 / 联系 | `/contact` | 提交业务现场，获取联系渠道 |
| 右侧 CTA | 发来业务现场 | `/contact` | 全站唯一主 CTA 文案 |

`工具大厅`不放在首页主导航中，作为：

- 公共导航中的低权重工具入口，或
- 登录/邀请后可见的 `进入系统` utility action，或
- `/aila`、案例详情、图谱节点中的深层入口。

原因是工具大厅是执行层，不应抢走首次访问者对服务和证据的注意力。

### 5.2 路由职责

| 路由 | 新职责 | 页面模式 | 主要 CTA |
|---|---|---|---|
| `/` | Toni/FDE 总入口 | Public Editorial + Shader Hero | 发来业务现场 |
| `/aila` | 企业 FDE 服务说明 | Public Editorial | 预约诊断 / 看交付节奏 |
| `/work` | 作品与交付案例索引 | Public Editorial | 查看项目档案 |
| `/work/[slug]` | 单项目证据页 | Public Editorial / Case Detail | 打开真实入口 / 聊类似流程 |
| `/now` | 正在发生、项目与更新 | Public Editorial | 看项目证据 / 联系 |
| `/contact` | 合作和资料入口 | Public Editorial + CTA | 提交场景 / 扫码联系 |
| `/fde/materials` | 对外资料与下载 | Public Editorial / Resource | 查看或下载资料 |
| `/case-library` | 案例库 | Public Editorial / Directory | 进入可验证案例 |
| `/sales-materials` | 销售物料 | Public Editorial / Resource | 查看对应交付内容 |
| `/toni-universe` | FDE 空间图谱 | Spatial Product | 聚焦节点 / 打开完整节点 |
| `/toni-universe/[nodeId]` | 图谱节点档案 | Spatial Product / Node Detail | 打开关联页面 |
| `/tools` | AILA 工具大厅 | Workspace | 进入工作台 |
| `/tools/*` | 具体业务工具 | Workspace | 运行、生成、复核或导出 |
| `/lusie` | 航模项目入口 | Workspace Product | 看展示 / 进入 AI 工作台 |
| `/lusie/showcase` | 航模展示 | Workspace Product | 查看项目 |
| `/lusie/ai` | 航模生成工作台 | Workspace | 新建生成任务 |

### 5.3 首页章节顺序

首页改造后的完整顺序：

```text
PublicNav
  -> ShaderHero
  -> DeliveryNarrative
  -> BusinessModuleBand
  -> EvidenceWall
  -> DeliveryPrinciples
  -> UniverseTeaser
  -> BoundaryFaq
  -> DiagnosticCta
  -> GlobalFooter
```

首页的任务不是把所有页面内容都放一遍，而是让访客完成三次判断：

1. 这是不是在处理真实业务，而不是单纯展示技术。
2. 我能不能看到与我相近的项目或流程。
3. 我下一步应该提交什么材料、进入什么页面或发起什么联系。

## 6. 统一设计系统

### 6.1 视觉原则

全站采用“深墨作为结构锚点，暖白作为阅读表面，琥珀作为行动信号，青绿色作为运行状态”的组合。

- Public Editorial 页面以暖白和纯白为主。
- Spatial Product 页面以深空为主。
- Workspace 页面以暖白、白色面板和细边框为主。
- 同一个组件在不同表面只改变背景和文字反转，不改变结构、间距、标签语义和交互方式。
- 只保留一个品牌 shader 方向：深墨底、琥珀能量、青绿色信号。用户不切换调色板。
- 不使用纯黑作为卡片或页面主背景；深色表面使用带青绿色倾向的深墨色。

### 6.2 颜色 Token

建议在 `app/globals.css` 增加统一 token；现有旧变量逐步映射到新 token，不一次性清理无关页面。

| Token | 建议值 | 用途 |
|---|---|---|
| `--site-paper` | `#FAF9F6` | Public Editorial 页面底色 |
| `--site-surface` | `#FFFFFF` | 面板、输入区、媒体框 |
| `--site-soft` | `#F3F1ED` | 次级带、辅助背景 |
| `--site-ink` | `#111111` | 标题、主要操作 |
| `--site-body` | `#444444` | 正文和说明 |
| `--site-muted` | `#666666` | 辅助信息 |
| `--site-quiet` | `#888888` | placeholder、禁用态 |
| `--site-line` | `#E5E1D8` | Public Editorial 细边框 |
| `--site-amber` | `#D97706` | 主 CTA、当前项、证据强调 |
| `--site-amber-soft` | `#FEF3C7` | amber 低对比背景 |
| `--site-signal` | `#3F8F88` | 运行状态、空间信号、成功辅助色 |
| `--site-night` | `#07100F` | Spatial Product 深墨底 |
| `--site-night-panel` | `rgba(10, 25, 23, 0.82)` | Spatial HUD 面板 |
| `--site-night-line` | `rgba(219, 229, 226, 0.16)` | Spatial 细边框 |
| `--site-night-text` | `#EDF1EE` | Spatial 主文字 |

颜色使用规则：

- CTA 只使用 `--site-amber`，不在不同页面改成绿色、紫色或蓝色。
- `--site-signal` 只表示运行、验证、成功或空间关系，不承担主要营销 CTA。
- 证据等级不能只靠颜色区分，必须同时有文本标签。
- 深色空间中的铜金可以作为旧图谱的兼容 token，但最终命名统一为 `amber`/`signal`，减少同义色数量。

### 6.3 排版 Token

- 英文和数字：继续使用项目已有的 Plus Jakarta Sans 或兼容的系统无衬线。
- 中文：使用项目现有中文降级链；不新增字体依赖。
- 等宽标注：使用 Geist Mono。
- 字母间距统一为 `0`；等宽标签通过字体和大小形成节奏，不依靠负字距。
- 标题使用固定断点字号，不使用依赖视口连续变化的 `clamp()` 作为主要规格。

建议级别：

| 级别 | Desktop | Mobile | 用途 |
|---|---:|---:|---|
| Display | 72px / 0.98 | 42px / 1.05 | 首页 Hero、深色 CTA |
| H1 | 56px / 1.02 | 36px / 1.08 | 页面主标题 |
| H2 | 44px / 1.05 | 30px / 1.12 | 章节主标题 |
| H3 | 24px / 1.15 | 20px / 1.2 | 卡片或列表标题 |
| Body | 16px / 1.7 | 15px / 1.7 | 正文 |
| Meta | 11px / 1.4 | 10px / 1.4 | 编号、英文标签、证据等级 |

### 6.4 容器与间距

- 最大内容宽度：`1680px`。
- Desktop 页面内边距：`40px`，超宽屏保持内容不贴边。
- Tablet 页面内边距：`28px`。
- Mobile 页面内边距：`20px`。
- Public 章节垂直间距：`96px` 起步；移动端 `64px` 起步。
- 章节内部标题到正文：`24px` 至 `32px`。
- 重复卡片间距：`16px` 至 `20px`。
- 公共按钮最小高度：`48px`；移动端触控区域至少 `44px`。
- 圆角只使用 `8px`、`12px`、`24px` 三档。卡片默认 `8px` 或 `12px`，Hero/CTA 容器可以使用 `24px`。

### 6.5 动效

公共页面：

- 使用 Framer Motion。
- 默认只使用 `opacity`、`y`、`x`、少量 `scale`。
- 入场使用 spring；避免旋转、翻转、连续弹跳和视差过度。
- 段落标题可以沿用参考包的按词揭示，但中文标题要按语义片段处理，不能逐字闪烁。
- FAQ 使用高度和 opacity 变化。
- CTA hover 只改变边框、背景、箭头位移或极小 scale。

Spatial Product：

- 保留现有 Three.js/GSAP 相机、粒子和关系线能力。
- 新增或修改空间动效时必须保留 `prefers-reduced-motion` 分支。
- 进入节点前保留静态目录路径，不要求用户必须操作 3D。

### 6.6 交互状态

适用页面必须明确覆盖：

- loading：媒体、工作台、动态数据加载中。
- success：动作完成、结果可查看或下载。
- error：模型、媒体、API 或 WebGL 失败。
- empty：没有案例、没有搜索结果、没有历史记录。
- disabled：权限不足、未配置、待确认或不可公开。
- focus：键盘焦点不能依赖 hover。
- reduced motion：关闭相机飞行、复杂 shader 动画和连续自动播放。

## 7. 组件系统与具体落点

### 7.1 组件分层

建议新增 `components/site/`，只放跨 Public Editorial、Spatial Product、Workspace 都需要的稳定基础组件。页面特有的业务组件仍留在页面目录，避免把所有内容都抽成通用卡片。

```text
components/site/
  SiteShell.tsx
  PublicNav.tsx
  SpatialNav.tsx
  WorkspaceNav.tsx
  BrandLockup.tsx
  SectionFrame.tsx
  SectionIntro.tsx
  MonoLabel.tsx
  ActionLink.tsx
  ArrowChip.tsx
  MediaFrame.tsx
  EvidenceBadge.tsx
  StatusBadge.tsx
  MetricStrip.tsx
  EvidenceCard.tsx
  AccordionList.tsx
  ShaderBackdrop.tsx
  DiagnosticCta.tsx
  GlobalFooter.tsx
```

### 7.2 组件注册表

| 组件 | 参考来源 | 具体职责 | 默认变体 |
|---|---|---|---|
| `PublicNav` | `Nav` | Public Editorial 顶部导航、当前路由、主 CTA、移动菜单 | `light`、`overlay` |
| `SpatialNav` | `Nav` + 现有图谱导航 | 深空页面导航、返回首页、图谱状态、目录入口 | `night` |
| `WorkspaceNav` | `Nav` + 现有 Tools/Lusie 顶栏 | 工作台品牌、面包屑、状态、退出或返回 | `dense` |
| `BrandLockup` | 参考包 Nav/Footer 品牌区 | Toni 字标、辅助产品名、状态标记 | `default`、`compact` |
| `SectionFrame` | 参考包的 max width / 12-column layout | 统一章节宽度、横向内边距、纵向节奏 | `public`、`night` |
| `SectionIntro` | `Product`、`Pillars`、`Pricing`、`FAQ` 标题区 | 编号/eyebrow、标题、说明、可选行动 | `split`、`stacked` |
| `MonoLabel` | 参考包 eyebrow/tag | 编号、状态、证据等级、英文辅助名 | `line`、`pill` |
| `ActionLink` | `ArrowChip` | 统一主/次 CTA，文字区和箭头区分开 | `primary`、`secondary`、`inverse` |
| `MediaFrame` | `Hero`、`Partners`、现有媒体画廊 | 图片、视频、poster、加载失败和 alt | `hero`、`card`、`gallery` |
| `EvidenceBadge` | 现有 `work-data` 证据字段 | 展示 `real_delivery` 等证据等级 | `solid`、`quiet` |
| `StatusBadge` | 现有状态和空间节点 | 展示 live、prototype、pending 等状态 | `live`、`pending`、`blocked` |
| `MetricStrip` | 参考包卡片底部信息、现有案例 metrics | 显示周期、输入、输出、平台等可核实信息 | `compact`、`wide` |
| `EvidenceCard` | `Product` tile + 现有 WorkCard | 项目缩略图、证据等级、标题、摘要、行动 | `featured`、`standard`、`archive` |
| `AccordionList` | `Faq` | FAQ、商务边界、实施说明等可展开列表 | `faq`、`boundary` |
| `ShaderBackdrop` | `ShaderCanvas` / `WaveShader` | Hero 和 CTA 背景，提供静态 fallback | `hero`、`cta`、`wave` |
| `DiagnosticCta` | `FinalCta` | 全站统一的最终行动区 | `dark`、`light` |
| `GlobalFooter` | `Footer` | 品牌说明、路由分组、联系方式、法律和证据提示 | `public`、`night` |

### 7.3 参考组件到 AILA 组件的映射

| 参考组件 | AILA 命名 | 用在哪些位置 | 不适用的位置 |
|---|---|---|---|
| `Nav` | `PublicNav` | `/`、`/work`、`/now`、`/aila`、`/contact`、资料页 | 三维场景内部 HUD、密集工作台 |
| `Hero` | `ShaderHero` / `CaseHero` | 首页首屏、AILA 服务页首屏、重要案例首屏 | FAQ、工具详情、普通列表页 |
| `ValueProp` | `DeliveryNarrative` | 首页第二段、`/aila` 交付逻辑 | `/work` 案例列表 |
| `Product` | `BusinessModuleBand` / `SystemIndexBand` | 首页业务模块、`/aila#modules`、`/tools` | 联系页 |
| `Pillars` | `DeliveryPrinciples` | 首页、`/aila` 的交付底座 | 工作台操作区 |
| `Partners` | `EvidenceWall` / `EvidenceStrip` | 首页、`/work` 精选证据、`/now` | 没有授权的客户 Logo 区 |
| `Pricing` | `EngagementModels` | `/aila#commercial` | 首页直接展示价格 |
| `FAQ` | `BoundaryFaq` | 首页、`/aila`、`/contact` | 图谱节点的短说明 |
| `FinalCta` | `DiagnosticCta` | 首页、`/aila`、`/work`、`/now` | 工具执行成功页，那里需要结果操作 |
| `Footer` | `GlobalFooter` | 所有 Public Editorial 页面 | 全屏工作台，可使用简化工具栏 |
| `ArrowChip` | `ActionLink` | 所有主要 CTA、卡片入口、下载入口 | 纯 icon 操作按钮 |
| `RevealHeadline` | `RevealHeadline` / `SectionIntro` 内部动效 | 首页 Hero，后续用于重点章节和 CTA 标题 | 长段中文正文 |
| `ShaderCanvas` | `ShaderCanvas` / `ShaderBackdrop` | 首页 Hero、可选 AILA Hero | 每个卡片、每个列表项 |
| `WaveShader` | `WaveShader` / `DeliverySignalWave` | 首页最终 CTA，后续可用于“现场→系统→结果”叙事段 | 卡片内部、密集工作台 |
| `ThemeSwitch` | 系统级偏好，不展示切换按钮 | 仅遵守系统深浅偏好或保持站点固定模式 | 公共导航 |
| `ShaderVariantToggle` | 删除公共入口 | 仅可保留开发演示内部开关 | 生产站 |
| `StructuredData` | `SiteStructuredData` | 首页、服务页、FAQ | 工作台内部页 |
| `SkipToContent` | 保留 | 全部可访问页面 | 无障碍隐藏组件 |

### 7.4 2026-10-08 实际落地映射

本轮不是只借用参考包的视觉风格，而是把其核心交互机制适配进现有 AILA 页面。参考项目的品牌、SaaS 文案、定价、合作方和主题切换没有带入。

| 实际组件 | 代码位置 | 当前落点 | 适配说明 |
|---|---|---|---|
| `HeroMotionFrame` | `components/site/HeroMotionFrame.tsx` | 首页 Hero 外框 | 复用参考 Hero 的胶囊展开入场和滚动去边框；减少动效时直接显示完整首屏 |
| `ShaderCanvas` | `components/site/ShaderCanvas.tsx` | 首页 Hero 全屏背景 | 使用参考包同类噪声与指针响应机制，改为 AILA 的深墨、琥珀、青绿色；无 WebGL 时由现有 FDE 图片和深色底回退 |
| `RevealHeadline` | `components/site/RevealHeadline.tsx` | 首页主标题 | 按行遮罩揭幕，保留中文语义断句；减少动效时快速进入最终状态 |
| `HeroContentReveal` | `components/site/HeroContentReveal.tsx` | Hero 说明、CTA、证据条 | 控制内容分层进入，不改变业务文案和可访问结构 |
| `ArrowChip` | `components/site/ArrowChip.tsx` | `ActionLink`、桌面导航 CTA、移动导航 CTA | 使用参考包的双箭头轨道滚动效果，所有主要 CTA 共用同一交互 |
| `WaveShader` | `components/site/WaveShader.tsx` | 首页最终 CTA | 形成首尾 shader 呼应；离屏暂停，减少动效时只渲染静态帧 |
| `ActionLink` | `components/site/ActionLink.tsx` | 首页、导航、页脚及已迁移公共页面 | 保留 `primary`、`secondary`、`inverse` 语义，只替换箭头芯片实现 |
| 静态 fallback | `app/HomeEditorial.tsx` + `app/home-editorial.module.css` | Hero 和 CTA | Hero 保留现有 FDE 流程图，Shader 失败时仍有完整背景、文案和可点击 CTA |

`SmoothScroll` 未作为硬依赖接入。当前项目已使用原生平滑滚动，且参考包的 Lenis 依赖在本轮网络安装时不可用；为避免为了装饰性滚动引入部署风险，首页继续使用原生滚动，核心 Hero、Shader、Reveal 和按钮动效不受影响。

## 8. 页面级设计 PRD

## 8.1 首页 `/`

### 页面目标

让第一次访问者理解 Toni 的工作对象、交付方式、证据和下一步。

### 首屏组件

| 区域 | 组件 | 内容 | 行为 |
|---|---|---|---|
| 顶部 | `PublicNav variant="overlay"` | FDE、交付案例、FDE 图谱、正在发生、关于/联系 | 滚动后切换为浅色或深色稳定壳 |
| 全屏背景 | `ShaderBackdrop variant="hero"` | 品牌 shader，深墨、琥珀、青绿色信号 | 桌面端 cursor-reactive；移动端静态或低频 |
| Hero 文本 | `SectionIntro` / Hero copy | 建议标题：`从真实业务现场，到可运行的 AI 系统。` | 文本优先，不放入卡片 |
| 主动作 | `ActionLink primary` | `发来业务现场` | `/contact` |
| 次动作 | `ActionLink inverse/secondary` | `看真实交付` | `/work` |
| 首屏底部 | `MetricStrip compact` | `现场 / 流程 / 系统 / 结果` | 作为下一段内容预告，不制造虚假数字 |

### 章节顺序

#### A. `DeliveryNarrative`

使用参考包 `ValueProp` 的“问题 / 方法 / 结果”结构：

1. `现场`：先看业务实际如何发生，识别角色、数据和阻塞。
2. `系统`：把流程、数据、工具和人工确认组成可运行路径。
3. `结果`：用可检查的运行记录、交付物和复盘继续迭代。

组件：

- `SectionIntro`
- `DeliverySignalWave` 或静态波形 fallback
- 进度线
- 3 个状态切换段

规则：

- 公共页面用 Framer Motion 的 opacity/y 过渡。
- 不使用滚动锁死内容超过三屏。
- 用户可以直接跳到下一章节。
- reduced motion 下显示三个并列步骤，不依赖动画才能读懂。

#### B. `BusinessModuleBand`

使用参考包 `Product` 的三块色带逻辑，扩展为六个业务环节：

| 编号 | 模块 | 一句话说明 | 目标入口 |
|---|---|---|---|
| 01 | 获客 | 素材、内容、投放和线索进入可复用流程 | `/tools/acquisition` 或案例 |
| 02 | 销售 | 对话、访谈、摘要和回访建议形成可复核记录 | `/tools/sales` |
| 03 | 研发 | 会议、资产和验证路径进入原型与交付 | `/tools/research` |
| 04 | 运营 | 日报、看板、回访和经营数据形成稳定更新 | `/tools/operations` |
| 05 | 行政 | 标准化、重复性、可量化的工作交给流程 | `/tools/admin` |
| 06 | 客服 | 响应、回访和公共关系处理保留人工确认 | `/tools/service` |

表现：

- Desktop 使用 3 + 3 两行或 6 列连续带，避免六张完全独立的浮卡。
- 第一个或当前主业务模块使用琥珀色背景，其余使用暖白/浅灰背景。
- 每块包含编号、Lucide 图标、标题、动作描述和入口箭头。
- 组件高度稳定，避免标题或状态变化导致网格跳动。

#### C. `EvidenceWall`

使用参考包 `Partners` 的“一个重点 + 一组信号”结构，但内容替换为真实案例。

推荐首批精选：

- 咨询行业问卷统计与智能决策系统。
- 电商爆品极速筛查雷达。
- 企业微信专家 Agent 或焊缝视觉识别。

每个 `EvidenceCard` 必须显示：

- 项目标题。
- 业务问题。
- 一句做法。
- 证据等级。
- 是否有 `nativeRoute`。
- 一个真实媒体或截图。
- 下一步动作。

不显示：

- 没有来源的客户 Logo。
- 没有授权的具体客户名称。
- 未确认的效率指标。
- 把原型写成已上线系统。

#### D. `DeliveryPrinciples`

使用参考包 `Pillars` 的三列原则卡，内容与企业 FDE 交付定义一致：

1. 现场性：从真实操作、数据和组织约束出发。
2. 工程性：产出可运行系统、集成、测试和交接工件。
3. 结果性：用指标、验收记录和运行证据判断是否完成。

每张卡包含：

- 小标签：`01 / FIELD` 等。
- Lucide 图标。
- 标题。
- 2 至 3 行说明。
- 可选关联案例。

#### E. `UniverseTeaser`

使用一个深色全宽带，承接现有 FDE Delivery Galaxy：

- 左侧：`企业 FDE 图谱`、一段说明。
- 右侧：真实图谱截图或低成本静态预览。
- CTA：`打开完整图谱`。
- 次级动作：`按列表浏览节点`。

这段只做入口，不在首页复制完整 3D 场景。

#### F. `BoundaryFaq`

建议 FAQ 主题：

- 适合从什么业务现场开始。
- 需要客户提供哪些材料。
- AI 生成和人工确认如何分工。
- 现有系统、数据和权限如何处理。
- 原型、真实产品和客户生产接入如何区分。
- 什么时候适合进入工具工作台。

使用 `AccordionList variant="faq"`，每行整行可点，默认打开第一项或保持全部关闭，需在实现阶段根据首屏长度确认。

#### G. `DiagnosticCta`

使用参考包 `FinalCta` 的全宽动态背景，但内容改为：

- 标题：`把一个卡住的业务环节发过来。`
- 说明：`先看输入、动作、责任和结果，再决定是否进入系统化交付。`
- 主 CTA：`发来业务现场`
- 次级动作：`看交付案例`

## 8.2 企业 FDE 页面 `/aila`

### 页面目标

把企业 FDE 从一句概念说明变成可比较的服务结构。

### 页面组件顺序

| 顺序 | 组件 | 数据/内容 | 说明 |
|---:|---|---|---|
| 1 | `PublicNav` | 全局导航 | 与首页一致 |
| 2 | `CaseHero` 或 `ShaderHero` | FDE 主视觉、`fde-content.ts` | Hero 使用现有 FDE 主视觉，不新增虚构场景 |
| 3 | `SectionIntro` | 企业 FDE 定义 | 说明诊断、业务流解析、交付和迭代 |
| 4 | `BusinessModuleBand` | 十大模块 | 保留现有模块数据，改成统一组件 |
| 5 | `DeliveryTimeline` | 免费诊断 → 业务流解析 → 报价组队 → 三周交付 → 迭代飞轮 | 使用编号列表，不做复杂时间轴动画 |
| 6 | `DeliveryPrinciples` | 统一交付底座 | 现场、工程、证据、人工责任等原则 |
| 7 | `AcceptanceMetrics` | 非业务 KPI | 不新增指标，只展示已有内容 |
| 8 | `EngagementModels` | `commercialModels` | 替代参考包的 `Pricing` |
| 9 | `EvidenceGallery` | 真实项目媒体 | 保持公开范围和证据等级 |
| 10 | `BoundaryFaq` | 商务边界 | 解释项目、原型、产品和接入边界 |
| 11 | `DiagnosticCta` | 联系入口 | 统一 CTA |
| 12 | `GlobalFooter` | 站点分组 | 统一收尾 |

### `EngagementModels` 具体规则

参考包的两档 Pricing 卡只借鉴布局，不展示 SaaS 价格。组件内容改为：

- `方案 A：业务现场诊断与最短验证链路`
- `方案 B：嵌入式 FDE 交付与持续迭代`

每个方案必须写清楚：

- 适用场景。
- 客户需要参与的角色。
- 交付阶段。
- 产物类型。
- 需要确认的边界。
- 联系入口。

没有确定报价时只写“按范围评估”，不写数字。

## 8.3 作品与交付案例 `/work`

### 页面目标

让访客按证据和业务问题挑选案例，不让媒体墙替代项目解释。

### 页面结构

1. `PublicNav`
2. `ArchiveHero`
   - 标题：`已上线产品与真实项目证据。`
   - 说明：`先看业务问题、交付动作和证据等级，再进入项目详情。`
3. `EvidenceFilterBar`
   - 全部
   - 企业交付
   - 自有产品
   - 验证原型
   - 早期档案
4. `FeaturedEvidence`
   - 1 个重点案例，使用大媒体 + 右侧摘要。
5. `EvidenceGrid`
   - `EvidenceCard` 重复列表。
6. `ArchiveRail`
   - 待补媒体或归档项目以行列表呈现，不与完成案例混在一起。
7. `DiagnosticCta`
8. `GlobalFooter`

### `EvidenceCard` 必须显示的字段

来自 `WorkItem`：

- `title`
- `sub`
- `summary`
- `image` 或 `media`
- `metrics`
- `evidenceStatus`
- `evidence.level`
- `nativeRoute`
- `visibility`
- `nextHref`
- `nextLabel`

卡片动作优先级：

1. 有 `nativeRoute`：显示 `打开真实页面`。
2. 没有真实入口但有详情：显示 `查看项目档案`。
3. `pending_evidence`：显示 `资料待补`，不使用“立即体验”。

## 8.4 项目详情 `/work/[slug]`

### 页面目标

让用户在一页内理解“问题、做法、结果、证据和下一步”。

### 页面结构

1. `CaseHeader`
   - 证据等级、项目类型、项目标题、摘要。
   - `EvidenceBadge`、`StatusBadge`。
   - 主要动作：打开真实页面或联系。
2. `MetricStrip`
   - 只展示项目数据中已有的 metrics。
3. `ContextBlock`
   - 业务背景和原始阻塞。
4. `ApproachSteps`
   - 现有 `approach` 数组按编号呈现。
5. `OutcomeBlock`
   - 现有 `outcome` 数组。
6. `MediaGallery`
   - 支持图片、视频、poster、失败状态和键盘切换。
7. `EvidenceBoundary`
   - 展示 `clientPermission`、`metricsSource`、`note`。
8. `RelatedCases`
   - 只推荐同一证据层级或相近业务环节。
9. `DiagnosticCta`
10. `GlobalFooter`

这页是最重要的证据边界页面。任何视觉升级不能隐藏 `pending`、`internal_only`、`unverified` 等状态。

## 8.5 正在发生 `/now`

### 页面目标

展示当前工作和自有项目，建立“持续在做”的信号，但不与交付案例混为一谈。

### 页面结构

- `NowHero`：沿用 `profile.headline` 和更新日期，改为统一 Hero 结构。
- `UpdateRail`：每周更新以横向时间/列表显示。
- `ProjectGrid`：自有项目，使用 `EvidenceCard variant="standard"`。
- `CompanionCases`：陪跑案例，显示“客户与陪跑案例”标签。
- `CredentialsBand`：认证或背书，只显示已有证据。
- `ServiceBand`：四种服务方式，链接到 `/aila` 或 `/contact`。
- `ContactStrip`：联系入口和二维码。

`data/toni-now.json` 继续作为内容源。更新日期、项目名称、图片和外链应由数据文件提供，组件不硬编码新的事实。

## 8.6 联系页 `/contact`

### 页面目标

让访客知道应该提交什么，并能在没有表单的情况下快速建立联系。

### 页面结构

1. `PublicNav`
2. `DiagnosticContactHero`
   - 深色或 shader 背景。
   - 标题：`把你卡住的业务现场发给我。`
   - 说明输入：流程截图、表格、录音、链接、目标和限制。
3. `InputChecklist`
   - 业务对象。
   - 当前流程。
   - 卡住的位置。
   - 已有系统或数据。
   - 希望看到的结果。
4. `ContactChannels`
   - 微信二维码。
   - 邮箱。
   - GitHub。
   - Website。
5. `LotusReference`
   - 继续保留 Lotus 开源入口，但作为工程方法资产，不作为客户背书 Logo。
6. `BoundaryFaq`
7. `GlobalFooter`

## 8.7 FDE 图谱 `/toni-universe`

### 页面目标

保留现有空间体验，服务已经知道 Toni/FDE 主题、希望探索关系和交付阶段的用户。

### 保留内容

- Three.js 场景。
- 粒子星团、关系光纤和交付阶段轨。
- 左侧介绍面板、搜索、筛选、快速定位。
- 右侧个人/产品信号。
- 节点详情、回到全局、移动端节点列表。
- `data/toni-universe.json` 数据契约。

### 改造内容

- 顶部替换为 `SpatialNav`，保留 `Toni` 品牌和公共入口。
- `FDE PLATFORM` 等内部快捷入口降为统一 utility action。
- 统一按钮和状态标签样式，使用 `ActionLink`、`StatusBadge` 的 night 变体。
- 首页模式不再复制左、右长轨道；轨道预览只保留在 `/` 的 `UniverseTeaser`。
- 进入节点时，必须同时提供：
  - 空间聚焦。
  - 右侧或底部 2D 详情面板。
  - 一个真实的页面入口或明确的归档状态。
- `sceneError` 继续显示目录 fallback，不让 WebGL 失败变成空白页。
- 移动端默认展示空间顶部和结构化 `mobileIndex`，不要求用户拖拽才能获取内容。

### 图谱与公共站的统一点

- 同一套 `MonoLabel`。
- 同一套 `EvidenceBadge`。
- 同一套 `ActionLink` 箭头芯片。
- 同一套 `PublicNav` 的信息架构，只切换成 `SpatialNav` 背景。
- 同一套 CTA 文案优先级：`发来业务现场`、`看真实交付`、`打开完整图谱`。

## 8.8 工具大厅 `/tools`

### 页面目标

提供工具入口，不承担首页的品牌叙事。

### 页面组件

- `WorkspaceNav`：品牌、返回首页、宣讲会、退出。
- `WorkspaceHeader`：AILA System Index、模块数、当前权限或邀请状态。
- `ModuleDirectory`：现有工具模块网格。
- `ToolCard`：显示模块名、输入、输出、状态和入口。
- `WorkspaceStatus`：未登录、无权限、加载中、错误和空状态。

### 视觉规则

- 继续使用暖白、白色面板和细边框。
- 不使用首页 shader 作为整个工具大厅背景。
- 统一 `ActionLink` 和 `StatusBadge`，避免独立的绿色按钮体系。
- 模块卡可以比 Public Editorial 更密，但仍保留稳定高度和足够内边距。
- 所有动作按钮使用图标：打开、退出、进入、返回等使用 Lucide。

## 8.9 Lusie 页面族

Lusie 是具有自身运行流程的产品，不应强行改成首页的长篇营销页。

- `/lusie`：`WorkspaceNav` + `ProductHero` + 两个明确入口卡。
- `/lusie/showcase`：展示优先，使用 `MediaFrame` 和案例叙事。
- `/lusie/ai`：工作台优先，使用 `WorkspaceNav`、任务状态、历史记录、错误恢复。
- 仍保留“展示”和“生成”两条路径的分工。
- 生成过程必须覆盖进行中、成功、失败、无结果、下载和历史状态。

## 9. 组件落点矩阵

下面是实现时的直接对照表。

| 组件 | `/` | `/aila` | `/work` | `/work/[slug]` | `/now` | `/contact` | `/toni-universe` | `/tools` | `/lusie` |
|---|---|---|---|---|---|---|---|---|---|
| `PublicNav` | 主导航 | 主导航 | 主导航 | 主导航 | 主导航 | 主导航 | 不使用 | 不使用 | 不使用 |
| `SpatialNav` | 不使用 | 不使用 | 不使用 | 不使用 | 不使用 | 不使用 | 顶部导航 | 不使用 | 不使用 |
| `WorkspaceNav` | 不使用 | 不使用 | 不使用 | 不使用 | 不使用 | 不使用 | 不使用 | 顶部导航 | 顶部导航 |
| `ShaderBackdrop` | Hero + CTA | 可选 Hero | 不默认使用 | 可选 CaseHero | 不默认使用 | ContactHero | 由现有场景承担 | 不使用 | 可选产品入口 |
| `SectionIntro` | 所有章节 | 所有章节 | Hero/章节 | Case sections | Hero/章节 | Contact sections | 2D HUD 标题 | Header | Product sections |
| `BusinessModuleBand` | 业务模块 | 十大模块 | 不使用 | 关联模块 | 服务方式 | 不使用 | 图谱层索引 | 工具模块 | 不使用 |
| `DeliveryNarrative` | 现场/系统/结果 | 交付节奏 | 不使用 | Approach | 不使用 | 输入说明 | 交付阶段轨 | 不使用 | 生成链路 |
| `EvidenceCard` | 精选案例 | 证据画廊 | 主体列表 | 关联案例 | 自有项目/陪跑案例 | Lotus 资产 | 节点相关证据 | 工具模块可用状态 | 展示项目 |
| `MetricStrip` | 结构提示 | KPI/阶段 | 卡片信息 | 项目 metrics | 项目摘要 | 不使用 | 图谱统计 | 模块状态 | 任务状态 |
| `AccordionList` | FAQ | FAQ/边界 | 可选筛选说明 | 证据边界 | 可选 | FAQ | 节点说明可选 | 错误/权限说明 | 运行说明 |
| `DiagnosticCta` | 底部 CTA | 底部 CTA | 底部 CTA | 底部 CTA | 联系 CTA | Hero/底部 | 可选 | 不使用 | 不使用 |
| `GlobalFooter` | 使用 | 使用 | 使用 | 使用 | 使用 | 使用 | 简化版 | 不使用 | 简化版 |

## 10. 内容与证据契约

### 10.1 统一的内容句式

公共页面优先使用：

```text
对象 + 动作 + 产物 / 结果 + 谁确认
```

示例：

- `把问卷、统计和报告生成放到一条可重复运行的流程里。`
- `保留业务负责人复核位置，再进入下一次运行。`
- `把真实项目页面、运行记录和交付工件放在同一份案例档案里。`

避免：

- 空泛的“赋能”“全链路”“闭环”“无缝”。
- 只说“AI 很强”，不说输入、动作和产出。
- 把内部销售话术写进对外页面。
- 用动词拟人化流程，遮住责任主体。

### 10.2 证据标签

建议在公共组件中统一映射：

| 数据值 | 页面显示 | 允许的 CTA |
|---|---|---|
| `real_delivery` | 真实交付 | 查看档案 / 聊类似流程 |
| `real_product` | 真实产品 | 打开产品 / 查看档案 |
| `verified_prototype` | 已验证原型 | 打开原型 / 查看验证范围 |
| `reference_build` | 参考构建 | 查看说明，不写成生产接入 |
| `pending_evidence` | 证据待补 | 查看档案，不显示“立即体验” |

### 10.3 状态和责任

所有产生动作的页面必须能说明：

- 谁提供输入。
- 系统做了什么。
- 哪一步需要人工确认。
- 结果在哪里查看。
- 失败时如何恢复。

## 11. 实施顺序

### P0：公共基础

目标：先让所有新页面可以共享同一套基础。

- 建立 `components/site/`。
- 固化颜色、排版、间距和按钮 token。
- 实现 `PublicNav`、`ActionLink`、`SectionFrame`、`SectionIntro`、`MonoLabel`、`GlobalFooter`。
- 将 `SkipToContent`、焦点态、reduced motion 规则补齐。
- 保留现有旧页面样式，先通过新组件逐页迁移。

验收：

- 首页、Work、Now、Contact 至少能使用同一套导航和 CTA。
- Desktop 和 Mobile 导航都可以键盘操作。
- 不改动 API、数据文件和真实案例字段。

### P1：首页与案例入口

- 重组 `/` 为 `ShaderHero` + `DeliveryNarrative` + `BusinessModuleBand` + `EvidenceWall` + `DeliveryPrinciples` + `UniverseTeaser` + `FAQ` + CTA。
- 迁移 `/work` 到 `EvidenceCard`、筛选和档案结构。
- 迁移 `/work/[slug]` 到统一案例详情模板。
- 保留现有图片、视频和 `nativeRoute`。

验收：

- 首屏有清晰主张和两个入口。
- 精选案例可以进入真实页面或准确的详情页。
- `pending_evidence`、`unverified` 等状态仍可见。

### P2：FDE、Now、Contact、资料页

- 迁移 `/aila`。
- 迁移 `/now`。
- 迁移 `/contact`。
- 迁移 `/fde/materials`、`/case-library`、`/sales-materials`。
- 将 `/services` 的导航入口改为实际的 `/aila` 入口，不新增重复页面。

验收：

- 业务服务、案例、联系和资料页面可以从公共导航互相到达。
- 对外 CTA 和内容边界统一。

### P3：空间和工作台统一

- 给 `/toni-universe` 加 `SpatialNav` 和统一证据标签。
- 统一 `/tools` 的 `WorkspaceNav`、模块卡和状态。
- 统一 `/lusie` 的产品入口和工作台壳。
- 检查空间 fallback、移动端目录和错误状态。

验收：

- 三种页面模式的品牌关系清晰。
- 3D 失败时仍能浏览内容。
- 运行中的工具状态和错误状态可见。

### P4：质量门禁

- `npm run lint`
- `npx tsc --noEmit`
- `npm run build`
- 涉及 Lusie 时运行 `npm run test:baseline`
- Playwright 检查桌面与移动端关键路径。
- 检查浏览器控制台、键盘焦点、图片/视频加载和 reduced motion。

## 12. 验收标准

### 12.1 视觉一致性

- Public Editorial 页面使用同一 `PublicNav`、`ActionLink`、`SectionIntro`、`EvidenceBadge` 和 `GlobalFooter`。
- CTA 主色始终为琥珀橙，深色页面只使用反转版，不切换成另一种品牌色。
- 同类卡片拥有统一圆角、内边距、标题层级和行动位置。
- 页面不会出现卡片套卡片、过多浮动面板或不同页面各自定义的按钮语言。
- 首页 Hero、CTA 和深空图谱之间有明确关系，但不重复完整场景。

### 12.2 内容和业务

- 首页能回答“做什么、怎么做、有什么证据、下一步是什么”。
- `/work` 能区分真实交付、真实产品、验证原型和待补证据。
- `/aila` 能让访客看到模块、交付阶段、合作方式和商务边界。
- `/contact` 能告诉访客提交什么材料。
- 不新增无法从仓库内容或确认资料证明的客户、指标和能力。

### 12.3 交互和可访问性

- 所有主要 CTA 可通过键盘到达，焦点态可见。
- FAQ、移动菜单、筛选、媒体画廊和图谱节点有明确 ARIA 状态。
- `prefers-reduced-motion` 下仍可完成核心路径。
- WebGL/视频/图片失败时有静态或文字回退。
- 移动端不依赖 hover；触控区域至少 44px。

### 12.4 性能

- Shader 不在每个卡片中重复挂载。
- 非首屏媒体懒加载，视频只在可见且允许播放时启动。
- 移动端降低 shader、粒子和视频成本。
- 首屏文字和主要 CTA 不等待 shader 完全初始化。
- 3D 图谱继续使用现有场景能力，不把首页改造成必须加载 3D 才能阅读的页面。

## 13. 风险与处理

| 风险 | 处理 |
|---|---|
| 首页从 3D 改成叙事页后，沉浸感下降 | 用 Shader Hero 和 Universe Teaser 保留记忆点；完整 3D 继续作为深层入口 |
| 参考包的黑白风格与项目暖白规则冲突 | 采用参考包的结构和细线语法，颜色回到项目暖白/琥珀系统 |
| 多个旧页面 CSS 互相影响 | 新组件先局部作用域化，按页面迁移，不直接全局覆盖全部旧样式 |
| 证据等级让页面显得不够“营销” | 将证据标签做成清楚的信任组件，用真实媒体和具体动作补足说服力 |
| Shader 在低端设备上影响首屏 | 采用静态帧、DPR 上限、IntersectionObserver、移动端降级和无障碍 fallback |
| 公共导航放不下所有内部入口 | 只保留业务主路径，工具和内部工作台通过深层入口进入 |
| 过度抽象导致实现变慢 | 只抽稳定的基础组件；业务内容组件留在页面目录 |

## 14. 实施默认决策

为避免进入实现后重新讨论入口和内容优先级，第一版按以下默认值执行：

1. 首页主标题使用：`从真实业务现场，到可运行的 AI 系统。`
2. 首页首批精选案例使用：
   - 真实交付：咨询行业问卷统计与智能决策系统。
   - 真实产品：企业微信专家 Agent。
   - 已验证原型：焊缝视觉识别。
3. `/tools` 不进入公共主导航。它只从 `/aila` 的业务模块、对应案例详情和图谱节点进入；已获邀请的用户仍可通过工作台直达链接进入。

以上内容如有新的公开授权或证据材料，可以在不改变页面结构和组件契约的前提下替换。
