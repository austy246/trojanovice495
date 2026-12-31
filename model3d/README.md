# 3D model domu Trojanovice 495

Model pro animace. Celý ho generují skripty, ruční úpravy v `.blend` přepíše další spuštění `postav.py`;
kdo chce upravovat ručně, ať si soubor uloží pod jiným jménem.

## Kde jsou velké soubory

V gitu jsou jen skripty a předlohy. Hotový `.blend`, `.glb` a rendery jsou přílohy vydání (Releases) se značkou `model-v…`
v tomto repozitáři. Stažení posledního vydání do `model3d/`:

```powershell
gh release download model-v2 --repo austy246/trojanovice495 --dir model3d --clobber
```

Nové vydání po úpravě modelu (`rendery.zip` je zabalená složka `rendery/`):

```powershell
gh release create model-v3 model3d/trojanovice495.blend model3d/trojanovice495.glb model3d/rendery.zip --target 3d-model --latest=false --title "3D model v3" --notes "Co se změnilo"
```

Starší verze souborů zůstávají v historii větve `3d-model`. Web si drží vlastní zmenšený model v `public/model/` ve větvi `main`.

## Soubory

| Soubor | K čemu je |
| --- | --- |
| `trojanovice495.blend` | hlavní soubor pro animace (Blender 4.5 LTS), textury jsou uvnitř |
| `trojanovice495.glb` | dům, garáž a cesty pro web nebo jiné programy, bez zeleně a terénu |
| `rendery/` | kontrolní pohledy; `F01` až `F32` napodobují stejně číslované fotky, `V08` až `V56` záběry videoprohlídky (číslo je vteřina), `K01` až `K09` detaily opravené podle fotek z 2. 5. 2026 |
| `postav.py`, `vybaveni.py`, `pokoje.py`, `okoli.py`, `pomocne.py` | generátor (`pokoje.py` je vybavení všeho mimo obývák a kuchyň) |
| `jidelna.py`, `auto_a_veci.py` | jídelna a galerie podle videa; auto, vozík, sekačka a věci v garáži |
| `textury.py` | výpočet textur; `python textury.py složka` uloží jejich náhledy bez Blenderu |
| `obrazy.py`, `obrazy/` | obrazy na stěnách vyříznuté z fotek, Poslední večeře a Kavárna z videa |

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup -P model3d/postav.py
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b model3d/trojanovice495.blend -P model3d/export.py
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b model3d/trojanovice495.blend -P model3d/render.py -- 96 100 F01
```

Render: vzorky, měřítko v procentech, volitelně část názvu kamery. Půdorysy se čtou z `src/data/pudorys.ts`.

## Webová verze

`blender -b model3d/trojanovice495.blend -P model3d/web.py` zapíše `public/model/dum.glb` pro virtuální prohlídku: Draco, WebP,
zavřené dveře, zjednodušený terén a zeleň, ASCII názvy. Vedle GLB zapíše `svetlo-1.webp` (interiér) a `svetlo-2.webp` (venek),
zapečené světlo ze `svetlo.py`: druhé UV (`TEXCOORD_1`), v extras `svetlo` 1 nebo 2, texel je sRGB hodnota ozáření/π dělená bílou,
kterou skript vypíše na řádku `SVETLO bílá`. Přímé slunce v atlasech není. Pečení trvá na RTX 3070 asi 13 minut;
s proměnnou prostředí `WEB_BEZ_SVETLA=1` se přeskočí.

- Dveře mají v extras `dvere_id`, `dvere_typ`, `sirka_m`; křídlové `zavreno_rad` a `smer` (v glTF `rotation.y = zavreno_rad + smer * úhel`),
  případně `max_uhel_rad`; posuvné `posun_m` po místní ose X od zavřené polohy; u `g02` je záporný.
- Uzly s `kolize = true` jsou jen pro kolize a prohlížeč je musí skrýt. Druh je v `kolize_druh`.
- Podlahy místností mají `mistnost`.

## Animace

- Kolekce `13 Garáž – auto a věci` jde skrýt, garáž je pak prázdná. Do webové verze se nevyváží.
- Kolekce `04 Střecha`, `03 Krov` a `02 Podkroví` jdou skrýt zvlášť, pohled shora pak ukáže podlaží. Hřebenáče, žlaby a komín jsou ve střeše.
- Každé dveře mají prázdný objekt `Dveře g01`, `Dveře a01`… (g přízemí, a podkroví) s počátkem v závěsu.
  Křídlové se otvírají rotací Z o 0 až 90° krát vlastnost `otevření_znaménko`, posuvné posunem po místní ose X.
- 1 jednotka = 1 m. Počátek je severozápadní vnější roh domu, Z = 0 je podlaha přízemí (548,00 m n. m.), +X má azimut 146°.

## Co je změřené

- Obrys 18,38 × 10,32 m, křídlo 7,13 × 5,69 m, zdi a přesah 1,285 m: kóty listu podkroví.
- Výšky podlaží, parapetů, okapu, hřebenů, polovalby a komína a terén u domu: řezy A-A až D-D.
  Sklon hlavní střechy je dopočtený z výšek (asi 35°), kóta 30° na výkresu odpovídá jen okapové části.
- Lom u okapu má na domě i na garáži jen severovýchodní plocha. Řezy ho kreslí na všech stranách, postavené je to jinak:
  potvrdil to majitel a na fotce 5 mají jihozápadní plochy i křídlo od hřebene k okapu jeden odstín. Výška okapu je všude stejná,
  jihozápadní plochy a křídlo proto vycházejí na 33 až 34°.
- Místnosti, dveře a okna: `pudorys.ts` včetně oprav majitele.
- Poloha a půdorys garáže (10,7 × 7,4 m): katastr.

Plochy místností v modelu vypisuje `export.py`. Odchylky větší než 5 % proti legendě: kuchyň 1.05 (-9 %),
pracovna 1.08 (-6 %) a koupelna 2.05 (+37 %, majitel ji popsal větší, než ji kreslí výkres).

Kuchyň je zařízená podle fotek 12 a 13. Dveře do spíže jsou otevřené. Křídlo mezi vstupní halou a kuchyní
je podle videa celoskleněné a otevřené do haly.

Jídelna je zařízená podle videoprohlídky (`public/video/prohlidka.mp4`, 0:08 až 0:24). Její východní okno je podle videa
jednokřídlé a užší než v `pudorys.ts`; výkres se neměnil.

Kvůli průchodnosti prohlídky se nábytek proti fotkám trochu posunul: jídelní stůl je o 8 cm užší a uprostřed volné plochy,
židle a barovky jsou zasunuté pod desku, ostrůvek je o 8 cm mělčí a o 5 cm blíž k lince, křesla pod obrazem stojí těsněji u stolku.

Hala je upravená podle fotky 8. Posuvné dveře do vstupní haly jsou proto o prosklené pole širší než v `pudorys.ts`,
zatočené stupně schodiště jsou odečtené z fotky a trám nad halou leží až pod krokvemi. Parkety vedou podél domu.

Podle fotek a videí z 2. 5. 2026 je proti výkresu jinak:

- **Vchod:** křídlo je prosklené u závěsů, vedle kliky je pevné prosklené pole (`Dveře g01 pevné pole`) a nahoře nadsvětlík.
- **Střešní okna galerie** jsou uprostřed polí mezi krokvemi. Krokve nad galerií proto mají vlastní rozteč (`KROKVE_GAL`
  v `postav.py`); `pudorys.ts` drží polohu oken z výkresu.
- **Garáž:** vedlejší dveře (`Dveře g17`) vedou z dílny na jih, asi 2 m od rohu. Že se otvírají ven, je odhad.
  Stropnice nad schodištěm je přerušená výměnami.
- **Horní koupelna 2.05:** záchod, skříňky a topný žebřík jsou na severní a východní stěně, závěsy dveří na severu.
- **Schodiště v hale:** každá noha stojí na stupni pod sebou, sloupek zábradlí na podlaze.

## Co je odhad

- **Garáž:** výšky, sklon střechy, okna, vnitřek a schody jen z fotek.
- **Půdní nadezdívky:** výška a poloha podle výkresu, na místě neověřeno.
- **Nábytek a vybavení:** druh a barvy podle fotek, rozměry a polohy od oka. Ostrůvek v kuchyni je dopočítaný z fotek 12 a 13 s přesností asi 10 až 20 cm. Obývák je rozměřený podle fotek 9 až 11. Obrazy jsou výřezy z fotek (`obrazy.py` → `obrazy/`).
- **Místa mimo záběr fotek:** co na žádné fotce není vidět, je prázdné nebo doplněné odhadem. Auto, sekačka
  a drobnosti v garáži jsou zjednodušené, bez značky a detailů.
- **Povrchy:** textury jsou vypočítané, ne nafocené. Dřevo má léta po délce každého kusu (`DREVA` v `textury.py`).
  Suchá a zelená místa trávníku nese barva vrcholů `Sucho`.
- **Zahrada:** cesty, plot a stromy odečtené od oka z leteckých fotek. Vzdálená krajina a hřebeny jsou smyšlené.
- **Okna technického zázemí, spíže a šatny** chybějí, protože je nemá ani `pudorys.ts`.
- **Točené spodní stupně schodiště** jsou přibližné. Krokve obytné haly mají rovnoměrnou rozteč asi 1 m podle fotky 11.

## Kamery podle fotek

Kamera může mít vlastnost `otevřít`, třeba `g06:92` nebo `g05:skrýt`. `render.py` podle ní dveře otevře nebo skryje jen pro daný snímek.

`.blend` a `.glb` se vždy generují ze skriptů, při souběžných úpravách se slučují jen skripty.
