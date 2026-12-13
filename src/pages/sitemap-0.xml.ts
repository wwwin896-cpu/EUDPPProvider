import type { APIRoute } from 'astro';
import pageDates from '../data/page-dates.json';

/**
 * lastmod is the date of the newest commit that touched the source file a URL is
 * rendered from. Reporting the build timestamp on every deploy is a known
 * signal-quality problem and makes crawlers discount the field.
 *
 * The git walk lives in scripts/page-dates.mjs (npm prebuild) and lands in
 * src/data/page-dates.json. The route imports no Node builtins on purpose:
 * Cloudflare's `wrangler deploy` re-builds with the Cloudflare adapter and tries
 * to bundle every endpoint into the worker, where node:child_process fails to
 * resolve and the whole deploy dies.
 *
 * Two guards keep the dates honest:
 *  - commits that only shuffle files, formatting, tests or CI never move a date,
 *    so metadata-only work does not claim freshness for the pages themselves.
 *    The skip list is deliberately narrow: in this repo `refactor(copy)` and
 *    `docs(geo)` have both rewritten user-visible copy and cited clauses, so
 *    treating those prefixes as non-content would hide real page edits;
 *  - on a shallow clone (CI checkouts are often depth 1) the map is empty and we
 *    fall back to the curated constants below instead of stamping today on all
 *    142 URLs.
 */

const FILE_DATES: Record<string, string> =
  (pageDates as { dates?: Record<string, string> }).dates || {};

/** Curated dates, used only when git history is unavailable. */
const CONTENT_UPDATED = '2026-11-26';
const SECTIONS_LATEST = new Set([
  'impressum',
  'legal-notice',
  'solutions/ev-battery-passport',
  'solutions/lmt-battery-passport',
  'solutions/storage-battery-passport',
  'solutions/software-license',
  'solutions/managed-data-hosting',
  'compliance/eu-battery-regulation-2023-1542',
]);
const LATEST_RELEASE = '2026-11-27';

const languages = ['', 'zh', 'de', 'fr', 'nl'];

// Subpaths that only exist in English and Chinese. Emitting de/fr/nl would
// publish URLs that return 404, so the loop skips them for these sections.
const EN_ZH_ONLY = new Set([
  'insights/battery-passport-access-layer-design',
  'insights/battery-qr-code-article-13-annex-vi',
]);

const subpaths = [
  '',
  'battery-passport',
  'pilot-program',
  'about',
  'contact',
  'pricing',
  'privacy',
  'terms',
  'security',
  'legal-notice',
  'impressum',
  'solutions/ev-battery-passport',
  'solutions/lmt-battery-passport',
  'solutions/storage-battery-passport',
  'solutions/software-license',
  'solutions/managed-data-hosting',
  'platform/carbon-footprint-engine',
  'platform/gs1-qr-serialization',
  'compliance/eu-battery-regulation-2023-1542',
  'compliance/eu-dpp-registry-guide',
  'compliance/data-requirements',
  'compliance/en-standards-guide',
  'portal-simulator',
  'downloads',
  'insights',
  'insights/eu-battery-carbon-footprint-classes-a-e',
  'insights/en-18220-en-18219-gs1-digital-link-standards',
  'insights/sovereign-data-vault-zkp-privacy-guide',
  'insights/battery-passport-access-layer-design',
  'insights/battery-qr-code-article-13-annex-vi',
];

const PREVIOUS_RELEASE = '2026-11-20';

const SECTIONS_UPDATED = new Set([
  '',
  'battery-passport',
  'pilot-program',
  'about',
  'contact',
  'pricing',
  'privacy',
  'security',
  'impressum',
  'portal-simulator',
  'insights',
  'insights/eu-battery-carbon-footprint-classes-a-e',
  'insights/en-18220-en-18219-gs1-digital-link-standards',
  'insights/sovereign-data-vault-zkp-privacy-guide',
  'compliance/eu-dpp-registry-guide',
  'compliance/eu-battery-regulation-2023-1542',
  'compliance/en-standards-guide',
  'compliance/data-requirements',
  'platform/carbon-footprint-engine',
  'platform/gs1-qr-serialization',
  'solutions/ev-battery-passport',
  'solutions/managed-data-hosting',
  'solutions/software-license',
  'solutions/storage-battery-passport',
]);

const SECTIONS_PREVIOUS = new Set(['downloads', 'legal-notice']);

/** Source files a URL is rendered from, most specific first. */
function sourcesFor(sub: string, lang: string): string[] {
  const prefix = lang ? `${lang}/` : '';
  const sources = sub
    ? [`src/pages/${prefix}${sub}.astro`, `src/pages/${prefix}${sub}/index.astro`]
    : [`src/pages/${prefix}index.astro`];

  // de/fr/nl insights articles are rendered by a dynamic route from shared data.
  if (lang && lang !== 'en' && lang !== 'zh' && sub.startsWith('insights/')) {
    sources.push(`src/pages/${lang}/insights/[slug].astro`, 'src/data/insights-locale.ts');
  }
  return sources;
}

// Content released on 2026-11-30 and 2026-12-03; kept for the no-git fallback.
const SECTIONS_NEW_DEC3 = new Set([
  'insights',
  'insights/battery-passport-access-layer-design',
  'insights/eu-battery-carbon-footprint-classes-a-e',
  'compliance/en-standards-guide',
  'compliance/data-requirements',
]);

function fallbackLastmod(sub: string, lang: string): string {
  if (SECTIONS_NEW_DEC3.has(sub)) return '2026-12-03';
  if (SECTIONS_LATEST.has(sub)) return LATEST_RELEASE;
  if (SECTIONS_UPDATED.has(sub)) return CONTENT_UPDATED;
  if (SECTIONS_PREVIOUS.has(sub)) return '2026-11-25';
  return PREVIOUS_RELEASE;
}

function lastmodFor(sub: string, lang: string): string {
  // The map only contains files that exist, so a missing candidate simply
  // misses; no filesystem probe is needed.
  const found = sourcesFor(sub, lang)
    .map((file) => FILE_DATES[file])
    .filter((d): d is string => Boolean(d))
    .sort();
  if (found.length > 0) return found[found.length - 1];
  return fallbackLastmod(sub, lang);
}

// Emit as a static asset so the Cloudflare adapter never bundles this route
// into the worker.
export const prerender = true;

export const GET: APIRoute = () => {
  const urls: string[] = [];
  const seen = new Set<string>();

  for (const lang of languages) {
    for (const sub of subpaths) {
      if (EN_ZH_ONLY.has(sub) && lang !== '' && lang !== 'zh') continue;
      const parts = [lang, sub].filter(Boolean);
      const path = parts.length > 0 ? `/${parts.join('/')}/` : '/';
      if (seen.has(path)) continue;
      seen.add(path);

      const loc = `https://eudppprovider.com${path}`;
      const priority = path === '/' ? '1.0' : sub === 'battery-passport' || sub === 'pilot-program' ? '0.9' : '0.8';
      // lang is '' for English; do not coerce to 'en' or the source path becomes
      // src/pages/en/... which does not exist and the date silently falls back.
      const lastmod = lastmodFor(sub, lang);

      urls.push(`  <url>
    <loc>${loc}</loc>
    <lastmod>${lastmod}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>${priority}</priority>
  </url>`);
    }
  }

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
${urls.join('\n')}
</urlset>`;

  return new Response(xml, {
    headers: {
      'Content-Type': 'application/xml; charset=utf-8',
    },
  });
};
