/*
 * Chování jedněch dveří bez vazby na 3D. Křídlo je v půdorysu úsečka v zavřené
 * poloze; otevřené křídlo nepřekáží, aby se o něj v úzkých místech nezakopávalo.
 */
export type TypDveri = 'kridlove' | 'posuvne' | 'pevne';

export interface Misto {
	x: number;
	y: number;
	z: number;
}

const DOBA = 0.8;
/** od jakého otevření se dá projít */
const PRUCHOZI = 0.6;
/** blíž než takhle ke křídlu znamená, že návštěvník stojí ve dveřích */
const VE_DVERICH = 0.2;

export class Dvere {
	/** 0 zavřeno, 1 otevřeno */
	otevreni = 0;
	private cil = 0;
	readonly id: string;
	readonly typ: TypDveri;
	readonly a: [number, number];
	readonly b: [number, number];
	readonly yOd: number;
	readonly yDo: number;

	constructor(id: string, typ: TypDveri, a: [number, number], b: [number, number], yOd: number, yDo: number) {
		this.id = id;
		this.typ = typ;
		this.a = a;
		this.b = b;
		this.yOd = yOd;
		this.yDo = yDo;
	}

	get otevrene() {
		return this.cil === 1;
	}

	get stred(): [number, number] {
		return [(this.a[0] + this.b[0]) / 2, (this.a[1] + this.b[1]) / 2];
	}

	/** Vrátí false, když se nic nestalo: pevné sklo, nebo by se zavřely o návštěvníka. */
	prepni(hrac: Misto): boolean {
		if (this.typ === 'pevne' || (this.cil === 1 && this.stojiVeDverich(hrac))) return false;
		this.cil = this.cil === 1 ? 0 : 1;
		return true;
	}

	/** Vodorovná vzdálenost od zavřeného křídla. */
	vzdalenost(x: number, z: number): number {
		const [bx, bz] = this.nejblizsi(x, z);
		return Math.hypot(x - bx, z - bz);
	}

	/** Posune pohyb o čas; vrátí true, dokud se křídlo hýbe. */
	krok(dt: number, hrac: Misto): boolean {
		if (this.cil === 0 && this.otevreni > 0 && this.stojiVeDverich(hrac)) this.cil = 1;
		if (this.otevreni === this.cil) return false;
		const zmena = dt / DOBA;
		this.otevreni =
			this.cil === 1 ? Math.min(1, this.otevreni + zmena) : Math.max(0, this.otevreni - zmena);
		return true;
	}

	/** Plynulý rozjezd a dojezd. */
	get poloha() {
		const t = this.otevreni;
		return t * t * (3 - 2 * t);
	}

	/** Odtlačí kruh o poloměru r od zavřeného křídla; null, když nepřekáží. */
	vytlac({ x, y, z }: Misto, r: number): [number, number] | null {
		if (this.otevreni > PRUCHOZI || !this.veVysce(y)) return null;
		const [bx, bz] = this.nejblizsi(x, z);
		const dx = x - bx;
		const dz = z - bz;
		const d = Math.hypot(dx, dz);
		if (d >= r || d === 0) return null;
		return [(dx / d) * (r - d), (dz / d) * (r - d)];
	}

	private veVysce(y: number) {
		return y + 1.7 > this.yOd && y + 0.3 < this.yDo;
	}

	private stojiVeDverich({ x, y, z }: Misto) {
		return this.veVysce(y) && this.vzdalenost(x, z) < VE_DVERICH;
	}

	private nejblizsi(x: number, z: number): [number, number] {
		const [ax, az] = this.a;
		const ux = this.b[0] - ax;
		const uz = this.b[1] - az;
		const t = Math.max(0, Math.min(1, ((x - ax) * ux + (z - az) * uz) / (ux * ux + uz * uz || 1)));
		return [ax + ux * t, az + uz * t];
	}
}
