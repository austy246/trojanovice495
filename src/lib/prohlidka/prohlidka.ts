/*
 * Virtuální prohlídka: spojuje model, chůzi, dveře a ovládání s okénkem na
 * stránce. Načítá se dynamickým importem až po kliknutí, takže Three.js ani
 * model návštěvníka, který prohlídku nechce, nic nestojí.
 */
import { NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, Raycaster, Scene, Vector2, Vector3, WebGLRenderer, type Object3D } from 'three';
import { Chuze, VYSKA, VYSKA_OCI } from './chuze.ts';
import { Ovladani } from './ovladani.ts';
import { keStene, mistnosti, mistnostV, PODLAHA, podlaziVeVysce, uvnitr, type Podlazi } from './pudorysMetry.ts';
import { najdiDvere, nacti, pripravSvetlo, slozKolize, type DvereVeScene } from './scena.ts';
import { nactiAtlasy, pripojSvetlo } from './svetlo.ts';

const RYCHLOST = 1.9;
const RYCHLOST_BEH = 3.6;
const DOSAH_DVERI = 2.4;
/** před vchodem, pohled na dům */
const START = { x: 6.35, z: -3.6, pohled: Math.PI };

const jeVidet = (uzel: Object3D) => {
	for (let o: Object3D | null = uzel; o; o = o.parent) if (!o.visible) return false;
	return true;
};

export interface Ukazatele {
	stahovani(bajtu: number, celkem: number): void;
	misto(cislo: string | null, podlazi: Podlazi): void;
	poloha(x: number, z: number, pohled: number): void;
	/** dveře na dosah: true otevřené, false zavřené, null žádné */
	dvere(otevrene: boolean | null): void;
}

export class Prohlidka {
	private readonly renderer: WebGLRenderer;
	private readonly scena = new Scene();
	private readonly kamera = new PerspectiveCamera(68, 1, 0.05, 400);
	private readonly ovladani: Ovladani;
	private readonly platno: HTMLCanvasElement;
	private readonly ukazatele: Ukazatele;
	private koren!: Object3D;
	private chuze!: Chuze;
	private dvere: DvereVeScene[] = [];
	private naDosah: DvereVeScene | null = null;
	private pohled = START.pohled;
	private sklon = 0;
	private vyskaOci = VYSKA_OCI;
	private bezi = false;
	private prekreslit = true;
	private cas = 0;
	private ukazane = '';
	/** podíl plného rozlišení; na pomalé grafice klesá, aby chůze zůstala plynulá */
	private rozliseni = 1;
	private pomalych = 0;

	/** Vyhodí výjimku, když prohlížeč nemá WebGL. */
	constructor(okno: HTMLElement, platno: HTMLCanvasElement, joystick: HTMLElement, ukazatele: Ukazatele) {
		this.platno = platno;
		this.ukazatele = ukazatele;
		this.renderer = new WebGLRenderer({ canvas: platno, antialias: true });
		this.renderer.toneMapping = NeutralToneMapping;
		this.renderer.shadowMap.enabled = true;
		this.renderer.shadowMap.type = PCFSoftShadowMap;
		// stín se mění jen s dveřmi, počítat ho každý snímek by bylo zbytečné
		this.renderer.shadowMap.autoUpdate = false;
		this.kamera.rotation.order = 'YXZ';
		this.ovladani = new Ovladani(okno, platno, joystick, {
			otoc: (vodorovne, svisle) => {
				this.pohled += vodorovne;
				this.sklon = Math.max(-1.3, Math.min(1.3, this.sklon + svisle));
				this.prekreslit = true;
			},
			klepnuti: (x, y) => this.klepni(x, y),
			akce: () => this.prepniNaDosah(),
		});
		new ResizeObserver(() => (this.prekreslit = true)).observe(platno);
		platno.addEventListener('webglcontextrestored', () => {
			this.renderer.shadowMap.needsUpdate = true;
			this.prekreslit = true;
		});
	}

	async priprav(url: string, atlasy: Record<string, string>) {
		const telefon = matchMedia('(pointer: coarse)').matches;
		const [koren, svetlo] = await Promise.all([
			nacti(url, telefon, this.ukazatele.stahovani),
			nactiAtlasy(atlasy, telefon),
		]);
		this.koren = koren;
		pripojSvetlo(koren, svetlo);
		this.dvere = najdiDvere(this.koren);
		this.chuze = new Chuze(slozKolize(this.koren, this.dvere), this.dvere.map((d) => d.logika));
		this.scena.add(this.koren);
		pripravSvetlo(this.scena, this.koren, this.renderer, telefon ? 2048 : 4096);
		this.renderer.shadowMap.needsUpdate = true;
		this.predDum();
	}

