import type { Metadata } from "next";
import { Inter } from "next/font/google";
import Script from "next/script";
import "./globals.css";
import { TelegramGuard } from "@/components/TelegramGuard";
import { TelegramBackButton } from "@/components/TelegramBackButton";
import { AuthProvider } from "@/lib/auth-context";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });

export const metadata: Metadata = {
  title: "MY ACCOUNT",
  description: "Your investment account",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={`${inter.variable} font-sans`}>
        <Script src="https://telegram.org/js/telegram-web-app.js" strategy="beforeInteractive" />
        <TelegramGuard>
          <AuthProvider>
            <TelegramBackButton />
            {children}
          </AuthProvider>
        </TelegramGuard>
      </body>
    </html>
  );
}
