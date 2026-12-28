import type { Metadata } from "next";
import { Inter, Playfair_Display } from "next/font/google";
import Script from "next/script";
import "./globals.css";
import { TelegramGuard } from "@/components/TelegramGuard";
import { TelegramBackButton } from "@/components/TelegramBackButton";
import { InviteRouteGuard } from "@/components/InviteRouteGuard";
import { AuthProvider } from "@/lib/auth-context";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const playfair = Playfair_Display({ subsets: ["latin"], weight: ["700"], variable: "--font-playfair" });

export const metadata: Metadata = {
  title: "MY ACCOUNT",
  description: "Your investment account",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={`${inter.variable} ${playfair.variable} font-sans`}>
        <Script src="https://telegram.org/js/telegram-web-app.js" strategy="beforeInteractive" />
        <TelegramGuard>
          <AuthProvider>
            <TelegramBackButton />
            <InviteRouteGuard />
            {children}
          </AuthProvider>
        </TelegramGuard>
      </body>
    </html>
  );
}
