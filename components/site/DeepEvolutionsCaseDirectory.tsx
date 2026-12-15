"use client";

import { ExternalLink, Search } from "lucide-react";
import { useMemo, useState } from "react";

import {
  deepEvolutionsCaseGroups,
  deepEvolutionsCases,
} from "@/data/deep-evolutions-cases";

import styles from "./deep-evolutions-case-directory.module.css";

type DeepEvolutionsCaseDirectoryProps = {
  tone?: "paper" | "night";
  compact?: boolean;
  id?: string;
};

export default function DeepEvolutionsCaseDirectory({
  tone = "paper",
  compact = false,
  id,
}: DeepEvolutionsCaseDirectoryProps) {
  const [query, setQuery] = useState("");
  const [group, setGroup] = useState<(typeof deepEvolutionsCaseGroups)[number]>(
    "全部行业",
  );

  const filteredCases = useMemo(() => {
    const normalizedQuery = query.trim().toLowerCase();

    return deepEvolutionsCases.filter((item) => {
      const matchesGroup =
        group === "全部行业" || item.industryGroup === group;
      const matchesQuery =
        !normalizedQuery ||
        [item.title, item.summary, item.industryGroup, item.kind]
          .join(" ")
          .toLowerCase()
          .includes(normalizedQuery);

      return matchesGroup && matchesQuery;
    });
  }, [group, query]);

  return (
    <section
      id={id}
      className={`${styles.section} ${tone === "night" ? styles.night : ""} ${
        compact ? styles.compact : ""
      }`}
      aria-labelledby="deep-evolutions-cases-heading"
    >
      <div className={styles.header}>
        <div>
          <span className={styles.eyebrow}>DEEP EVOLUTIONS / CASE ARCHIVE</span>
          <h2 id="deep-evolutions-cases-heading">
            42 个项目，放回同一张案例地图。
          </h2>
          <p>
            这些案例来自 DeepEvolutions 公开项目档案。这里保留来源链接和核验边界，
            作为案例索引展示，不把外部档案自动写成本站独立核验的客户结果。
          </p>
        </div>
        <div className={styles.countBlock}>
          <strong>{filteredCases.length.toString().padStart(2, "0")}</strong>
          <span>当前显示</span>
        </div>
      </div>

      <div className={styles.controls}>
        <label className={styles.search}>
          <Search size={16} aria-hidden="true" />
          <span className={styles.srOnly}>搜索 DeepEvolutions 案例</span>
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="搜索项目、行业或交付形态"
          />
        </label>
        <label className={styles.selectWrap}>
          <span>行业</span>
          <select
            value={group}
            onChange={(event) =>
              setGroup(
                event.target.value as (typeof deepEvolutionsCaseGroups)[number],
              )
            }
            aria-label="按行业筛选 DeepEvolutions 案例"
          >
            {deepEvolutionsCaseGroups.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div className={styles.grid}>
        {filteredCases.map((item, index) => (
          <article className={styles.card} key={item.slug}>
            <div className={styles.cardTopline}>
              <span>DE / {String(index + 1).padStart(2, "0")}</span>
              <span>{item.kind}</span>
            </div>
            <div className={styles.signal} aria-hidden="true">
              <i />
              <span>{item.industryGroup}</span>
            </div>
            <h3>{item.title}</h3>
            <p>{item.summary}</p>
            <div className={styles.cardFooter}>
              <span>来源档案 · {item.sourceRetrievedAt}</span>
              <a
                href={item.url}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={`打开 ${item.title} 的 DeepEvolutions 案例`}
              >
                查看案例
                <ExternalLink size={14} aria-hidden="true" />
              </a>
            </div>
          </article>
        ))}
      </div>

      {filteredCases.length === 0 ? (
        <div className={styles.empty} role="status">
          <strong>没有匹配的案例。</strong>
          <span>换一个项目名称或行业再试。</span>
        </div>
      ) : null}
    </section>
  );
}
