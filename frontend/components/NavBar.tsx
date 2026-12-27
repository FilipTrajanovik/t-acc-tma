"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const CLIENT_LINKS = [
  { href: "/my-account", label: "My Account" },
  { href: "/documents", label: "Documents" },
  { href: "/withdraw", label: "Withdraw" },
  { href: "/contact", label: "Contact" },
];

export function NavBar() {
  const pathname = usePathname();
  return (
    <nav className="fixed bottom-0 left-0 right-0 flex justify-around border-t border-gray-200 bg-white py-2">
      {CLIENT_LINKS.map((link) => (
        <Link
          key={link.href}
          href={link.href}
          className={`px-3 py-2 text-xs font-medium ${
            pathname === link.href ? "text-navy" : "text-text-muted"
          }`}
        >
          {link.label}
        </Link>
      ))}
    </nav>
  );
}
