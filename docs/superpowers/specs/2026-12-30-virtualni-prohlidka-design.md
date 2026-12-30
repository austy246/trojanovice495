# Virtuální prohlídka domu

Datum: 2026-12-30. Návrh schválil majitel v konverzaci.

## Zadání

Na web domu přidat virtuální prohlídku: 3D modelem domu a okolí se dá chodit
a otevírat si dveře.

## Přístupy

- **Three.js v prohlížeči nad GLB (zvoleno):** volná chůze a dveře, bez
  instalace, statický web zůstane statický.
- **Předem vyrenderovaná panoramata:** hezčí světlo, ale jen skoky mezi body,
  žádná chůze.
- **Hotová služba nebo herní engine:** měsíční poplatek, nebo desítky MB navíc.

## Chování

- Sekce hned za videem, obrázek a tlačítko „Projít si dům“. Prohlídka se otevře
  přes celou obrazovku; Three.js i model se stahují až po kliknutí.
- Počítač: WASD nebo šipky, rozhlížení tažením myši, dveře kliknutím nebo E.
- Dotyk: joystick vlevo dole, rozhlížení tažením, dveře ťuknutím.
- Zdmi a zavřenými dveřmi se neprojde; otevřené křídlo nepřekáží. Dveře se
  nezavřou, když v nich návštěvník stojí. Po schodech se vyjde do podkroví.
- Začíná se venku před vchodem.
- Název místnosti a malý půdorys s polohou; klik na místnost přesune dovnitř.
- Poznámka „Orientační 3D model, vybavení a okolí se mohou lišit“.
- Nepodporované WebGL a nestažený model: srozumitelná hláška, web běží dál.

## Omezení

- Repozitář je veřejný: `.blend` ani rendery do něj nepatří.
- Na `main` (a tím na web) nic, dokud si to majitel nevyzkouší.
- Model se dál mění: soubor `public/model/dum.glb` musí jít vyměnit bez úprav
  kódu. Vše se hledá podle extras, ne podle pevného seznamu uzlů.

## Smlouva s modelem

Metry, Y nahoru, počátek v severozápadním vnějším rohu domu, dům x 0..18,38
a z 0..16,01, podlaha podkroví y 3,00. Extras uzlů:

- `dvere_id`, `dvere_typ` (`kridlove` | `posuvne` | `pevne`); křídlové
  `zavreno_rad`, `smer` (rotation.y = zavreno_rad + smer · úhel,
  nejvýš `max_uhel_rad`, jinak 90°); posuvné
  `posun_m` po místní ose X od zavřené polohy.
- `kolize: true` u neviditelných kolizních sítí, bez dveřních křídel.
- Komprese Draco; dekodér přibalí Vite z balíčku three.
