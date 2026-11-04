import type { Config } from "tailwindcss";

// Colours come from CSS variables in src/styles/tokens.css so both themes share one set of class names.
const v = (name: string) => `rgb(var(--${name}) / <alpha-value>)`;

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: v("bg"),
        surface: v("surface"),
        raised: v("raised"),
        line: v("line"),
        ink: v("ink"),
        muted: v("muted"),
        accent: v("accent"),
        "accent-ink": v("accent-ink"),
        warn: v("warn"),
        ok: v("ok"),
      },
      fontFamily: {
        ui: ['"IBM Plex Sans Arabic"', "system-ui", "sans-serif"],
        verse: ["Amiri", '"Noto Naskh Arabic"', "serif"],
      },
    },
  },
  future: { hoverOnlyWhenSupported: true }, // hover styles only where a real pointer can hover
  plugins: [],
} satisfies Config;
