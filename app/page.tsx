import type { Metadata } from "next";

import HomeEditorial from "./HomeEditorial";

export const metadata: Metadata = {
  title: "Toni | 从真实业务现场，到可运行的 AI 系统",
  description: "从真实业务现场出发，把流程、数据、工具和人工责任组织成可运行、可检查的 AI 交付路径。",
};

export default function Home() {
  return <HomeEditorial />;
}
