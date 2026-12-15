import { ArrowRight } from "lucide-react";
import type { CSSProperties, ReactNode } from "react";

import styles from "./site-components.module.css";

type ArrowChipProps = {
  className?: string;
  size?: number;
};

export default function ArrowChip({
  className = "",
  size = 16,
}: ArrowChipProps): ReactNode {
  return (
    <span
      className={`${styles.arrowChip} ${className}`}
      aria-hidden="true"
      data-arrow-chip
      style={{ "--arrow-size": `${size}px` } as CSSProperties}
    >
      <span className={styles.arrowTrack} data-arrow-track>
        <span className={styles.arrowGlyph}>
          <ArrowRight size={size} strokeWidth={1.8} />
        </span>
        <span className={styles.arrowGlyph}>
          <ArrowRight size={size} strokeWidth={1.8} />
        </span>
      </span>
    </span>
  );
}
