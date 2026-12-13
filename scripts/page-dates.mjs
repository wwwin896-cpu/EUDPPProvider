/**
 * Precomputes a per-source-file last-commit date map for the sitemap route.
 *
 * This runs before `astro build` (npm prebuild) because the route itself must
 * not import `node:child_process`: Cloudflare's `wrangler deploy` re-builds the
 * site with the Cloudflare adapter and tries to bundle every endpoint into the
 * worker, where Node builtins do not resolve.
 *
 * Cloudflare's build image has no usable git history (the checkout is not a full
 * clone), so the map computed there would be empty. Writing an empty map would
 * silently downgrade every URL to a curated date, so when the walk fails we keep
 * the committed src/data/page-dates.json instead. Refresh it by running
 * `node scripts/page-dates.mjs` locally and committing the result.
 *
 * A commit only re-dates a file when it changes text a reader can actually see.
 * Two earlier versions got this wrong: first every commit counted, then only
 * commits whose *subject* looked mechanical were skipped. That still let the
 * canonical trailing-slash sweep (2495040) re-date eleven pages whose copy never
 * moved. So the patch itself is now inspected: for each file, the added and
 * removed lines are compared after stripping URL-valued attributes and
 * collapsing whitespace. Identical means markup-only, and the date is not bumped.
 *
 * A third version dated page files only, which made the largest fix of that
 * month invisible: localising the footer, the cookie notice and the sample-data
 * disclaimer changed text on 113 pages, but those strings live in components/
 * and layouts/, so no URL's lastmod moved and no crawler had a reason to
 * refetch. Shared sources are now dated too, and each page inherits the newest
 * date among the files it actually imports.
 */
