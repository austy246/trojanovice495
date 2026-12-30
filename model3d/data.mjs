// Vypíše src/data/pudorys.ts jako JSON pro Blender. Spouští ho postav.py.
import { prizemi, podkrovi, AZIMUT_VRCHU } from '../src/data/pudorys.ts';
console.log(JSON.stringify({ prizemi, podkrovi, AZIMUT_VRCHU }));
