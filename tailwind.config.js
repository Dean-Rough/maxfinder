/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        nike: {
          orange: '#FF6900',
          black: '#111',
          gray: '#7E7E7E',
          white: '#FFFFFF',
          red: '#DC143C',
          blue: '#0077BE'
        }
      },
      fontFamily: {
        'nike': ['nike-futura-nd', 'Futura', 'sans-serif'],
        'body': ['Helvetica Neue', 'Helvetica', 'Arial', 'sans-serif']
      },
      animation: {
        'bounce-slow': 'bounce 2s infinite',
        'pulse-fast': 'pulse 1s infinite'
      }
    },
  },
  plugins: [],
}
