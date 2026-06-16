/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./screens/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        agri: {
          primary: "#98CC6B",
          deep: "#24361B",
          neon: "#22C55E",
          warning: "#ED7A3B",
          danger: "#E11D48",
          black: "#050A04",
          cream: "#F8FAF5",
        },
      },
    },
  },
  plugins: [],
};
