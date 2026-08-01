/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,jsx,ts,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                'rage-black': '#0A0A0A',
                'rage-charcoal': '#121212',
                'rage-surface': '#1E1E1E',
                'rage-surface2': '#2A2A2A',
                'rage-orange': '#FF6B35',
                'rage-orange2': '#FF8C42',
                'rage-gray': '#9A9A9A',
                'rage-success': '#2ECC71',
                'rage-error': '#E74C3C',
            },
            fontFamily: {
                sans: ['Inter', 'system-ui', 'sans-serif'],
                display: ['Inter', 'system-ui', 'sans-serif'],
                mono: ['JetBrains Mono', 'monospace'],
            },
            backgroundImage: {
                'rage-gradient': 'linear-gradient(to bottom, #0A0A0A, #121212)',
                'orange-gradient': 'linear-gradient(135deg, #FF6B35 0%, #FF8C42 100%)',
            },
            boxShadow: {
                'soft': '0 4px 20px rgba(0,0,0,0.5)',
                'glow': '0 0 20px rgba(255, 107, 53, 0.15)',
            }
        },
    },
    plugins: [],
}