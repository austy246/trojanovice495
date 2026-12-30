/*
 * Vstupy prohlídky: klávesy, tažení po obraze a joystick pod palcem. Drží jen
 * okamžitý stav, který si smyčka každý snímek přečte.
 */
const VPRED = ['KeyW', 'ArrowUp'];
const VZAD = ['KeyS', 'ArrowDown'];
const RYCHLE = ['ShiftLeft', 'ShiftRight'];
const POUZITE = [...VPRED, ...VZAD, ...RYCHLE, 'KeyA', 'KeyD', 'ArrowLeft', 'ArrowRight', 'KeyE'];

/** tah kratší než tohle je klepnutí */
const KLEPNUTI_PX = 8;
const KLEPNUTI_MS = 400;

interface Udalosti {
	/** o kolik radiánů se pohled otočil */
	otoc(vodorovne: number, svisle: number): void;
	klepnuti(x: number, y: number): void;
	akce(): void;
}

export class Ovladani {
	private readonly klavesy = new Set<string>();
	private paka = { x: 0, y: 0 };
	private tah: { id: number; x: number; y: number; draha: number; cas: number } | null = null;

	constructor(okno: HTMLElement, platno: HTMLElement, joystick: HTMLElement, udalosti: Udalosti) {
		okno.addEventListener('keydown', (e) => {
			if (!POUZITE.includes(e.code) || e.ctrlKey || e.metaKey || e.altKey) return;
			e.preventDefault();
			if (e.code === 'KeyE' && !e.repeat) udalosti.akce();
			this.klavesy.add(e.code);
		});
		okno.addEventListener('keyup', (e) => this.klavesy.delete(e.code));
		window.addEventListener('blur', () => this.pust());

		platno.addEventListener('pointerdown', (e) => {
			if (this.tah || e.button !== 0) return;
			platno.setPointerCapture(e.pointerId);
			this.tah = { id: e.pointerId, x: e.clientX, y: e.clientY, draha: 0, cas: e.timeStamp };
		});
		platno.addEventListener('pointermove', (e) => {
			if (this.tah?.id !== e.pointerId) return;
			const dx = e.clientX - this.tah.x;
			const dy = e.clientY - this.tah.y;
			this.tah.x = e.clientX;
			this.tah.y = e.clientY;
			this.tah.draha += Math.hypot(dx, dy);
			// tažením se obraz „chytí“ a jede s prstem, jako u panoramat v mapách
			const citlivost = 2.2 / Math.min(platno.clientHeight, 900);
			udalosti.otoc(dx * citlivost, dy * citlivost);
		});
		platno.addEventListener('pointerup', (e) => {
			if (this.tah?.id !== e.pointerId) return;
			const { draha, cas } = this.tah;
			this.tah = null;
			if (draha < KLEPNUTI_PX && e.timeStamp - cas < KLEPNUTI_MS) udalosti.klepnuti(e.clientX, e.clientY);
		});
		platno.addEventListener('pointercancel', () => (this.tah = null));

		const knoflik = joystick.firstElementChild as HTMLElement;
		const posun = (e: PointerEvent) => {
			const r = joystick.getBoundingClientRect();
			const polomer = r.width / 2;
			let x = (e.clientX - r.left - polomer) / polomer;
			let y = (e.clientY - r.top - polomer) / polomer;
			const d = Math.max(1, Math.hypot(x, y));
			x /= d;
			y /= d;
			this.paka = { x, y };
			knoflik.style.transform = `translate(${x * polomer * 0.6}px, ${y * polomer * 0.6}px)`;
		};
		const pustPaku = () => {
			this.paka = { x: 0, y: 0 };
			knoflik.style.transform = '';
		};
		joystick.addEventListener('pointerdown', (e) => {
			joystick.setPointerCapture(e.pointerId);
			posun(e);
		});
		joystick.addEventListener('pointermove', (e) => {
			if (joystick.hasPointerCapture(e.pointerId)) posun(e);
		});
		joystick.addEventListener('pointerup', pustPaku);
		joystick.addEventListener('pointercancel', pustPaku);
	}

	pust() {
		this.klavesy.clear();
		this.tah = null;
	}

	/** vpřed a do strany v rozsahu -1..1, otáčení šipkami, rychlá chůze */
	stav() {
		const drzi = (kody: string[]) => (kody.some((k) => this.klavesy.has(k)) ? 1 : 0);
		let vpred = drzi(VPRED) - drzi(VZAD) - this.paka.y;
		let stranou = drzi(['KeyD']) - drzi(['KeyA']) + this.paka.x;
		const d = Math.max(1, Math.hypot(vpred, stranou));
		vpred /= d;
		stranou /= d;
		return { vpred, stranou, otaceni: drzi(['ArrowLeft']) - drzi(['ArrowRight']), rychle: drzi(RYCHLE) === 1 };
	}
}
