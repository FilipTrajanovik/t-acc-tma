"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { QRCodeSVG } from "qrcode.react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

const CLIENT_LINKS = [
  { href: "/my-account", label: "My Account" },
  { href: "/deposit", label: "Deposit" },
  { href: "/documents", label: "Documents" },
  { href: "/withdraw", label: "Withdraw" },
  { href: "/shop", label: "Shop" },
  { href: "/contact", label: "Contact" },
  { href: "/profile", label: "Profile" },
];

function HamburgerMenu() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  return (
    <div className="relative">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-label="Menu"
        className="rounded-full border border-beige bg-white p-2 text-navy-deep shadow-sm hover:bg-surface-muted"
      >
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" className="h-5 w-5">
          <path d="M4 6h16M4 12h16M4 18h16" />
        </svg>
      </button>

      {open && (
        <>
          <div className="fixed inset-0 z-10" onClick={() => setOpen(false)} />
          <div className="absolute right-0 z-20 mt-2 w-48 overflow-hidden rounded-card border border-beige bg-white shadow-lg">
            {CLIENT_LINKS.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setOpen(false)}
                className={`block px-4 py-2.5 text-sm font-medium ${
                  pathname === link.href ? "bg-surface-muted text-navy" : "text-navy-deep hover:bg-surface-muted"
                }`}
              >
                {link.label}
              </Link>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

function DepositQrButton() {
  const { session } = useAuth();
  const [btcAddress, setBtcAddress] = useState<string | null>(null);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (!session) return;
    api
      .listMyDepositAddresses(session.token)
      .then((addresses) => setBtcAddress(addresses.find((a) => a.currency === "BTC")?.address ?? null))
      .catch(() => setBtcAddress(null));
  }, [session]);

  return (
    <div className="relative">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-label="BTC deposit QR code"
        className="rounded-full border border-beige bg-white p-2 text-navy-deep shadow-sm hover:bg-surface-muted"
      >
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="h-5 w-5">
          <rect x="3" y="3" width="7" height="7" />
          <rect x="14" y="3" width="7" height="7" />
          <rect x="3" y="14" width="7" height="7" />
          <path d="M14 14h3v3h-3zM20 14v3M14 20h3M20 20v.01" />
        </svg>
      </button>

      {open && (
        <>
          <div className="fixed inset-0 z-10" onClick={() => setOpen(false)} />
          <div className="absolute left-0 z-20 mt-2 w-60 space-y-3 rounded-card border border-beige bg-white p-4 text-center shadow-lg">
            <p className="text-xs font-medium uppercase tracking-wide text-text-muted">BTC deposit address</p>
            {btcAddress ? (
              <>
                <div className="flex justify-center">
                  <QRCodeSVG value={btcAddress} size={160} />
                </div>
                <p className="break-all font-mono text-[10px] text-navy-deep">{btcAddress}</p>
              </>
            ) : (
              <p className="text-xs text-text-muted">
                No BTC address set up yet. Ask your admin to add one for you.
              </p>
            )}
          </div>
        </>
      )}
    </div>
  );
}

export function NavBar() {
  return (
    <nav className="fixed left-0 right-0 top-0 z-20 flex items-center justify-between px-4 py-3">
      <DepositQrButton />
      <HamburgerMenu />
    </nav>
  );
}
