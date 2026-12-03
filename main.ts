// news-image-20261203 entry (Node 22, standard library only).
//
// The entry image is the entry.png beside this file. This program copies it
// to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), then prints
// any gate-limit breach to stderr so a local run shows it before submit.
// The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by 1024
// pixels; the judge sees exactly the bytes copied.

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, 'entry.png'));

const buf = readFileSync(src);
const problems: string[] = [];
if (buf.length > 1048576)
  problems.push(
    `picture cap: entry.png is ${buf.length.toLocaleString('en-US')} bytes (max 1,048,576)`,
  );
const dims = pngSize(buf);
if (!dims) problems.push('picture: entry.png is not a PNG whose size can be read');
else if (dims.w > 1024 || dims.h > 1024)
  problems.push(`picture cap: entry.png is ${dims.w}x${dims.h} pixels (max 1024x1024)`);
if (problems.length) {
  console.error(
    `main.ts: copied entry.png (${buf.length.toLocaleString('en-US')} bytes), but the gate refuses it:`,
  );
  for (const p of problems) console.error(`  ${p}`);
}

/** Width and height from a PNG's IHDR chunk, or null when not a PNG. */
function pngSize(b: Buffer): { w: number; h: number } | null {
  const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length < 24 || !sig.every((v, i) => b[i] === v)) return null;
  if (b.toString('ascii', 12, 16) !== 'IHDR') return null;
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}
