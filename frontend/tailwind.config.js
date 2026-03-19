/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        night: '#07111b',
        ink: '#0f2233',
        tide: '#0d6c74',
        citrus: {
          DEFAULT: '#f7b84b',
          700: '#c2850c',
          800: '#9a6a0b'
        },
        ember: '#ff7c5c',
        mist: '#e5f0f5',
        emerald: {
          700: '#047857',
        },
        rose: {
          700: '#be123c',
        },
        sky: {
          700: '#0369a1',
        },
      },
      boxShadow: {
        panel: '0 20px 50px rgba(5, 15, 25, 0.18)'
      },
      backgroundImage: {
        grid: 'radial-gradient(circle at 1px 1px, rgba(255,255,255,0.08) 1px, transparent 0)'
      }
    }
  },
  plugins: []
};
