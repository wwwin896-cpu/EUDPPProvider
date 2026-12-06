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
 */
import { execSync } from 'node:child_process';
import { writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { dirname } from 'node:path';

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

    // Only page sources are ever looked up by the sitemap. Keeping every path
    // would add a key on each docs or asset commit, so the committed map would
    // go stale and dirty the tree on every build.
    const isPageSource = (p) => p.startsWith('src/pages/') || p === 'src/data/insights-locale.ts';

    const settle = () => {
      if (!file || !date) return;
      if (!isPageSource(file)) return;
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

const dates = gitFileDates();

if (dates) {
  mkdirSync(dirname(OUT), { recursive: true });
  writeFileSync(
    OUT,
    JSON.stringify({ source: 'git', files: Object.keys(dates).length, dates }, null, 0) + '\n',
    'utf8',
  );
  console.log(`[page-dates] ${Object.keys(dates).length} source files dated from git history`);
} else if (existsSync(OUT)) {
  console.log('[page-dates] no git history here - keeping the committed date map');
} else {
  mkdirSync(dirname(OUT), { recursive: true });
  writeFileSync(OUT, JSON.stringify({ source: 'none', files: 0, dates: {} }, null, 0) + '\n', 'utf8');
  console.log('[page-dates] no git history and no committed map - sitemap will use curated fallbacks');
}
