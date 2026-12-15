import type { ReactNode } from "react";

import styles from "./site-components.module.css";

type SectionIntroProps = {
  eyebrow: string;
  title: string;
  description?: string;
  action?: ReactNode;
  dark?: boolean;
};

export default function SectionIntro({
  eyebrow,
  title,
  description,
  action,
  dark = false,
}: SectionIntroProps) {
  return (
    <header className={`${styles.sectionIntro} ${dark ? styles.sectionIntroDark : ""}`}>
      <div>
        <span className={styles.sectionEyebrow}>{eyebrow}</span>
        <h2>{title}</h2>
      </div>
      <div className={styles.sectionIntroAside}>
        {description ? <p>{description}</p> : null}
        {action}
      </div>
    </header>
  );
}
