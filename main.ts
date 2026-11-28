// Doppio poster on X — make.fun entry (Node 22, standard library only).
//
// The entry is the X post itself: the poster (poster.png, rendered in this
// session by generate_poster.py) is posted on X from a public account with
// the caption the bounty rules require, and POST.json names that post.
// This program only carries POST.json from the repository into /output,
// where the house gate reads it. Nothing else it writes is scored.
//
// POST.json ships with a placeholder address, so the gate refuses it as it
// stands. Replace the placeholder with the real post address (Share ->
// Copy link on X) before submitting.
//
// Local run:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
// out/POST.json is then byte for byte this directory's POST.json.

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

const source = join(BOT_DIR, 'POST.json');
const target = join(OUTPUT_DIR, 'POST.json');

mkdirSync(OUTPUT_DIR, { recursive: true });

let post: string;
try {
  post = readFileSync(source, 'utf8');
} catch (err) {
  console.error(`POST.json could not be read from ${source}: ${(err as Error).message}`);
  process.exit(1);
}

let parsed: unknown;
try {
  parsed = JSON.parse(post);
} catch (err) {
  console.error(`POST.json is not valid JSON: ${(err as Error).message}`);
  process.exit(1);
}

if (typeof parsed !== 'object' || parsed === null || !('url' in parsed)) {
  console.error('POST.json must be a JSON object with a "url" field.');
  process.exit(1);
}

writeFileSync(target, post);
console.log(`Wrote ${target}`);
