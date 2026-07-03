/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js,ts}'],
  theme: {
    extend: {
      colors: {
        warm: {
          50: '#faf9f7',
          100: '#f5f2ed',
          200: '#ebe4d9',
          300: '#ddd3c2',
          400: '#c9b99f',
          500: '#b8a186',
          600: '#a68a6d',
          700: '#8b735b',
          800: '#725f4e',
          900: '#5e4f42',
        }
      }
    }
  },
  plugins: []
}
