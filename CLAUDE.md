## Development

When starting the dev server, use background mode:

```
astro dev --background
```

Manage the background server with `astro dev stop`, `astro dev status`, and `astro dev logs`.

## Documentation

Full documentation: https://docs.astro.build

Consult these guides before working on related tasks:

- [Adding pages, dynamic routes, or middleware](https://docs.astro.build/en/guides/routing/)
- [Working with Astro components](https://docs.astro.build/en/basics/astro-components/)
- [Using React, Vue, Svelte, or other framework components](https://docs.astro.build/en/guides/framework-components/)
- [Adding or managing content](https://docs.astro.build/en/guides/content-collections/)
- [Adding styles or using Tailwind](https://docs.astro.build/en/guides/styling/)
- [Supporting multiple languages](https://docs.astro.build/en/guides/internationalization/)

## Mapové podklady

Rastry map i zákresy parcel jsou hotové v repozitáři. **Build je negeneruje** —
přepočítávají se ručně skriptem `npm run podklady`, a to jen když se má mapa
překreslit.

- **Obě mapy stojí v EPSG:3857**, aby v nich byl sever doopravdy nahoře. Rámy
  (střed, velikost v metrech) jsou v `VYREZY` v `scripts/podklady.mjs`.
- **Ortofoto** se bere z keše `ORTOFOTO_WM`. Strop dat Ortofota ČR je 12,5 cm/px,
  víc pixelů už jen dopočítává; výřez se proto počítá na nativní rozlišení dat,
  ne na kulaté číslo pixelů. Požadavek nezarovnaný uvnitř téže úrovně keše stojí
  ostrost.
- **Kresba** je WMS vrstva `KN_I` přebarvená na žlutou z Nahlížení — černá na
  tmavém ortofotu zaniká. WMS nejde přes 4096 px, přehled se proto ořezává
  (skládat kresbu z dílů nelze, popisky u švu se ořežou).
- **`src/data/zakresy.ts` je generovaný soubor — needitovat ručně.** Geometrie
  parcel se bere z RÚIAN, `src/data/parcely.ts` drží jen čísla, výměry a odkazy
  do KN.
- **Srovnání zdrojů kresby** (WMS proti dlaždicové WMTS): lokálně
  `npm run srovnani`, nebo stránka `/srovnani-podkladu`, která totéž počítá
  v prohlížeči nad daty staženými přímo z ČÚZK. Přebarvení a metriky jsou
  společné v `src/lib/kresba.mjs`, čtení capabilities a dlaždicová matematika
  v `src/lib/wmts.mjs`. Stránka je technická: nikam neodkazuje a nese `noindex`.

**Z Claude Code na webu se na ČÚZK nedosáhne** — síťová politika prostředí
`cuzk.gov.cz` blokuje, takže `npm run podklady` i `npm run srovnani` musí běžet
lokálně. Odsud jde ověřit jen to, co síť nepotřebuje: build, a stránky
v prohlížeči proti podvrženým odpovědím.

## Schémata podlaží jako obrázky

`npm run schemata` vyexportuje obě schémata podlaží do
`public/schemata/prizemi.png` a `public/schemata/podkrovi.png` (2000 px na
šířku) pro sdílení mimo web — do inzerátu, do e-mailu, k vytištění.

- Skript nekreslí nic vlastního: sestaví web a z hotové stránky vyzobne SVG
  schémat i pravidla jejich stylu, takže obrázky jdou samy s daty
  v `src/data/pudorys.ts` i se stylem v `Pudorys.astro`. Vazbou je scoped
  atribut `data-astro-cid-…` v `scripts/schemata.mjs`; když se přejmenuje
  komponenta, přestane se styl chytat.
- Obrázek je vždy „široká“ podoba schématu s celými popisky; stavy z myši
  a přepínání popisků na úzké obrazovce se do něj nepřenášejí. Rasterizuje
  sharp, který neumí `color-mix` ani `var()` — obojí skript dopočítá sám.
- Obrázky nevznikají v buildu; kdo posune bod ve schématu, spustí `npm run
  schemata` ručně a výsledek commitne.

## Virtuální prohlídka

Sekce `Prohlidka.astro` otevře chůzi 3D modelem `public/model/dum.glb`
(Three.js, stahuje se až po kliknutí). Logika je v `src/lib/prohlidka/`, testy
spouští `npm test`.

- **Model se tu neupravuje.** Vzniká v Blenderu skripty `model3d/` ve větvi
  `3d-model`; nová verze se jen vymění za starý soubor. `.blend`, plný `.glb`
  a rendery do gitu nepatří, jsou v Releases se značkou `model-v…`.
- Dveře a kolize se hledají podle extras uzlů, smlouva je v
  `docs/superpowers/specs/2026-12-30-virtualni-prohlidka-design.md`.
- **Zapečené světlo** je v `public/model/svetlo-1.webp` (interiér) a `svetlo-2.webp`
  (venek) a patří ke konkrétní verzi modelu: mění se vždy všechny tři soubory
  naráz. S nimi se mění i čísla `BILA` v `svetlo.ts`, dodává je skript, který
  světlo peče. Přímé slunce v atlasech není, počítá se za běhu.
- Textury modelu zaberou v plné velikosti přes 700 MB paměti. Telefon je proto
  dostává zmenšené na 512 px a bez normálových map (`uspornyParser`
  v `scena.ts`); po výměně modelu to na telefonu ověřte.
- Názvy místností a půdorys jdou z `nemovitost.ts` a `pudorys.ts`.
- Bez souboru modelu se sekce nevykreslí. `public/model/nahled.jpg` je snímek
  z prohlídky; po větší změně modelu ho pořiďte znovu.
