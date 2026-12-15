import Link from "next/link";
import type { ReactNode } from "react";

import ArrowChip from "./ArrowChip";
import styles from "./site-components.module.css";

type ActionLinkProps = {
  href: string;
  children: ReactNode;
  variant?: "primary" | "secondary" | "inverse";
  external?: boolean;
};

export default function ActionLink({
  href,
  children,
  variant = "primary",
  external = false,
}: ActionLinkProps) {
  const className = `${styles.actionLink} ${
    variant === "primary"
      ? styles.actionPrimary
      : variant === "inverse"
        ? styles.actionInverse
        : styles.actionSecondary
  }`;
  const content = (
    <>
      <span>{children}</span>
      <ArrowChip className={styles.actionArrow} />
    </>
  );

  return external ? (
    <a
      href={href}
      className={className}
      data-action-variant={variant}
      target="_blank"
      rel="noopener noreferrer"
    >
      {content}
    </a>
  ) : (
    <Link href={href} className={className} data-action-variant={variant}>
      {content}
    </Link>
  );
}
