import { readFileSync } from 'node:fs';

const asset = new URL('./config.json', import.meta.url);
console.log(readFileSync(asset.pathname, 'utf8').trim());
