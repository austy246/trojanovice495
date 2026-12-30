/*
 * Načtení modelu a jeho rozebrání na to, co prohlídka potřebuje: dveře
 * a kolizní síť. Hledá se podle extras uzlů (smlouva v návrhu prohlídky),
 * takže model jde vyměnit bez zásahu do kódu.
 */
import {
	BackSide,
	Box3,
	BufferAttribute,
	BufferGeometry,
	Color,
	DirectionalLight,
	Fog,
	HemisphereLight,
	Matrix4,
	Mesh,
	MeshBasicMaterial,
	Object3D,
	PMREMGenerator,
	Scene,
	SphereGeometry,
	Vector3,
	type WebGLRenderer,
} from 'three';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
import { GLTFLoader, type GLTFParser } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { Dvere, type TypDveri } from './dvere.ts';
import { DUM } from './pudorysMetry.ts';

export interface DvereVeScene {
	logika: Dvere;
	uzel: Object3D;
	/** nastaví křídlo podle otevření 0..1 */
	nastav(poloha: number): void;
}

/** Delší strana textury na telefonu; v plné velikosti by textury zabraly přes 700 MB paměti. */
const TEXTURA_TELEFON = 512;

/**
 * Úsporné načtení pro telefon: bez normálových map a s texturami zmenšenými
 * hned při dekódování, po pár naráz, aby nevyskočila ani špička paměti.
 */
function uspornyParser(parser: GLTFParser) {
	for (const m of parser.json.materials ?? []) delete m.normalTexture;
	const fronta: (() => Promise<void>)[] = [];
	let bezicich = 0;
	const dalsi = () => {
		while (bezicich < 4 && fronta.length) {
			bezicich++;
			fronta.shift()!().finally(() => {
				bezicich--;
				dalsi();
			});
		}
	};
	const volby = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' } as const;
	const zmensena = async (url: string) => {
		const cela = await createImageBitmap(await (await fetch(url)).blob(), volby);
		const pomer = TEXTURA_TELEFON / Math.max(cela.width, cela.height);
		if (pomer >= 1) return cela;
		const mala = await createImageBitmap(cela, {
			...volby,
			resizeWidth: Math.round(cela.width * pomer),
			resizeHeight: Math.round(cela.height * pomer),
			resizeQuality: 'medium',
		});
		cela.close();
		return mala;
	};
	const nahrada = {
		isImageBitmapLoader: true,
		load(url: string, hotovo: (obraz: ImageBitmap) => void, _prubeh: unknown, chyba: (e: unknown) => void) {
			fronta.push(() => zmensena(url).then(hotovo, chyba));
			dalsi();
		},
	};
	(parser as unknown as { textureLoader: unknown }).textureLoader = nahrada;
	return { name: 'usporne-textury' };
}

export function nacti(
	url: string,
	telefon: boolean,
	prubeh: (bajtu: number, celkem: number) => void,
): Promise<Object3D> {
	// dekodér přibalí Vite z balíčku three
	const draco = new DRACOLoader();
	const loader = new GLTFLoader().setDRACOLoader(draco);
	if (telefon) loader.register(uspornyParser);
	return new Promise<Object3D>((hotovo, chyba) =>
		loader.load(url, (gltf) => hotovo(gltf.scene), (e) => prubeh(e.loaded, e.total), chyba),
	).finally(() => draco.dispose());
}

const meshe = (koren: Object3D): Mesh[] => {
	const nalezene: Mesh[] = [];
	koren.traverse((o) => {
		if ((o as Mesh).isMesh) nalezene.push(o as Mesh);
	});
	return nalezene;
};

export function najdiDvere(koren: Object3D): DvereVeScene[] {
	koren.updateMatrixWorld(true);
	const nalezene: DvereVeScene[] = [];
	koren.traverse((uzel) => {
		const { dvere_id: id, dvere_typ: typ, zavreno_rad, smer, max_uhel_rad, posun_m } = uzel.userData;
		if (!id || meshe(uzel).length === 0) return;

		// křídlo je v půdorysu úsečka podél delší strany svého obalu
		const doUzlu = new Matrix4().copy(uzel.matrixWorld).invert();
		const obal = new Box3();
		for (const m of meshe(uzel)) {
			m.geometry.computeBoundingBox();
			obal.union(m.geometry.boundingBox!.clone().applyMatrix4(new Matrix4().multiplyMatrices(doUzlu, m.matrixWorld)));
		}
		const stred = obal.getCenter(new Vector3());
		const podelX = obal.max.x - obal.min.x >= obal.max.z - obal.min.z;
		const kraj = (strana: 'min' | 'max'): [number, number] => {
			const b = podelX ? new Vector3(obal[strana].x, 0, stred.z) : new Vector3(stred.x, 0, obal[strana].z);
			uzel.localToWorld(b);
			return [b.x, b.z];
		};
		const svet = new Box3().setFromObject(uzel);
		const logika = new Dvere(id, typ as TypDveri, kraj('min'), kraj('max'), svet.min.y, svet.max.y);

		const vychozi = uzel.position.clone();
		const osaX = new Vector3(1, 0, 0).applyQuaternion(uzel.quaternion);
		const nastav =
			typ === 'kridlove'
				? (p: number) => uzel.rotation.set(0, zavreno_rad + smer * p * (max_uhel_rad ?? Math.PI / 2), 0)
				: (p: number) => uzel.position.copy(vychozi).addScaledVector(osaX, (posun_m ?? 0) * p);
		nalezene.push({ logika, uzel, nastav });
	});
	return nalezene;
}