	spust() {
		if (this.bezi) return;
		this.bezi = true;
		this.prekreslit = true;
		this.cas = performance.now();
		requestAnimationFrame(this.snimek);
	}

	zastav() {
		this.bezi = false;
		this.ovladani.pust();
	}

	predDum() {
		// výška terénu před vchodem není daná, zkouší se od podlahy dolů
		for (let y = 0.4; y > -2; y -= 0.2) {
			if (!this.chuze.postav(START.x, y, START.z)) continue;
			this.pohled = START.pohled;
			this.poPresunu();
			return;
		}
	}

	/**
	 * Přesun do místnosti na volné místo, odkud je jí vidět nejvíc. Dohled se
	 * počítá jen ke stěnám místnosti, jinak by pohled utekl oknem ven.
	 */
	doMistnosti(cislo: string) {
		const m = mistnosti.find((x) => x.cislo === cislo);
		if (!m) return;
		const SMERU = 16;
		const mista: { dohled: number; x: number; z: number; pohled: number }[] = [];
		const xs = m.body.map((b) => b[0]);
		const zs = m.body.map((b) => b[1]);
		for (let x = Math.min(...xs) + 0.3; x < Math.max(...xs); x += 0.4) {
			for (let z = Math.min(...zs) + 0.3; z < Math.max(...zs); z += 0.4) {
				if (!uvnitr(x, z, m.body) || !this.chuze.postav(x, PODLAHA[m.podlazi], z)) continue;
				if (this.dvere.some((d) => d.logika.yOd < PODLAHA[m.podlazi] + 1 && d.logika.yDo > PODLAHA[m.podlazi] + 1 && d.logika.vzdalenost(x, z) < 0.6)) continue;
				const dohledy = Array.from({ length: SMERU }, (_, k) => {
					const uhel = (k * 2 * Math.PI) / SMERU;
					const [sx, sz] = [-Math.sin(uhel), -Math.cos(uhel)];
					return Math.min(keStene(x, z, sx, sz, m.body), this.chuze.vyhled(sx, sz));
				});
				const vyhledy = dohledy.map((d, k) => d + dohledy[(k + 1) % SMERU] + dohledy[(k + SMERU - 1) % SMERU]);
				const dohled = Math.max(...vyhledy);
				mista.push({ dohled, x, z, pohled: (vyhledy.indexOf(dohled) * 2 * Math.PI) / SMERU });
			}
		}
		mista.sort((a, b) => b.dohled - a.dohled);
		const nej = mista.find((misto) => this.vejdeSe(misto.x, PODLAHA[m.podlazi], misto.z));
		if (!nej) return;
		this.chuze.postav(nej.x, PODLAHA[m.podlazi], nej.z);
		this.pohled = nej.pohled;
		this.poPresunu();
	}

	/** Pod šikminou by hlava koukala střechou ven; rozhoduje to, co je vidět. */
	private vejdeSe(x: number, y: number, z: number): boolean {
		const nahoru = new Raycaster(new Vector3(x, y + 1, z), new Vector3(0, 1, 0));
		const strop = nahoru.intersectObject(this.koren, true).find(({ object }) => jeVidet(object));
		return strop !== undefined && strop.distance + 1 > VYSKA + 0.1;
	}

	prepniNaDosah() {
		if (this.naDosah) this.naDosah.logika.prepni(this.chuze.pozice);
	}

	private poPresunu() {
		this.sklon = 0;
		this.vyskaOci = this.chuze.pozice.y + VYSKA_OCI;
		this.prekreslit = true;
	}

	private klepni(clientX: number, clientY: number) {
		const r = this.platno.getBoundingClientRect();
		const bod = new Vector2(((clientX - r.left) / r.width) * 2 - 1, 1 - ((clientY - r.top) / r.height) * 2);
		const paprsek = new Raycaster();
		paprsek.setFromCamera(bod, this.kamera);
		paprsek.far = 6;
		// první viditelná věc pod prstem; kolizní sítě jsou schované, ale paprsek je vidí
		const zasah = paprsek.intersectObject(this.koren, true).find(({ object }) => jeVidet(object));
		const cil = this.dvere.find((d) => {
			for (let o = zasah?.object ?? null; o; o = o.parent) if (o === d.uzel) return true;
			return false;
		});
		cil?.logika.prepni(this.chuze.pozice);
	}

