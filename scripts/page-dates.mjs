/**
 * Precomputes a per-source-file last-commit date map for the sitemap route.
 *
 * This runs before `astro build` (npm prebuild) because the route itself must
 * not import `node:child_process`: Cloudflare's `wrangler deploy` re-builds the
 * site with the Cloudflare adapter and tries to bundle every endpoint into the
 * worker, where Node builtins do not resolve. Keeping the git call out of the
 * route keeps the bundle clean.
 *
 * Never fails the build: with no git (or a shallow CI checkout) it writes an
 * empty map and the route falls back to its curated constants.
 */
import { execSync } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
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
    return dates;
  } catch {
    return null;
  }
}

const dates = gitFileDates();

mkdirSync(dirname(OUT), { recursive: true });
writeFileSync(
  OUT,
  JSON.stringify(
    {
      source: dates ? 'git' : 'none',
      files: dates ? Object.keys(dates).length : 0,
      dates: dates || {},
    },
    null,
    0,
  ) + '\n',
  'utf8',
);

console.log(
  dates
    ? `[page-dates] ${Object.keys(dates).length} source files dated from git history`
    : '[page-dates] git history unavailable - sitemap will use curated fallback dates',
);
