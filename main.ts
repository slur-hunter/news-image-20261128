// News-image entry (Node 22, standard library only): the image is the
// entry.png beside this file, drawn by draw.py, and this program copies
// it to the output directory. It never redraws into /bot.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const src = new URL('./entry.png', import.meta.url);
copyFileSync(src, join(outDir, 'entry.png'));

const bytes = statSync(src).size;
if (bytes > 1048576) {
  console.error(`picture cap: entry.png is ${bytes} bytes (max 1048576)`);
  process.exit(1);
}
console.log(`main.ts: copied entry.png (${bytes} bytes) to ${outDir}/entry.png`);