	private readonly snimek = (ted: number) => {
		if (!this.bezi) return;
		requestAnimationFrame(this.snimek);
		const dt = Math.max(0, Math.min(0.1, (ted - this.cas) / 1000));
		this.cas = ted;

		const { vpred, stranou, otaceni, rychle } = this.ovladani.stav();
		if (otaceni) {
			this.pohled += otaceni * dt * 1.8;
			this.prekreslit = true;
		}
		const v = rychle ? RYCHLOST_BEH : RYCHLOST;
		const [s, c] = [Math.sin(this.pohled), Math.cos(this.pohled)];
		if (this.chuze.krok(dt, (-s * vpred + c * stranou) * v, (-c * vpred - s * stranou) * v)) this.prekreslit = true;

		for (const d of this.dvere) {
			if (!d.logika.krok(dt, this.chuze.pozice)) continue;
			d.nastav(d.logika.poloha);
			this.renderer.shadowMap.needsUpdate = true;
			this.prekreslit = true;
		}

		// oči dojíždějí za chodidly, aby prahy a schody nedrncaly
		const ciloveOci = this.chuze.pozice.y + VYSKA_OCI;
		if (Math.abs(ciloveOci - this.vyskaOci) > 0.001) {
			this.vyskaOci += (ciloveOci - this.vyskaOci) * Math.min(1, dt * 14);
			this.prekreslit = true;
		}
		if (!this.prekreslit) return;
		// jen souvislý pohyb; první snímek po klidu má dlouhý čas vždycky
		this.pomalych = dt > 0.024 ? this.pomalych + 1 : Math.max(0, this.pomalych - 2);
		if (this.pomalych > 25 && this.rozliseni > 0.75) {
			this.rozliseni -= 0.1;
			this.pomalych = 0;
		}
		this.vykresli();
	};

	private vykresli() {
		this.prekreslit = false;
		const { clientWidth: sirka, clientHeight: vyska } = this.platno;
		if (!sirka || !vyska) return;
		const hustota = Math.min(devicePixelRatio, 1.5) * this.rozliseni;
		const velikost = this.renderer.getSize(new Vector2());
		if (velikost.x !== sirka || velikost.y !== vyska || this.renderer.getPixelRatio() !== hustota) {
			this.renderer.setPixelRatio(hustota);
			this.renderer.setSize(sirka, vyska, false);
			this.kamera.aspect = sirka / vyska;
			// na výšku držené obrazovce by zbyl jen úzký průhled
			this.kamera.fov = sirka < vyska ? 80 : 68;
			this.kamera.updateProjectionMatrix();
		}
		const { x, y, z } = this.chuze.pozice;
		this.kamera.position.set(x, this.vyskaOci, z);
		this.kamera.rotation.set(this.sklon, this.pohled, 0);
		this.renderer.render(this.scena, this.kamera);

		const podlazi = podlaziVeVysce(y);
		this.ukazatele.poloha(x, z, this.pohled);
		this.najdiNaDosah();
		const misto = mistnostV(x, z, podlazi)?.cislo ?? null;
		const otevrene = this.naDosah?.logika.otevrene ?? null;
		const nove = `${misto}|${podlazi}|${otevrene}`;
		if (nove === this.ukazane) return;
		this.ukazane = nove;
		this.ukazatele.misto(misto, podlazi);
		this.ukazatele.dvere(otevrene);
	}

	/** Nejbližší dveře, na které se návštěvník zhruba dívá. */
	private najdiNaDosah() {
		const { x, y, z } = this.chuze.pozice;
		let nej = DOSAH_DVERI;
		this.naDosah = null;
		for (const d of this.dvere) {
			if (d.logika.typ === 'pevne' || y + 1 < d.logika.yOd || y + 1 > d.logika.yDo) continue;
			const [dx, dz] = [d.logika.stred[0] - x, d.logika.stred[1] - z];
			const daleko = Math.hypot(dx, dz);
			const pred = (-Math.sin(this.pohled) * dx - Math.cos(this.pohled) * dz) / (daleko || 1);
			if (daleko < nej && (pred > 0.6 || daleko < 0.4)) {
				nej = daleko;
				this.naDosah = d;
			}
		}
	}
}
