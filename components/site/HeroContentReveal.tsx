"use client";

import { motion } from "framer-motion";
import type { ReactNode } from "react";

import usePrefersReducedMotion from "./usePrefersReducedMotion";

type HeroContentRevealProps = {
  children: ReactNode;
  className?: string;
  delay?: number;
};

export default function HeroContentReveal({
  children,
  className = "",
  delay = 0.85,
}: HeroContentRevealProps) {
  const prefersReducedMotion = usePrefersReducedMotion();

  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{
        duration: prefersReducedMotion ? 0.01 : 0.8,
        delay: prefersReducedMotion ? 0 : delay,
        ease: [0.22, 1, 0.36, 1],
      }}
    >
      {children}
    </motion.div>
  );
}
