"use client";

import { ArrowUpRight, Menu, X } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

import ArrowChip from "./ArrowChip";
import styles from "./site-components.module.css";

const links = [
  { href: "/aila", label: "FDE" },
  { href: "/work", label: "交付案例" },
  { href: "/toni-universe", label: "FDE 图谱" },
  { href: "/now", label: "正在发生" },
  { href: "/contact", label: "关于 / 联系" },
] as const;

export default function PublicNav({ overlay = false }: { overlay?: boolean }) {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (!open) return;
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = previous;
    };
  }, [open]);

  return (
    <header
      className={`${styles.publicNav} ${overlay ? styles.publicNavOverlay : ""}`}
    >
      <Link href="/" className={styles.publicBrand} onClick={() => setOpen(false)}>
        <span aria-hidden="true">T</span>
        <strong>Toni</strong>
      </Link>

      <nav className={styles.publicLinks} aria-label="主导航">
        {links.map((link) => (
          <Link
            href={link.href}
            key={link.href}
            className={pathname === link.href ? styles.publicLinkActive : ""}
            aria-current={pathname === link.href ? "page" : undefined}
          >
            {link.label}
          </Link>
        ))}
      </nav>

      <div className={styles.publicNavActions}>
        <Link href="/contact" className={styles.publicNavCta}>
          发来业务现场
          <ArrowChip className={styles.navArrowChip} size={14} />
        </Link>
        <button
          type="button"
          className={styles.publicMenuButton}
          aria-expanded={open}
          aria-controls="public-mobile-nav"
          aria-label={open ? "关闭导航" : "打开导航"}
          onClick={() => setOpen((value) => !value)}
        >
          {open ? <X size={18} /> : <Menu size={18} />}
        </button>
      </div>

      {open ? (
        <div className={styles.publicMobileNav} id="public-mobile-nav">
          <nav aria-label="移动端主导航">
            {links.map((link) => (
              <Link
                href={link.href}
                key={link.href}
                onClick={() => setOpen(false)}
                className={pathname === link.href ? styles.publicMobileActive : ""}
              >
                <span>{link.label}</span>
                <ArrowUpRight size={16} aria-hidden="true" />
              </Link>
            ))}
          </nav>
          <Link
            href="/contact"
            className={styles.publicMobileCta}
            onClick={() => setOpen(false)}
          >
            发来业务现场
            <ArrowChip className={styles.navArrowChip} size={16} />
          </Link>
        </div>
      ) : null}
    </header>
  );
}
