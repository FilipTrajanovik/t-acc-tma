import type { HTMLAttributes } from "react";

export function Card({ className = "", ...rest }: HTMLAttributes<HTMLDivElement>) {
  return <div className={`rounded-card border border-beige bg-white p-5 shadow-sm ${className}`} {...rest} />;
}
