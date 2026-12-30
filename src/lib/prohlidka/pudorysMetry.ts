/*
 * Půdorysy v souřadnicích 3D modelu. Schémata v pudorys.ts stojí v pixelech
 * svých skenů; model v metrech s počátkem v severozápadním vnějším rohu domu.
 * Obrys domu mají obojí společný, převod se proto opírá jen o něj.
 */
import { podkrovi, prizemi, type Bod, type PudorysSchema } from '../../data/pudorys.ts';

export type Podlazi = 0 | 1;

/** vnější rozměr domu v modelu: osa x a osa z, v metrech */
export const DUM = { x: 18.38, z: 16.01 };
/** výška podlahy obou podlaží */
export const PODLAHA: [number, number] = [0, 3];

export const schemata: [PudorysSchema, PudorysSchema] = [prizemi, podkrovi];

export function naMetry(podlazi: Podlazi, [px, py]: Bod): Bod {
	const xs = schemata[podlazi].obrys.map((b) => b[0]);
	const ys = schemata[podlazi].obrys.map((b) => b[1]);
	const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
	return [((px - x0) / (x1 - x0)) * DUM.x, ((py - y0) / (y1 - y0)) * DUM.z];
}

export const mistnosti = ([0, 1] as Podlazi[]).flatMap((podlazi) =>
	schemata[podlazi].mistnosti.map((m) => ({
		cislo: m.cislo,
		podlazi,
		body: m.body.map((b) => naMetry(podlazi, b)),
		stred: naMetry(podlazi, m.popisek),
	})),
);

export function uvnitr(x: number, z: number, body: Bod[]): boolean {
	let je = false;
	for (let i = 0, j = body.length - 1; i < body.length; j = i++) {
		const [xi, zi] = body[i];
		const [xj, zj] = body[j];
		if (zi > z !== zj > z && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) je = !je;
	}
	return je;
}

/** Kolik metrů je z bodu daným směrem ke stěně místnosti. */
export function keStene(x: number, z: number, sx: number, sz: number, body: Bod[]): number {
	let nej = Infinity;
	for (let i = 0, j = body.length - 1; i < body.length; j = i++) {
		const [ax, az] = body[j];
		const [ux, uz] = [body[i][0] - ax, body[i][1] - az];
		const jmenovatel = sx * uz - sz * ux;
		if (Math.abs(jmenovatel) < 1e-9) continue;
		const t = ((ax - x) * uz - (az - z) * ux) / jmenovatel;
		const u = ((ax - x) * sz - (az - z) * sx) / jmenovatel;
		if (t > 0 && u >= 0 && u <= 1) nej = Math.min(nej, t);
	}
	return nej;
}

/** Na schodech rozhoduje půlka výšky podlaží. */
export const podlaziVeVysce = (y: number): Podlazi => (y > PODLAHA[1] / 2 ? 1 : 0);

export const mistnostV = (x: number, z: number, podlazi: Podlazi) =>
	mistnosti.find((m) => m.podlazi === podlazi && uvnitr(x, z, m.body)) ?? null;
