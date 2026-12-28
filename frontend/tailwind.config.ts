import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: "#1B365D",
          deep: "#142C4A",
        },
        gold: "#C5A15A",
        cream: "#F8F6F0",
        beige: "#EEE9DD",
        "surface-muted": "#EEE9DD",
        "text-muted": "#777777",
        positive: "#398363",
      },
      fontFamily: {
        sans: ["var(--font-inter)", "sans-serif"],
        display: ["var(--font-playfair)", "serif"],
      },
      borderRadius: {
        card: "12px",
        control: "8px",
      },
    },
  },
  plugins: [],
};

export default config;
