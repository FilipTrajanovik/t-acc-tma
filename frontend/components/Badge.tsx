import type { ReactNode } from "react";

interface BadgeProps {
  tone: "positive" | "warning" | "neutral";
  children: ReactNode;
}

const TONE_STYLES = {
  positive: "bg-positive/10 text-positive",
  warning: "bg-gold/15 text-gold",
  neutral: "bg-navy/10 text-navy",
};

export function Badge({ tone, children }: BadgeProps) {
  return <span className={`rounded-full px-2.5 py-1 text-xs font-medium ${TONE_STYLES[tone]}`}>{children}</span>;
}
