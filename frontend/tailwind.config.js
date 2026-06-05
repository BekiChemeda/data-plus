/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        display: ['"Space Grotesk"', "system-ui", "sans-serif"],
        sans: ['"Inter"', "system-ui", "sans-serif"],
        mono: ['"JetBrains Mono"', "ui-monospace", "monospace"],
      },
      colors: {
        ink: {
          DEFAULT: "#0e1726",
          soft: "#1b2433",
        },
        brand: {
          50: "#eefdf5",
          100: "#d6f9e6",
          200: "#aff0cf",
          300: "#74e2af",
          400: "#36cd8a",
          500: "#11b06f",
          600: "#068d59",
          700: "#067049",
          800: "#08583b",
          900: "#084832",
        },
      },
      boxShadow: {
        card: "0 1px 2px rgba(16,24,40,0.06), 0 1px 3px rgba(16,24,40,0.1)",
      },
    },
  },
  plugins: [],
};