import { execSync } from 'node:child_process';
import { writeFileSync, mkdirSync, existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { dirname, extname, join, relative, resolve, sep } from 'node:path';

const OUT = 'src/data/page-dates.json';

// Fast path for commits that are mechanical by construction.
const SUBJECT_SKIP = /^(chore|test|ci|build|style)(\(|!?:)/i;

// Attributes that carry a destination, not copy. Dropping them keeps
// `href="/about"` -> `href="/about/"` invisible while `title` / `description`
// props still register as a text change.
const URL_ATTR = /\b(href|src|srcset|action|poster|formaction)\s*=\s*("[^"]*"|'[^']*')/gi;

// Neither comments nor a schema-only date assignment can reach a reader. No page
// on the site prints a revision date (checked across all 149 built pages), so
// dropping these lines cannot hide a visible change - but deleting a hardcoded
// `dateModified` was enough to re-date sixteen articles before this guard.
const COMMENT_ONLY = /^(\/\/|\/\*|\*|\{\/\*)/;
const DATE_ONLY =
  /^(?:export\s+)?(?:const|let|var\s+)?\s*(?:dateModified|datePublished|lastmod|LOCALE_ARTICLES_REVISED|revised|updated)\s*[:=]\s*['"]?\d{4}-\d{2}-\d{2}['"]?\s*,?\s*;?$/;

// Files that render on more than one route. Their copy belongs to every page
// that imports them, directly or through a layout.
const SHELL_PREFIXES = ['src/components/', 'src/layouts/', 'src/i18n/'];

// The de/fr/nl article bodies come from one shared data module rather than
// per-locale page files, so it is dated like a page source.
const SHARED_PAGE_DATA = 'src/data/insights-locale.ts';

// Rendered by every route. Folding their dates into the import closure re-dated
// all 144 URLs for a nav-label or footer tweak, which is the "unreliable
// lastmod" pattern crawlers discount. A page keeps the newest date from its own
// source and from the components that are actually page-specific.
const ALWAYS_ON = new Set([
  'src/layouts/Layout.astro',
  'src/components/Header.astro',
  'src/components/Footer.astro',
]);

function isCopy(line) {
  const t = line.trim();
  return t.length > 0 && !COMMENT_ONLY.test(t) && !DATE_ONLY.test(t);
}

function visible(line) {
  return line.replace(URL_ATTR, '').replace(/\s+/g, ' ').trim();
}

function sameText(added, removed) {
  const a = added.filter(isCopy).map(visible).filter((s) => s.length > 0).sort();
  const b = removed.filter(isCopy).map(visible).filter((s) => s.length > 0).sort();
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i += 1) if (a[i] !== b[i]) return false;
  return true;
}

function datedKind(path) {
  if (path.startsWith('src/pages/') || path === SHARED_PAGE_DATA) return 'page';
  if (SHELL_PREFIXES.some((p) => path.startsWith(p))) return 'shell';
  return null;
}

function gitFileDates() {
  try {
    const depth = Number(execSync('git rev-list --count HEAD', { encoding: 'utf8' }).trim());
    if (!Number.isFinite(depth) || depth < 10) return null;

    const raw = execSync('git log --no-merges -p --format=@@%cs%x09%s', {
      encoding: 'utf8',
      maxBuffer: 128 * 1024 * 1024,
    });

    // git log walks newest first, so the first date a path earns is its latest.
    const dates = {};
    let date = null;
    let subject = '';
    let file = null;
    let added = [];
    let removed = [];
    let binary = false;

    const settle = () => {
      if (!file || !date) return;
      if (!datedKind(file)) return;
      if (SUBJECT_SKIP.test(subject)) return;
      if (!binary && sameText(added, removed)) return;
      if (!Object.prototype.hasOwnProperty.call(dates, file)) dates[file] = date;
    };

    for (const rawLine of raw.split('\n')) {
      // Commit header, e.g. "@@2026-12-04\tfix(seo): ...". Hunk headers also
      // begin with "@@" but never with an ISO date plus a tab.
      if (/^@@\d{4}-\d{2}-\d{2}\t/.test(rawLine)) {
        settle();
        const [d, s] = rawLine.slice(2).split('\t');
        date = d || null;
        subject = s || '';
        file = null;
        added = [];
        removed = [];
        binary = false;
        continue;
      }
      const diffMatch = /^diff --git a\/(.*) b\/(.*)$/.exec(rawLine);
      if (diffMatch) {
        settle();
        file = diffMatch[2];
        added = [];
        removed = [];
        binary = false;
        continue;
      }
      // Hunk header: resets nothing, but marks the start of body lines.
      if (rawLine.startsWith('@@')) continue;
      // Diff metadata, not body: an added line of copy that starts with "--"
      // arrives as "+--", so it can never collide with these two prefixes.
      if (rawLine.startsWith('--- ') || rawLine.startsWith('+++ ')) continue;
      if (rawLine.startsWith('Binary files ') || rawLine.startsWith('GIT binary patch')) {
        binary = true;
        continue;
      }
      if (rawLine.startsWith('+')) added.push(rawLine.slice(1));
      else if (rawLine.startsWith('-')) removed.push(rawLine.slice(1));
    }
    settle();

    return Object.keys(dates).length > 0 ? dates : null;
  } catch {
    return null;
  }
}

const IMPORT_RE = /\bimport\s+(?:type\s+)?(?:[^'"]*?\sfrom\s+)?['"]([^'"]+)['"]/g;
const EXTRA_EXT = ['', '.astro', '.ts', '.js', '.mjs', '/index.astro', '/index.ts'];

function toPosix(p) {
  return p.split(sep).join('/');
}

/** Resolves a specifier the way the bundler would, for local files only. */
function resolveImport(fromFile, spec) {
  if (!spec.startsWith('.')) return null;
  const base = resolve(dirname(fromFile), spec);
  for (const suffix of EXTRA_EXT) {
    const candidate = base + suffix;
    // Keys in the date map are repo-relative (as git reports them), so the
    // graph has to speak the same dialect or every lookup misses.
    if (existsSync(candidate) && statSync(candidate).isFile()) {
      return toPosix(relative(process.cwd(), candidate));
    }
  }
  return null;
}

function directImports(file) {
  if (!existsSync(file)) return [];
  const text = readFileSync(file, 'utf8');
  const out = [];
  for (const m of text.matchAll(IMPORT_RE)) {
    const hit = resolveImport(file, m[1]);
    if (hit) out.push(hit);
  }
  return out;
}

function walkPages(dir, acc = []) {
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry);
    const st = statSync(full);
    if (st.isDirectory()) walkPages(full, acc);
    else if (['.astro', '.ts', '.md', '.mdx'].includes(extname(entry))) acc.push(toPosix(full));
  }
  return acc;
}

/**
 * Newest visible-copy date among everything the page imports, including the
 * page itself. A component change only reaches the pages that render it, so a
 * viewer-only edit does not re-date the whole site.
 */
function effectiveDates(ownDates) {
  const memo = new Map();

  const reach = (file) => {
    if (memo.has(file)) return memo.get(file);
    const seen = new Set();
    const stack = [file];
    while (stack.length) {
      const cur = stack.pop();
      if (seen.has(cur)) continue;
      seen.add(cur);
      for (const next of directImports(cur)) if (!seen.has(next)) stack.push(next);
    }
    memo.set(file, seen);
    return seen;
  };

  const result = {};
  const pages = existsSync('src/pages') ? walkPages('src/pages') : [];
  if (existsSync(SHARED_PAGE_DATA)) pages.push(SHARED_PAGE_DATA);

  for (const page of pages) {
    let best = ownDates[page] || null;
    for (const dep of reach(page)) {
      if (dep !== page && ALWAYS_ON.has(dep)) continue;
      const d = ownDates[dep];
      if (d && (!best || d > best)) best = d;
    }
    if (best) result[page] = best;
  }

  // Keep any dated page source that the walk could not see (deleted file, or a
  // route whose source was moved): dropping it would silently reset lastmod.
  for (const [file, date] of Object.entries(ownDates)) {
    if (!result[file] && datedKind(file) === 'page') result[file] = date;
  }

  return result;
}

const own = gitFileDates();

if (own) {
  const dates = effectiveDates(own);
  mkdirSync(dirname(OUT), { recursive: true });
  writeFileSync(
    OUT,
    JSON.stringify({ source: 'git', files: Object.keys(dates).length, dates }, null, 0) + '\n',
    'utf8',
  );
  const shell = Object.keys(own).filter((f) => datedKind(f) === 'shell').length;
  console.log(
    `[page-dates] ${Object.keys(dates).length} page sources dated (${shell} shared sources folded in)`,
  );
} else if (existsSync(OUT)) {
  console.log('[page-dates] no git history here - keeping the committed date map');
} else {
  mkdirSync(dirname(OUT), { recursive: true });
  writeFileSync(OUT, JSON.stringify({ source: 'none', files: 0, dates: {} }, null, 0) + '\n', 'utf8');
  console.log('[page-dates] no git history and no committed map - sitemap will use curated fallbacks');
}
