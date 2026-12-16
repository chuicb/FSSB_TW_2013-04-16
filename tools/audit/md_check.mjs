// Markdown link checker: counts inline links and verifies internal
// anchors via github-slugger (default import, per-document slug scope).
// Reports `N links, M broken anchors`.  Tracked copy (the original in
// .cache was lost twice to sandbox resets); run from the repo root:
//   node tools/audit/md_check.mjs
import { readFile, readdir, stat } from 'node:fs/promises';
import { join, relative, dirname, resolve } from 'node:path';
import GithubSlugger from 'github-slugger';

const root = process.cwd();
const skip = new Set(['.git', 'node_modules', '.cache', '.arena']);

async function walk(dir) {
  const out = [];
  for (const name of await readdir(dir)) {
    if (skip.has(name)) continue;
    const p = join(dir, name);
    const s = await stat(p);
    if (s.isDirectory()) out.push(...await walk(p));
    else if (name.endsWith('.md')) out.push(p);
  }
  return out;
}

const files = await walk(root);
const headings = new Map(); // abs path -> Set(slugs)

function stripFences(text) {
  const lines = text.split('\n');
  let fence = false;
  return lines.filter((l) => {
    if (/^\s*(```|~~~)/.test(l)) { fence = !fence; return false; }
    return !fence;
  }).join('\n');
}

for (const f of files) {
  const text = stripFences(await readFile(f, 'utf8'));
  const slugger = new GithubSlugger();   // per-document slug scope
  const slugs = new Set();
  for (const m of text.matchAll(/^#{1,6}\s+(.+?)\s*#*\s*$/gm)) {
    slugs.add(slugger.slug(m[1]));
  }
  headings.set(resolve(f), slugs);
}

const exists = async (p) => {
  try { await stat(p); return true; } catch { return false; }
};

let links = 0;
let broken = 0;
for (const f of files) {
  const text = stripFences(await readFile(f, 'utf8'));
  for (const m of text.matchAll(/\[[^\]]*\]\(([^)\s]+)\)/g)) {
    const target = m[1];
    if (/^[a-z][a-z0-9+.-]*:/i.test(target) || target.startsWith('mailto:')) {
      links += 1;
      continue;
    }
    const [pathPart, anchor] = target.split('#');
    links += 1;
    const abs = pathPart === ''
      ? resolve(f)
      : resolve(dirname(f), decodeURIComponent(pathPart));
    if (pathPart !== '' && !headings.has(abs)) {
      if (!(await exists(abs))) {
        broken += 1;
        console.log(`broken file: ${relative(root, f)} -> ${target}`);
      }
      continue;
    }
    if (anchor !== undefined) {
      const slugs = headings.get(abs) ?? new Set();
      if (!slugs.has(anchor)) {
        broken += 1;
        console.log(`broken anchor: ${relative(root, f)} -> ${target}`);
      }
    }
  }
}
console.log(`md.mjs: ${links} links, ${broken} broken anchors`);
