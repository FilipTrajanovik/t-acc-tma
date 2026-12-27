import type { ReactNode } from "react";

interface BadgeProps {
  tone: "positive" | "warning";
  children: ReactNode;
}

export function Badge({ tone, children }: BadgeProps) {
  const styles =
    tone === "positive" ? "bg-positive/10 text-positive" : "bg-gold/15 text-gold";
  return <span className={`rounded-full px-2.5 py-1 text-xs font-medium ${styles}`}>{children}</span>;
}
