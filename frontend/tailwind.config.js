module.exports = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        // Paleta de colores elegante profesional
        brand: {
          black: '#0D0D0D',      // Negro profundo
          dark: '#323232',       // Gris oscuro
          primary: '#41B3BF',    // Cyan elegante
          secondary: '#58A6A6',  // Teal suave
          accent: '#B6F2EC',     // Cyan claro para acentos
        }
      },
      backgroundColor: {
        slate: {
          850: '#0f1c2e',
        }
      },
      animation: {
        'bounce-slow': 'bounce 1.5s infinite',
        'spin-slow': 'spin 3s linear infinite',
      },
      keyframes: {
        bounce: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-4px)' },
        },
        spin: {
          'from': { transform: 'rotate(0deg)' },
          'to': { transform: 'rotate(360deg)' },
        }
      }
    },
  },
  plugins: [],
}
