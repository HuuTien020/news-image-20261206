// news-image-20261206 entrypoint (Node 22, standard library only).
// The entry is the PNG beside this file; the program copies it to the
// output directory. It also checks the gate's picture limits locally and
// reports any problem on stderr, so a bad file is caught before submit.
//
// Run outside the grader's container with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFile, readFile, stat } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SOURCE = join(HERE, "entry.png");
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const TARGET = join(OUT_DIR, "entry.png");

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

// Width and height from a PNG's IHDR chunk (bytes 16..24), or null.
function pngSize(head) {
  if (head.length < 24) return null;
  if (!head.subarray(0, 8).equals(PNG_MAGIC)) return null;
  if (head.toString("ascii", 12, 16) !== "IHDR") return null;
  return { width: head.readUInt32BE(16), height: head.readUInt32BE(20) };
}

// Every gate limit the picture breaks, as human-readable lines.
async function checkPicture(path) {
  const problems = [];
  const info = await stat(path);
  const head = (await readFile(path)).subarray(0, 24);
  const size = pngSize(head);
  if (info.size > MAX_BYTES) {
    problems.push(`picture cap: entry.png is ${info.size} bytes (max ${MAX_BYTES})`);
  }
  if (size === null) {
    problems.push("picture: entry.png is not a PNG whose size can be read");
  } else {
    if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
      problems.push(
        `picture cap: entry.png is ${size.width}x${size.height} pixels (max ${MAX_SIDE}x${MAX_SIDE})`,
      );
    }
    if (size.width < 1 || size.height < 1) {
      problems.push(`picture cap: entry.png is ${size.width}x${size.height} pixels (min 1x1)`);
    }
  }
  return { problems, size, bytes: info.size };
}

const { problems, size, bytes } = await checkPicture(SOURCE);
await copyFile(SOURCE, TARGET);
if (size !== null) {
  console.log(`entry.png: ${bytes} bytes, ${size.width}x${size.height} pixels -> ${TARGET}`);
} else {
  console.log(`entry.png: ${bytes} bytes -> ${TARGET}`);
}
for (const line of problems) console.error(line);
