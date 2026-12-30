import assert from 'node:assert/strict';
import { test } from 'node:test';
import { BoxGeometry, BufferGeometry, PlaneGeometry } from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { Chuze } from '../src/lib/prohlidka/chuze.ts';
import { Dvere } from '../src/lib/prohlidka/dvere.ts';
import { keStene, mistnosti, mistnostV, podlaziVeVysce } from '../src/lib/prohlidka/pudorysMetry.ts';

const zem = (s = 20) => new PlaneGeometry(s, s).rotateX(-Math.PI / 2);
const kvadr = (x: number, y: number, z: number, sx: number, sy: number, sz: number) =>
	new BoxGeometry(sx, sy, sz).translate(x, y + sy / 2, z);
const slozit = (...casti: BufferGeometry[]) => mergeGeometries(casti);
const jdi = (c: Chuze, s: number, vx: number, vz: number, dt = 1 / 60) => {
	for (let t = 0; t < s; t += dt) c.krok(dt, vx, vz);
};

test('střed každé místnosti padne do ní', () => {
	assert.equal(mistnosti.length, 18);
	for (const m of mistnosti) assert.equal(mistnostV(...m.stred, m.podlazi)?.cislo, m.cislo);
	assert.equal(mistnostV(6, -4, 0), null);
	assert.equal(keStene(1, 1, 1, 0, [[0, 0], [4, 0], [4, 2], [0, 2]]), 3);
	assert.deepEqual([0, 1.4, 1.6, 3].map(podlaziVeVysce), [0, 0, 1, 1]);
});

test('zavřené dveře nepustí, otevřené ano', () => {
	const d = new Dvere('g01', 'kridlove', [-0.45, 0], [0.45, 0], 0, 2);
	const c = new Chuze(slozit(zem(), kvadr(-3, 0, 0, 5.1, 2.6, 0.2), kvadr(3, 0, 0, 5.1, 2.6, 0.2)), [d]);
	assert.ok(c.postav(0, 0, -2));
	jdi(c, 3, 0, 2);
	assert.ok(c.pozice.z < 0, 'zavřené dveře drží');
	assert.ok(d.prepni(c.pozice));
	while (d.krok(1 / 60, c.pozice));
	jdi(c, 3, 0, 2);
	assert.ok(c.pozice.z > 2, 'otevřenými se projde');
});

test('dveře se nezavřou o návštěvníka a pevné sklo se nehne', () => {
	const d = new Dvere('g01', 'kridlove', [-0.45, 0], [0.45, 0], 0, 2);
	const vedle = { x: 0, y: 0, z: 2 };
	const uvnitr = { x: 0, y: 0, z: 0.05 };
	d.prepni(vedle);
	while (d.krok(0.05, vedle));
	assert.equal(d.prepni(uvnitr), false);
	assert.ok(d.prepni(vedle));
	d.krok(0.05, uvnitr);
	assert.ok(d.otevrene, 'vstoupil do zavírajících se dveří, znovu se otevřou');
	assert.equal(new Dvere('g14', 'pevne', [0, 0], [1, 0], 0, 2).prepni(vedle), false);
});

test('zdí neprojde ani při dlouhém snímku', () => {
	const c = new Chuze(slozit(zem(), kvadr(0, 0, 0, 10, 2.6, 0.12)), []);
	assert.ok(c.postav(0, 0, -1));
	jdi(c, 10, 0.5, 3.5, 2);
	assert.ok(c.pozice.z < -0.3);
	assert.ok(Math.abs(c.pozice.y) < 1e-9);
});

test('po rampě vyjde nahoru a zase dolů', () => {
	const delka = Math.hypot(3, 3.5);
	const rampa = new PlaneGeometry(1, delka).rotateX(-Math.PI / 2).rotateX(-Math.atan2(3, 3.5)).translate(0, 1.5, 1.75);
	const c = new Chuze(slozit(zem(), rampa, new PlaneGeometry(4, 4).rotateX(-Math.PI / 2).translate(0, 3, 5.5)), []);
	assert.ok(c.postav(0, 0, -1));
	jdi(c, 3, 0, 2);
	assert.ok(Math.abs(c.pozice.y - 3) < 1e-6, `nahoře, y=${c.pozice.y}`);
	jdi(c, 3, 0, -2);
	assert.ok(Math.abs(c.pozice.y) < 1e-6, `dole, y=${c.pozice.y}`);
});

test('na okraji modelu se zastaví a nízký stolek je překážka', () => {
	const c = new Chuze(slozit(zem(6), kvadr(-2, 0, 0, 1, 0.4, 1)), []);
	assert.ok(c.postav(0, 0, 0));
	jdi(c, 5, 2, 0);
	assert.ok(c.pozice.x <= 3 && c.pozice.x > 2.8 && Math.abs(c.pozice.y) < 1e-9);
	jdi(c, 5, -2, 0);
	assert.ok(c.pozice.x > -1.5 && Math.abs(c.pozice.y) < 1e-9);
	assert.equal(c.postav(-2, 0, 0), false);
	assert.equal(c.postav(50, 0, 0), false);
	const skrin = new Chuze(slozit(zem(), kvadr(0, 0, 0, 2, 2.4, 2)), []);
	assert.equal(skrin.postav(0, 0, 0), false, 'uvnitř velké skříně se nestojí');
});
