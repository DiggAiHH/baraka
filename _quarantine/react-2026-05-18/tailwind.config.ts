import type { Config } from "tailwindcss";
import tailwindcssAnimate from "tailwindcss-animate";

export default {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        workshop: {
          beige: "#F4EFE2",
          black: "#1D1D1B",
          orange: "#E37100",
          steel: "#6E7370",
          green: "#2F6B4F",
          red: "#9E2B25",
        },
      },
      borderRadius: {
        lg: "0.5rem",
        md: "0.375rem",
        sm: "0.25rem",
      },
    },
  },
  plugins: [tailwindcssAnimate],
} satisfies Config;
