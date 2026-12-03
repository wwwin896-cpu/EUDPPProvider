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
 */
import { execSync } from 'node:child_process';
import { writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { dirname } from 'node:path';

const OUT = 'src/data/page-dates.json';

// Mechanical commits never move a date. Deliberately narrow: in this repo both
// `refactor(copy)` and `docs(geo)` have rewritten user-visible page copy.
const SUBJECT_SKIP = /^(chore|test|ci|build|style)(\(|!?:)/i;

function gitFileDates() {
  try {
    const depth = Number(execSync('git rev-list --count HEAD', { encoding: 'utf8' }).trim());
    if (!Number.isFinite(depth) || depth < 10) return null;

    const raw = execSync('git log --no-merges --format=@@%cs%x09%s --name-only', {
      encoding: 'utf8',
      maxBuffer: 64 * 1024 * 1024,
    });

    // git log walks newest first, so the first date seen for a path is its latest.
    const dates = {};
    let date = null;
    let skip = false;

    for (const rawLine of raw.split('\n')) {
      const line = rawLine.trim();
      if (line.startsWith('@@')) {
        const [d, subject] = line.slice(2).split('\t');
        date = d || null;
        skip = SUBJECT_SKIP.test(subject || '');
        continue;
      }
      if (!line || !date || skip) continue;
      if (!Object.prototype.hasOwnProperty.call(dates, line)) dates[line] = date;
    }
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
