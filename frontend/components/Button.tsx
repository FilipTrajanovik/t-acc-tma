import type { ButtonHTMLAttributes } from "react";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary";
}

export function Button({ variant = "primary", className = "", ...rest }: ButtonProps) {
  const base = "rounded-control px-4 py-2.5 text-sm font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed";
  const styles =
    variant === "primary"
      ? "bg-navy text-white hover:bg-navy-deep"
      : "bg-white text-navy border border-navy hover:bg-surface-muted";
  return <button className={`${base} ${styles} ${className}`} {...rest} />;
}
