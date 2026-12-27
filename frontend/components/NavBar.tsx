"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const CLIENT_LINKS = [
  { href: "/my-account", label: "My Account" },
  { href: "/deposit", label: "Deposit" },
  { href: "/documents", label: "Documents" },
  { href: "/withdraw", label: "Withdraw" },
  { href: "/contact", label: "Contact" },
  { href: "/profile", label: "Profile" },
];

export function NavBar() {
  const pathname = usePathname();
  return (
    <nav className="fixed bottom-0 left-0 right-0 flex justify-around border-t border-beige bg-white py-2">
      {CLIENT_LINKS.map((link) => (
        <Link
          key={link.href}
          href={link.href}
          className={`border-t-2 px-3 py-2 text-xs font-medium ${
            pathname === link.href ? "border-gold text-navy" : "border-transparent text-text-muted"
          }`}
        >
          {link.label}
        </Link>
      ))}
    </nav>
  );
}
