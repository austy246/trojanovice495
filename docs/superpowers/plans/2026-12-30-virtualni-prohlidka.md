# Virtuální prohlídka – plán

**Goal:** Chůze 3D modelem domu s otevíráním dveří přímo na webu.

**Architecture:** Čistá logika (půdorys, dveře, chůze) je v `src/lib/prohlidka/`
a testuje se v Node. `prohlidka.ts` ji spojuje s Three.js a DOM, komponenta
`Prohlidka.astro` ho načte dynamickým importem až po kliknutí.

**Tech Stack:** Astro 7, three 0.188, three-mesh-bvh 0.10, `node --test`.

**Spec:** `docs/superpowers/specs/2026-12-30-virtualni-prohlidka-design.md`

## Review Focus

- Zavření dveří, když v nich návštěvník stojí: dveře zůstanou otevřené.
- Ztráta fokusu okna s drženou klávesou: chůze se zastaví.
- Dlouhý snímek (zaseknutí): neprojde se zdí ani podlahou.
- Okraj modelu bez terénu: nespadne se do prázdna.
- Zavření během stahování a opakované otevření: nic se nespustí dvakrát.

## Úkoly

- [x] **1. Půdorys** (`pudorysMetry.ts`): `naMetry(podlazi, bod)`,
  `mistnostV(x, z, podlazi)`, `podlaziVeVysce(y)`. Test: popisek každé místnosti
  padne do ní; bod venku vrátí `null`.
- [x] **2. Dveře** (`dvere.ts`): stav, plynulý pohyb, `vytlac(x, z, r)` proti
  zavřenému křídlu, odmítnuté zavření. Test každého chování.
- [x] **3. Chůze** (`chuze.ts`): kapsle proti BVH, krok do 0,35 m, gravitace,
  zákaz kroku mimo podlahu. Test na malé scéně: zeď, rampa, okraj, dlouhý snímek.
- [x] **4. Scéna a ovládání** (`prohlidka.ts`, `ovladani.ts`).
- [x] **5. Komponenta** (`Prohlidka.astro`) a sekce v `index.astro` za videem.
- [x] **6. Ověření** v prohlížeči na počítači i v mobilním rozměru, nejdřív na
  zkušebním domě z `pudorys.ts`, pak na skutečném modelu.
