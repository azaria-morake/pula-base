import type { Config } from 'tailwindcss';
const config: Config = { content: ['./src/**/*.{js,ts,jsx,tsx,mdx}'], theme: { extend: { colors: { forest: '#24583d', leaf: '#6d914e', terracotta: '#a84f2b', parchment: '#f7f5ef', stone: '#ecebe5' }, boxShadow: { soft: '0 12px 36px rgba(37, 52, 39, .06)' } } }, plugins: [] };
export default config;
