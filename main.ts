// Astral Age Sprint entry program (Node 22, stdlib only).
// Copies the pre-built keyframes sheet to the make.fun output dir
// and prints the path. The video itself was made on the build machine
// by build-video.py; this program only hands in the sheet.
import { copyFileSync, existsSync, mkdirSync, readdirSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";

// Make sure the output directory exists, and clear only its contents —
// never delete the directory itself (the grader owns the mount point).
mkdirSync(outDir, { recursive: true });
for (const name of readdirSync(outDir)) {
  rmSync(join(outDir, name), { recursive: true, force: true });
}

const src = join(here, "keyframes.jpg");
if (!existsSync(src)) {
  throw new Error(`keyframes.jpg not found next to main.ts: ${src}`);
}
const dest = join(outDir, "entry.png");
copyFileSync(src, dest);
console.log(dest);
