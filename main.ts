import { copyFileSync, mkdirSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';

const directory = resolve(process.env.MAKEFUN_OUTPUT_DIR || '/output');
mkdirSync(directory, { recursive: true });
const destination = join(directory, 'entry.png');
copyFileSync(new URL('./entry.png', import.meta.url), destination);
console.log(`${statSync(destination).size} bytes`);
