import type { APIRoute } from 'astro';

/**
 * Date of the last meaningful content change to the site.
 * Bump this manually when page copy, structure, or data actually change.
 * Do NOT derive lastmod from the build timestamp: reporting a fresh lastmod on
 * every deploy (even when nothing changed) is a known signal-quality problem and
 * makes crawlers discount the field entirely.
 */
const CONTENT_UPDATED = '2026-11-26';

// Sections whose copy was revised after the 2026-11-26 release (metadata rewrite
// on the French solution pages and the German legal notice).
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
];

// Pages that already existed before the latest content release keep an earlier
// date so the sitemap does not claim that the entire site changed at once.
const PREVIOUS_RELEASE = '2026-11-20';

// Per-subpath content dates. Only list sections whose copy actually changed.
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

// Sections released on the previous content cycle.
const SECTIONS_PREVIOUS = new Set([
  'downloads',
  'legal-notice',
]);

// Only the Chinese variants of these two sections were rewritten on 2026-11-29
// (meta descriptions extended), so the bump must not spill onto other languages.
const SECTIONS_TODAY_ZH = new Set([
  'solutions/storage-battery-passport',
  'platform/gs1-qr-serialization',
]);
const TODAY_RELEASE = '2026-11-29';

// Published 2026-11-30: new architecture insight plus the hub cards that link
// to it. Only the EN and ZH variants changed, so the bump stays off de/fr/nl.
const SECTIONS_NEW = new Set([
  'insights',
  'insights/battery-passport-access-layer-design',
]);
const NEW_RELEASE = '2026-11-30';

// 2026-12-01: the standards guide gained the four further standards cited by
// Decision (EU) 2026/1736, read from the OJ text. EN only, so no spill.
const SECTIONS_DEC1 = new Set([
  'compliance/en-standards-guide',
]);
const DEC1_RELEASE = '2026-12-01';

// 2026-12-03: the Article 7 insight was corrected to separate the declaration
// dates from the performance-class dates. EN and ZH both carry the change.
const SECTIONS_DEC3 = new Set([
  'insights/eu-battery-carbon-footprint-classes-a-e',
]);
const DEC3_RELEASE = '2026-12-03';

const lastmodFor = (sub: string, lang: string) =>
  SECTIONS_DEC3.has(sub) ? DEC3_RELEASE
  : SECTIONS_DEC1.has(sub) && lang === 'en' ? DEC1_RELEASE
  : SECTIONS_NEW.has(sub) && (lang === 'en' || lang === 'zh') ? NEW_RELEASE
  : SECTIONS_TODAY_ZH.has(sub) && lang === 'zh' ? TODAY_RELEASE
  : SECTIONS_LATEST.has(sub) ? LATEST_RELEASE
  : SECTIONS_UPDATED.has(sub) ? CONTENT_UPDATED
  : SECTIONS_PREVIOUS.has(sub) ? '2026-11-25'
  : PREVIOUS_RELEASE;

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
      const lastmod = lastmodFor(sub, lang || 'en');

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
