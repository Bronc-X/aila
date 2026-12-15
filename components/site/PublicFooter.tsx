import Link from "next/link";

import ActionLink from "./ActionLink";
import styles from "./site-components.module.css";

const footerGroups = [
  {
    title: "进入",
    links: [
      ["企业 FDE", "/aila"],
      ["交付案例", "/work"],
      ["FDE 图谱", "/toni-universe"],
    ],
  },
  {
    title: "继续看",
    links: [
      ["正在发生", "/now"],
      ["案例库", "/case-library"],
      ["工具大厅", "/tools"],
    ],
  },
] as const;

export default function PublicFooter() {
  return (
    <footer className={styles.publicFooter}>
      <div className={styles.publicFooterLead}>
        <span className={styles.sectionEyebrow}>TONI / CONTACT</span>
        <h2>把一个卡住的业务环节发过来。</h2>
        <ActionLink href="/contact">发来业务现场</ActionLink>
      </div>
      <div className={styles.publicFooterGrid}>
        <div>
          <Link href="/" className={styles.footerBrand}>
            <span aria-hidden="true">T</span>
            Toni
          </Link>
          <p>
            从真实业务现场出发，把流程、数据、工具和人工责任组织成可运行、可检查的交付路径。
          </p>
        </div>
        {footerGroups.map((group) => (
          <div key={group.title}>
            <span className={styles.footerGroupTitle}>{group.title}</span>
            <nav aria-label={group.title}>
              {group.links.map(([label, href]) => (
                <Link href={href} key={href}>
                  {label}
                </Link>
              ))}
            </nav>
          </div>
        ))}
        <div>
          <span className={styles.footerGroupTitle}>联系</span>
          <nav aria-label="联系">
            <a href="mailto:Broncin@163.com">Broncin@163.com</a>
            <a href="https://github.com/Bronc-X" target="_blank" rel="noopener noreferrer">
              GitHub
            </a>
            <Link href="/contact">微信 / 其他渠道</Link>
          </nav>
        </div>
      </div>
      <div className={styles.publicFooterBottom}>
        <span>© 2026 Toni / AILA</span>
        <span>案例、原型与真实运行状态按页面标注为准。</span>
      </div>
    </footer>
  );
}
