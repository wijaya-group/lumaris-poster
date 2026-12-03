// LUMARIS poster — hand-in program.
//
// The poster image is already painted and checked in as entry.png beside
// this file (render.py is kept in the repo as the source that produced it).
// At grade time this program only carries that finished PNG from the bot
// directory to the output directory. It renders nothing and starts no
// other program, so nothing the grader lacks can fail it.

import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const botDir = process.env.MAKEFUN_BOT_DIR ?? "/bot";
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

const source = join(botDir, "entry.png");
const target = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);

const bytes = readFileSync(target);
const signature = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!bytes.subarray(0, 8).equals(signature)) {
  throw new Error("entry.png is not a PNG file");
}
const trailer = Buffer.from([
  0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
]);
if (!bytes.subarray(bytes.length - 12).equals(trailer)) {
  throw new Error("entry.png is truncated: no IEND trailer");
}
console.log(`wrote ${target} (${bytes.length} bytes)`);
