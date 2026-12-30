/*
 * Chůze po kolizní síti. Zdi řeší kapsle, která začíná až nad výškou kroku,
 * podlahu paprsek svisle dolů: schody, prahy a svah se tak přejdou plynule
 * a na šikmině se nestojí na místě klouzáním.
 */
import { Box3, DoubleSide, Line3, Ray, Vector3, type BufferGeometry } from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import type { Dvere } from './dvere.ts';

export const VYSKA_OCI = 1.62;
export const VYSKA = 1.75;
const POLOMER = 0.25;
/** přes co se dá přešlápnout; nízký stolek už je překážka */
const KROK = 0.35;
const DILEK = 0.05;
const DOLU = new Vector3(0, -1, 0);
const NAHORU = new Vector3(0, 1, 0);

export class Chuze {
	/** chodidla */
	readonly pozice = new Vector3();
	private pad = 0;
	/** kapsle se při posledním výpočtu něčeho dotkla, i když jen shora nebo zdola */
	private dotek = false;
	private readonly bvh: MeshBVH;

	private readonly dvere: Dvere[];

	constructor(kolize: BufferGeometry, dvere: Dvere[]) {
		this.dvere = dvere;
		this.bvh = new MeshBVH(kolize);
	}

	/** Rychlost v m/s ve vodorovné rovině. Vrátí true, když se poloha změnila. */
	krok(dt: number, vx: number, vz: number): boolean {
		const cas = Math.min(dt, 0.1);
		const pred = this.pozice.clone();
		const dilku = Math.max(1, Math.ceil((Math.hypot(vx, vz) * cas) / DILEK));
		for (let i = 0; i < dilku; i++) {
			const { x, z } = this.pozice;
			this.pozice.x += (vx * cas) / dilku;
			this.pozice.z += (vz * cas) / dilku;
			this.odZdi();
			// mimo model není na co šlápnout, tam se nechodí
			if (this.podlaha(this.pozice) === null) {
				this.pozice.x = x;
				this.pozice.z = z;
			}
			this.srovnejVysku(cas / dilku);
		}
		return pred.distanceToSquared(this.pozice) > 1e-8;
	}

	/** Postaví návštěvníka na místo, pokud se tam vejde a podlaha je v očekávané výšce. */
	postav(x: number, y: number, z: number): boolean {
		const misto = new Vector3(x, y, z);
		const zasah = this.dolu(misto);
		if (!zasah || Math.abs(zasah.point.y - y) > KROK) return false;
		misto.y = zasah.point.y;
		// strop obrácený nahoru je víko skříně nebo jiného tělesa, ve kterém by se stálo
		const nad = this.bvh.raycastFirst(new Ray(new Vector3(x, misto.y + KROK, z), NAHORU), DoubleSide);
		if (nad?.face && nad.face.normal.y > 0.1) return false;
		if (this.vytlaceni(misto).lengthSq() > 1e-6 || this.dotek) return false;
		this.pozice.copy(misto);
		this.pad = 0;
		return true;
	}

	/** Jak daleko je volno v úrovni očí. */
	vyhled(smerX: number, smerZ: number): number {
		const oci = this.pozice.clone().setY(this.pozice.y + VYSKA_OCI);
		const zasah = this.bvh.raycastFirst(new Ray(oci, new Vector3(smerX, 0, smerZ).normalize()), DoubleSide);
		return zasah?.distance ?? 30;
	}

	private dolu(p: Vector3) {
		return this.bvh.raycastFirst(new Ray(new Vector3(p.x, p.y + KROK, p.z), DOLU), DoubleSide);
	}

	private podlaha(p: Vector3): number | null {
		return this.dolu(p)?.point.y ?? null;
	}

	private srovnejVysku(cas: number) {
		const podlaha = this.podlaha(this.pozice);
		if (podlaha === null) return;
		const vyska = this.pozice.y - podlaha;
		if (vyska <= KROK && this.pad === 0) {
			this.pozice.y = podlaha;
			return;
		}
		this.pad += 9.8 * cas;
		this.pozice.y = Math.max(podlaha, this.pozice.y - this.pad * cas);
		if (this.pozice.y === podlaha) this.pad = 0;
	}

	private odZdi() {
		for (let i = 0; i < 4; i++) {
			const posun = this.vytlaceni(this.pozice);
			if (posun.lengthSq() < 1e-10) return;
			this.pozice.add(posun);
		}
	}

	/** Vodorovný posun, který kapsli dostane ven z překážek. */
	private vytlaceni(p: Vector3): Vector3 {
		const osa = new Line3(
			new Vector3(p.x, p.y + KROK + POLOMER, p.z),
			new Vector3(p.x, p.y + VYSKA - POLOMER, p.z),
		);
		const puvodne = osa.start.clone();
		this.dotek = false;
		const obal = new Box3();
		const naSiti = new Vector3();
		const naOse = new Vector3();
		this.bvh.shapecast({
			intersectsBounds: (box) => {
				obal.setFromPoints([osa.start, osa.end]).expandByScalar(POLOMER);
				return box.intersectsBox(obal);
			},
			intersectsTriangle: (trojuhelnik) => {
				const d = trojuhelnik.closestPointToSegment(osa, naSiti, naOse);
				if (d >= POLOMER) return false;
				this.dotek = true;
				const smer = naOse.sub(naSiti).setY(0);
				if (smer.lengthSq() < 1e-8) return false;
				smer.setLength(POLOMER - d);
				osa.start.add(smer);
				osa.end.add(smer);
				return false;
			},
		});
		for (const d of this.dvere) {
			const posun = d.vytlac({ x: osa.start.x, y: p.y, z: osa.start.z }, POLOMER);
			if (!posun) continue;
			const smer = new Vector3(posun[0], 0, posun[1]);
			osa.start.add(smer);
			osa.end.add(smer);
		}
		return osa.start.sub(puvodne);
	}
}
