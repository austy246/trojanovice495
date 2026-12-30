/*
 * Zapečené světlo: atlasy z Blenderu nesou oblohu, odrazy a svítidla včetně
 * měkkých stínů v koutech. Přímé slunce v nich není, to počítá scéna za běhu,
 * aby se jeho stíny hýbaly s dveřmi. Uzel říká v extras `svetlo`, do kterého
 * atlasu patří; uzly bez něj (dveře, zahrada) svítí okolním světlem scény.
 */
import {
	ImageBitmapLoader,
	LinearFilter,
	type Material,
	type Mesh,
	type MeshStandardMaterial,
	type Object3D,
	SRGBColorSpace,
	Texture,
} from 'three';

/** Kolik ozáření/π znamená bílá v atlasu; číslo dodává skript, který světlo peče. */
const BILA: Record<string, number> = { 1: 1.7232, 2: 0.7747 };

/**
 * Převod jasu z Blenderu do scény, laděný od oka: interiér (1) má vlastní
 * expozici a fasáda ve stínu (2) musí ladit s nezapečenou střechou a trávníkem.
 */
const JAS: Record<string, number> = { 1: 0.95, 2: 0.8 };

/** Delší strana atlasu na telefonu. */
const ATLAS_TELEFON = 1024;

export type Atlasy = Map<string, Texture>;

/** Adresy atlasů podle čísla z extras `svetlo`. */
export async function nactiAtlasy(adresy: Record<string, string>, telefon: boolean): Promise<Atlasy> {
	const loader = new ImageBitmapLoader().setOptions({
		premultiplyAlpha: 'none',
		colorSpaceConversion: 'none',
		...(telefon && { resizeWidth: ATLAS_TELEFON, resizeHeight: ATLAS_TELEFON, resizeQuality: 'medium' }),
	});
	const dvojice = Object.entries(adresy).map(async ([cislo, adresa]) => {
		const textura = new Texture(await loader.loadAsync(adresa));
		textura.flipY = false;
		textura.colorSpace = SRGBColorSpace;
		textura.channel = 1;
		// mipmapy by v dálce míchaly sousední ostrůvky atlasu
		textura.generateMipmaps = false;
		textura.minFilter = LinearFilter;
		textura.needsUpdate = true;
		return [cislo, textura] as const;
	});
	return new Map(await Promise.all(dvojice));
}

/**
 * Atlas nahradí okolní světlo, místo aby se k němu přičetl, a ztlumí odrazy
 * tam, kam světlo nedopadá.
 */
const NAHRADA = `#include <lights_fragment_maps>
#ifdef USE_LIGHTMAP
	irradiance = lightMapIrradiance;
	radiance *= min( 1.0, luminance( lightMapIrradiance ) / PI );
#endif`;

/** Vrátí počet sítí, kterým atlas svítí. */
export function pripojSvetlo(koren: Object3D, atlasy: Atlasy): number {
	const hotove = new Map<string, Material>();
	let pocet = 0;

	const zapeceny = (puvodni: Material, cislo: string, atlas: Texture) => {
		// materiál může být sdílený mezi atlasy i s nezapečenými uzly
		const klic = `${puvodni.uuid}|${cislo}`;
		let novy = hotove.get(klic) as MeshStandardMaterial | undefined;
		if (!novy) {
			novy = puvodni.clone() as MeshStandardMaterial;
			novy.lightMap = atlas;
			novy.lightMapIntensity = Math.PI * (BILA[cislo] ?? 1) * (JAS[cislo] ?? 1);
			novy.onBeforeCompile = (shader) => {
				shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_maps>', NAHRADA);
			};
			hotove.set(klic, novy);
		}
		return novy;
	};

	const projdi = (uzel: Object3D, zdedene?: string) => {
		const cislo = uzel.userData.svetlo === undefined ? zdedene : String(uzel.userData.svetlo);
		const atlas = cislo === undefined ? undefined : atlasy.get(cislo);
		const mesh = uzel as Mesh;
		if (cislo !== undefined && atlas && mesh.isMesh && mesh.geometry.hasAttribute('uv1')) {
			mesh.material = Array.isArray(mesh.material)
				? mesh.material.map((m) => zapeceny(m, cislo, atlas))
				: zapeceny(mesh.material, cislo, atlas);
			pocet++;
		}
		for (const dite of uzel.children) projdi(dite, cislo);
	};
	projdi(koren);
	return pocet;
}
