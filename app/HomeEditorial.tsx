import Image from "next/image";
import Link from "next/link";
import {
  ArrowDown,
  ArrowUpRight,
  Check,
  Database,
  LayoutDashboard,
  RefreshCw,
  ScanSearch,
  ShieldCheck,
  Workflow,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";

import ActionLink from "@/components/site/ActionLink";
import HeroContentReveal from "@/components/site/HeroContentReveal";
import HeroMotionFrame from "@/components/site/HeroMotionFrame";
import PublicFooter from "@/components/site/PublicFooter";
import PublicNav from "@/components/site/PublicNav";
import RevealHeadline from "@/components/site/RevealHeadline";
import SectionIntro from "@/components/site/SectionIntro";
import ShaderCanvas from "@/components/site/ShaderCanvas";
import WaveShader from "@/components/site/WaveShader";
import { deepEvolutionsCases } from "@/data/deep-evolutions-cases";

import { deliveryCases, productLabs, type EvidenceLevel, type WorkItem } from "./work/work-data";
import styles from "./home-editorial.module.css";

type DeliveryStep = {
  index: string;
  label: string;
  title: string;
  copy: string;
};

type BusinessModule = {
  index: string;
  title: string;
  copy: string;
  input: string;
  output: string;
  icon: LucideIcon;
  href: string;
};

const deliverySteps: readonly DeliveryStep[] = [
  {
    index: "01",
    label: "现场",
    title: "先找出真正卡住的动作",
    copy: "把流程、角色、输入、权限和异常情况放到同一张桌面上，先判断问题到底发生在哪里。",
  },
  {
    index: "02",
    label: "系统",
    title: "把判断写成可运行路径",
    copy: "把数据、知识、工具、Agent 和人工确认组织成一条能被复盘、能继续迭代的业务流程。",
  },
  {
    index: "03",
    label: "结果",
    title: "交付可以继续使用的产物",
    copy: "页面、工作台、报告、证据附录和下一步清单一起交付，让团队知道结果在哪里、谁来确认。",
  },
];

const businessModules: readonly BusinessModule[] = [
  {
    index: "01",
    title: "业务诊断",
    copy: "从业务目标和卡点开始，确定值得先改的环节。",
    input: "流程、角色、材料",
    output: "诊断与优先级",
    icon: ScanSearch,
    href: "/aila#modules",
  },
  {
    index: "02",
    title: "数据与知识",
    copy: "把散落在表格、文档和对话里的依据整理成可复用输入。",
    input: "文件、记录、规则",
    output: "数据与知识结构",
    icon: Database,
    href: "/aila#modules",
  },
  {
    index: "03",
    title: "Agent 与工作流",
    copy: "让模型参与具体动作，保留人工确认和异常恢复位置。",
    input: "任务、权限、状态",
    output: "可运行流程",
    icon: Workflow,
    href: "/aila#delivery",
  },
  {
    index: "04",
    title: "业务工具台",
    copy: "把输入、运行、复核和导出做成团队可以继续使用的界面。",
    input: "业务动作、界面",
    output: "工作台与交付包",
    icon: LayoutDashboard,
    href: "/tools",
  },
  {
    index: "05",
    title: "质量与验收",
    copy: "用证据、指标和责任人确认结果，不把演示当成生产承诺。",
    input: "样例、规则、记录",
    output: "验收与边界",
    icon: ShieldCheck,
    href: "/work",
  },
  {
    index: "06",
    title: "复用与增长",
    copy: "把已经跑通的路径沉淀成模块，接到下一次业务运行里。",
    input: "版本、反馈、资产",
    output: "复用与迭代飞轮",
    icon: RefreshCw,
    href: "/toni-universe",
  },
];

const featuredCases = [
  deliveryCases.find((item) => item.slug === "survey-decision-system"),
  productLabs.find((item) => item.slug === "expert-agent"),
  productLabs.find((item) => item.slug === "weld-vision"),
].filter((item): item is WorkItem => Boolean(item));

const principles = [
  {
    index: "01",
    title: "先证据，再判断",
    copy: "页面、数据、运行记录和人工确认各自标注来源，不用漂亮的概念替代事实。",
  },
  {
    index: "02",
    title: "把人放在正确的位置",
    copy: "Agent 可以加速整理和执行，但关键决策、授权和验收仍然有明确负责人。",
  },
  {
    index: "03",
    title: "交付能继续跑",
    copy: "每次交付都留下输入、状态、产物和下一步，方便团队继续使用和复盘。",
  },
] as const;

const faqs = [
  {
    question: "你做的是咨询、软件，还是 AI Agent？",
    answer:
      "从真实业务现场开始，先做判断，再选择合适的交付形态。结果可能是诊断报告、业务工作台、Agent 流程、数据结构或一组可复用工具，不预设只有一种产品形态。",
  },
  {
    question: "项目通常需要我准备什么？",
    answer:
      "一段具体流程、已有材料、目标结果和约束就够开始。流程截图、表格、录音、现有系统入口和失败样例都很有帮助，先不需要把资料整理得完美。",
  },
  {
    question: "页面上的案例都已经接入客户生产环境了吗？",
    answer:
      "不是。每个案例会区分真实交付、真实产品、已验证原型、参考构建和待补证据。外部案例档案会保留原始来源，并明确标注本站没有独立核验的部分。",
  },
  {
    question: "下一步怎么开始？",
    answer:
      "把卡住的业务环节发过来，附上已有材料和你希望看到的结果。先做一次范围判断，再决定是否进入诊断、原型或交付。",
  },
] as const;

const evidenceLabels: Record<EvidenceLevel, string> = {
  real_delivery: "真实交付",
  real_product: "真实产品",
  verified_prototype: "已验证原型",
  reference_build: "参考构建",
  pending_evidence: "证据待补",
};

function EvidenceBadge({ level }: { level: EvidenceLevel }) {
  return (
    <span className={`${styles.evidenceBadge} ${styles[`evidence${level}`]}`}>
      <span className={styles.evidenceDot} aria-hidden="true" />
      {evidenceLabels[level]}
    </span>
  );
}

function CaseCard({ item }: { item: WorkItem }) {
  const evidenceLevel = item.evidence?.level ?? "pending_evidence";
  const detailHref = `/work/${item.slug}`;
  const primaryHref = item.nativeRoute ?? detailHref;
  const primaryLabel = item.nativeRoute ? "打开运行入口" : "查看案例档案";

  return (
    <article className={styles.evidenceCard}>
      <Link href={detailHref} className={styles.evidenceMedia}>
        {item.image ? (
          <Image
            src={item.image}
            alt={item.title}
            fill
            sizes="(max-width: 760px) 100vw, (max-width: 1100px) 50vw, 33vw"
          />
        ) : (
          <span className={styles.evidenceFallback} aria-hidden="true">
            {item.k}
          </span>
        )}
        <span className={styles.mediaArrow} aria-hidden="true">
          <ArrowUpRight size={16} />
        </span>
      </Link>

      <div className={styles.evidenceBody}>
        <div className={styles.evidenceTopline}>
          <span>{item.sub}</span>
          <EvidenceBadge level={evidenceLevel} />
        </div>
        <h3>{item.title}</h3>
        <p>{item.summary}</p>

        <div className={styles.evidenceMetrics}>
          {item.metrics.slice(0, 3).map((metric) => (
            <span key={metric.label}>
              <small>{metric.label}</small>
              <strong>{metric.value}</strong>
            </span>
          ))}
        </div>

        <div className={styles.evidenceFooter}>
          <Link href={primaryHref} className={styles.evidencePrimary}>
            {primaryLabel}
            <ArrowUpRight size={14} aria-hidden="true" />
          </Link>
          <Link href={detailHref} className={styles.evidenceSecondary}>
            案例详情
            <ArrowUpRight size={14} aria-hidden="true" />
          </Link>
        </div>
      </div>
    </article>
  );
}

export default function HomeEditorial() {
  return (
    <div className={styles.page}>
      <a href="#main-content" className={styles.skipLink}>
        跳到主要内容
      </a>

      <section className={styles.hero} aria-labelledby="home-title">
        <HeroMotionFrame
          className={styles.heroFrameStage}
          frameClassName={styles.heroFrame}
        >
          <div className={styles.heroImage} aria-hidden="true" />
          <ShaderCanvas className={styles.heroShader} />
          <div className={styles.heroVeil} aria-hidden="true" />
        </HeroMotionFrame>
        <div className={styles.heroGrid} aria-hidden="true" />
        <PublicNav overlay />

        <div className={styles.heroInner}>
          <HeroContentReveal className={styles.heroCopy}>
            <span className={styles.heroEyebrow}>TONI / FDE DELIVERY SYSTEM</span>
            <RevealHeadline
              as="h1"
              id="home-title"
              lines={["从真实业务现场，", "到可运行的 AI 系统。"]}
            />
            <p>
              把流程、数据、工具和人工责任组织成一条能运行、能验收、能继续复用的交付路径。
            </p>
            <div className={styles.heroActions}>
              <ActionLink href="/contact">发来业务现场</ActionLink>
              <ActionLink href="/work" variant="inverse">
                看交付案例
              </ActionLink>
            </div>
          </HeroContentReveal>

          <HeroContentReveal className={styles.heroProof} delay={1.05}>
            <div>
              <strong>FDE</strong>
              <span>现场判断 / 系统交付 / 结果复用</span>
            </div>
            <div>
              <strong>42</strong>
              <span>DeepEvolutions 案例档案</span>
            </div>
            <div>
              <strong>01</strong>
                <span>统一证据与边界语言</span>
            </div>
          </HeroContentReveal>
        </div>

        <div className={styles.heroRail} aria-label="首页交付路径">
          {deliverySteps.map((step, index) => (
            <div className={styles.heroRailItem} key={step.index}>
              <span>{step.index}</span>
              <strong>{step.label}</strong>
              <ArrowDown size={15} aria-hidden="true" className={index === deliverySteps.length - 1 ? styles.heroRailLast : ""} />
            </div>
          ))}
        </div>
      </section>

      <main id="main-content">
        <section className={`${styles.section} ${styles.narrativeSection}`}>
          <div className={styles.sectionInner}>
            <SectionIntro
              eyebrow="01 / DELIVERY LOGIC"
              title="先把现场说清楚，再决定系统怎么长。"
              description="每个项目都从一个具体业务动作开始：谁在做、用什么资料、卡在哪里、结果由谁确认。"
              action={
                <ActionLink href="/aila" variant="secondary">
                  看企业 FDE
                </ActionLink>
              }
            />
            <div className={styles.narrativeGrid}>
              {deliverySteps.map((step) => (
                <article className={styles.narrativeItem} key={step.index}>
                  <div className={styles.narrativeTopline}>
                    <span>{step.index}</span>
                    <span>{step.label}</span>
                  </div>
                  <h3>{step.title}</h3>
                  <p>{step.copy}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className={`${styles.section} ${styles.moduleSection}`}>
          <div className={styles.sectionInner}>
            <SectionIntro
              eyebrow="02 / BUSINESS MODULES"
              title="六个模块，覆盖从判断到复用的完整交付。"
              description="模块不是服务菜单，而是把企业现场拆成可以被看见、被运行、被验收的工作单元。"
              action={
                <ActionLink href="/aila#modules" variant="secondary">
                  查看十大模块
                </ActionLink>
              }
            />
            <div className={styles.moduleGrid}>
              {businessModules.map((module) => {
                const Icon = module.icon;
                return (
                  <Link href={module.href} className={styles.moduleItem} key={module.index}>
                    <div className={styles.moduleHeader}>
                      <span>{module.index}</span>
                      <Icon size={19} aria-hidden="true" />
                    </div>
                    <h3>{module.title}</h3>
                    <p>{module.copy}</p>
                    <div className={styles.moduleFlow}>
                      <span>{module.input}</span>
                      <ArrowUpRight size={13} aria-hidden="true" />
                      <strong>{module.output}</strong>
                    </div>
                  </Link>
                );
              })}
            </div>
          </div>
        </section>

        <section className={`${styles.section} ${styles.evidenceSection}`}>
          <div className={styles.sectionInner}>
            <SectionIntro
              eyebrow="03 / EVIDENCE WALL"
              title="看得见的交付，和清楚标注的边界。"
              description="精选案例优先展示真实画面、运行入口和证据等级。能打开什么、还缺什么，页面都会直接写出来。"
              dark
              action={
                <ActionLink href="/work" variant="inverse">
                  进入完整案例库
                </ActionLink>
              }
            />
            <div className={styles.evidenceGrid}>
              {featuredCases.map((item) => (
                <CaseCard item={item} key={item.slug} />
              ))}
            </div>
            <div className={styles.evidenceNote}>
              <Check size={16} aria-hidden="true" />
              <span>
                公开案例按真实交付、真实产品、已验证原型、参考构建和证据待补分别标注。
              </span>
            </div>
          </div>
        </section>

        <section className={`${styles.section} ${styles.archiveSection}`}>
          <div className={styles.sectionInner}>
            <div className={styles.archiveLayout}>
              <div>
                <span className={styles.sectionEyebrow}>04 / CASE ARCHIVE</span>
                <h2>把 DeepEvolutions 的 42 个项目放回同一张地图。</h2>
                <p>
                  这些案例都是 Toni 的项目档案。本站保留原始来源、抓取日期和核验边界，作为统一案例索引，不把外部档案自动写成本站独立核验的客户结果。
                </p>
                <div className={styles.archiveActions}>
                  <ActionLink href="/work#deep-evolutions-cases" variant="inverse">
                    浏览 42 个案例
                  </ActionLink>
                  <ActionLink href="https://deepevolutions.com/cases" variant="secondary" external>
                    打开原始档案
                  </ActionLink>
                </div>
              </div>
              <div className={styles.archiveCount}>
                <strong>{deepEvolutionsCases.length}</strong>
                <span>项目档案</span>
                <small>按行业 / 项目形态筛选</small>
              </div>
            </div>
          </div>
        </section>

        <section className={`${styles.section} ${styles.principlesSection}`}>
          <div className={styles.sectionInner}>
            <SectionIntro
              eyebrow="05 / DELIVERY PRINCIPLES"
              title="一套方法，贯穿公共页面、案例和工作台。"
              description="视觉可以有不同密度，判断标准必须保持一致：事实清楚、责任清楚、下一步清楚。"
              action={
                <ActionLink href="/toni-universe" variant="secondary">
                  进入 FDE 图谱
                </ActionLink>
              }
            />
            <div className={styles.principlesGrid}>
              {principles.map((principle) => (
                <article className={styles.principle} key={principle.index}>
                  <span>{principle.index}</span>
                  <h3>{principle.title}</h3>
                  <p>{principle.copy}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className={`${styles.section} ${styles.faqSection}`}>
          <div className={styles.sectionInner}>
            <SectionIntro
              eyebrow="06 / BOUNDARIES"
              title="先把合作边界说清楚。"
              description="这几件事是开始一次有效沟通前，最值得先确认的部分。"
            />
            <div className={styles.faqList}>
              {faqs.map((faq) => (
                <details key={faq.question}>
                  <summary>
                    <span>{faq.question}</span>
                    <span className={styles.faqMark} aria-hidden="true">
                      +
                    </span>
                  </summary>
                  <p>{faq.answer}</p>
                </details>
              ))}
            </div>
          </div>
        </section>

        <section className={styles.finalCta}>
          <WaveShader className={styles.finalCtaShader} dark />
          <div className={styles.finalCtaInner}>
            <div>
              <span className={styles.sectionEyebrow}>07 / NEXT STEP</span>
              <h2>把一个卡住的业务环节发过来。</h2>
              <p>不用先写成完整需求。现状、材料、目标和限制，就是一次诊断的起点。</p>
            </div>
            <ActionLink href="/contact">开始一次业务诊断</ActionLink>
          </div>
        </section>
      </main>

      <PublicFooter />
    </div>
  );
}
