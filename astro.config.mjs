// @ts-check
import { defineConfig, fontProviders } from 'astro/config';

// https://astro.build/config
export default defineConfig({
	site: 'https://trojanovice495.cz',
	/* Písma se stáhnou při buildu a web je podává sám, bez dotazů na Google. */
	fonts: [
		{
			provider: fontProviders.google(),
			name: 'Bodoni Moda',
			cssVariable: '--font-nadpis',
			weights: [400],
			styles: ['normal'],
			subsets: ['latin', 'latin-ext'],
			fallbacks: ['Georgia', 'serif'],
			/* osa optické velikosti: nadpisy si ji nastavují v global.css */
			options: { experimental: { variableAxis: { opsz: [['6', '96']] } } },
		},
		{
			provider: fontProviders.google(),
			name: 'Hanken Grotesk',
			cssVariable: '--font-text',
			weights: ['400 600'],
			styles: ['normal'],
			subsets: ['latin', 'latin-ext'],
			fallbacks: ['Arial', 'sans-serif'],
		},
	],
});
