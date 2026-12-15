"use client";

import { motion } from "framer-motion";
import type { ReactNode } from "react";

import styles from "./reveal-headline.module.css";
import usePrefersReducedMotion from "./usePrefersReducedMotion";

type RevealHeadlineProps = {
  children?: string;
  lines?: readonly string[];
  as?: "h1" | "h2" | "h3";
  className?: string;
  id?: string;
  delay?: number;
};

export default function RevealHeadline({
  children,
  lines,
  as: Tag = "h2",
  className = "",
  id,
  delay = 0.55,
}: RevealHeadlineProps): ReactNode {
  const prefersReducedMotion = usePrefersReducedMotion();
  const content = lines ?? (children ? [children] : []);

  return (
    <Tag id={id} className={className} aria-label={content.join("")}>
      {content.map((line, index) => (
        <span className={styles.line} key={`${line}-${index}`}>
          <motion.span
            className={styles.lineInner}
            initial={{ y: "112%" }}
            animate={{ y: "0%" }}
            transition={{
              duration: prefersReducedMotion ? 0.01 : 0.95,
              delay: prefersReducedMotion ? 0 : delay + index * 0.12,
              ease: [0.22, 1, 0.36, 1],
            }}
          >
            {line}
          </motion.span>
        </span>
      ))}
    </Tag>
  );
}