/** Spojí kolizní sítě do jedné geometrie ve světových souřadnicích a schová je. */
export function slozKolize(koren: Object3D, dvere: DvereVeScene[]): BufferGeometry {
	koren.updateMatrixWorld(true);
	const uzly: Object3D[] = [];
	koren.traverse((o) => {
		if (o.userData.kolize) uzly.push(o);
	});
	const kridla = new Set(dvere.flatMap((d) => meshe(d.uzel)));
	// model bez kolizních sítí: naráží se do všeho, co je vidět
	const zdroje = uzly.length ? new Set(uzly.flatMap(meshe)) : new Set(meshe(koren).filter((m) => !kridla.has(m)));
	for (const uzel of uzly) uzel.visible = false;

	const body: number[] = [];
	const v = new Vector3();
	for (const m of zdroje) {
		const poloha = m.geometry.getAttribute('position');
		const index = m.geometry.index;
		const pocet = index?.count ?? poloha.count;
		for (let i = 0; i < pocet; i++) {
			v.fromBufferAttribute(poloha, index ? index.getX(i) : i).applyMatrix4(m.matrixWorld);
			body.push(v.x, v.y, v.z);
		}
	}
	return new BufferGeometry().setAttribute('position', new BufferAttribute(new Float32Array(body), 3));
}

/** Okolí pro odrazy na skle, nerezu a podlaze: světlá obloha nad teplou zemí. */
function odrazy(renderer: WebGLRenderer) {
	const okoli = new Scene();
	const koule = new SphereGeometry(10, 32, 16);
	const poloha = koule.getAttribute('position');
	const [zeme, obzor, nebe] = [new Color('#8d8374'), new Color('#ffffff'), new Color('#b9d3ea')];
	const barvy = new Float32Array(poloha.count * 3);
	for (let i = 0; i < poloha.count; i++) {
		const v = poloha.getY(i) / 10;
		const barva = obzor.clone().lerp(v < 0 ? zeme : nebe, Math.min(1, Math.abs(v) * (v < 0 ? 4 : 1.5)));
		barva.toArray(barvy, i * 3);
	}
	koule.setAttribute('color', new BufferAttribute(barvy, 3));
	const material = new MeshBasicMaterial({ vertexColors: true, side: BackSide });
	okoli.add(new Mesh(koule, material));
	const generator = new PMREMGenerator(renderer);
	const mapa = generator.fromScene(okoli, 0.02).texture;
	generator.dispose();
	koule.dispose();
	material.dispose();
	return mapa;
}

/** Obloha, slunce a stíny. Slunce stojí na jihu až jihozápadě, kam míří obytná hala. */
export function pripravSvetlo(scena: Scene, koren: Object3D, renderer: WebGLRenderer, stin: number) {
	const obloha = new Color('#cfe1ef');
	scena.background = obloha;
	scena.fog = new Fog(obloha, 40, 140);
	scena.add(new HemisphereLight('#f4f7fb', '#d9d0c2', 1.1));
	scena.environment = odrazy(renderer);
	scena.environmentIntensity = 0.7;

	const slunce = new DirectionalLight('#fff1dc', 3.4);
	const stred = new Vector3(DUM.x / 2 + 5, 0, DUM.z / 2 - 4);
	// osa x modelu má azimut 146°, slunce azimut 200° a výšku 42°
	const uhel = ((200 - 146) * Math.PI) / 180;
	const vyska = (42 * Math.PI) / 180;
	const smer = new Vector3(Math.cos(uhel) * Math.cos(vyska), Math.sin(vyska), Math.sin(uhel) * Math.cos(vyska));
	slunce.position.copy(stred).addScaledVector(smer, 50);
	slunce.target.position.copy(stred);
	slunce.castShadow = true;
	slunce.shadow.mapSize.set(stin, stin);
	slunce.shadow.normalBias = 0.03;
	Object.assign(slunce.shadow.camera, { left: -24, right: 24, top: 24, bottom: -24, near: 5, far: 100 });
	scena.add(slunce, slunce.target);

	for (const m of meshe(koren)) {
		const materialy = Array.isArray(m.material) ? m.material : [m.material];
		// sklo světlo pouští
		m.castShadow = !materialy.some((mat) => mat.transparent || ('transmission' in mat && Number(mat.transmission) > 0));
		m.receiveShadow = true;
	}
}
