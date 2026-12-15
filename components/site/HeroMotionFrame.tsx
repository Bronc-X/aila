"use client";

import {
  animate,
  motion,
  useMotionValue,
  useScroll,
  useSpring,
  useTransform,
} from "framer-motion";
import { useEffect, type ReactNode } from "react";

import usePrefersReducedMotion from "./usePrefersReducedMotion";

type HeroMotionFrameProps = {
  children: ReactNode;
  className?: string;
  frameClassName?: string;
};

export default function HeroMotionFrame({
  children,
  className = "",
  frameClassName = "",
}: HeroMotionFrameProps) {
  const prefersReducedMotion = usePrefersReducedMotion();
  const progress = useMotionValue(0);
  const { scrollY } = useScroll();
  const rawExit = useTransform(scrollY, [0, 80], [0, 1], { clamp: true });
  const exit = useSpring(rawExit, {
    stiffness: 120,
    damping: 22,
    mass: 0.4,
  });
  const padding = useTransform(exit, [0, 1], [10, 0]);
  const width = useTransform(
    progress,
    (value) => `calc(110px + (100% - 110px) * ${value})`,
  );
  const height = useTransform(
    progress,
    (value) => `calc(60px + (100% - 60px) * ${value})`,
  );
  const borderRadius = useTransform(
    [progress, exit],
    (latest) => {
      const [entranceProgress, exitProgress] = latest as [number, number];
      return (
        (999 * (1 - entranceProgress) + 24 * entranceProgress) *
        (1 - exitProgress)
      );
    },
  );

  useEffect(() => {
    if (prefersReducedMotion) {
      progress.set(1);
      return;
    }

    const controls = animate(progress, 1, {
      duration: 1.8,
      ease: [0.33, 1, 0.68, 1],
    });

    return () => controls.stop();
  }, [prefersReducedMotion, progress]);

  return (
    <motion.div className={className} style={{ padding }} data-hero-motion-stage>
      <motion.div
        className={frameClassName}
        data-hero-motion-frame
        style={{ width, height, borderRadius, position: "relative" }}
      >
        {children}
      </motion.div>
    </motion.div>
  );
}
