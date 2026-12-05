import pageDates from '../data/page-dates.json';

/**
 * Single source of truth for "when did this page's content last change".
 *
 * Both the sitemap's <lastmod> and the Article JSON-LD's dateModified read from
 * here, so a URL can never publish two different freshness dates. The map itself
 * is produced before the build by scripts/page-dates.mjs from git history.
 */

type DateMap = Record<string, string>;

const DATES: DateMap = (pageDates as { dates?: DateMap }).dates ?? {};

const LANGS = new Set(['zh', 'de', 'fr', 'nl']);

/** Splits a pathname into the [lang, sub] pair the map is keyed by. */
export function splitPath(pathname: string): { lang: string; sub: string } {
  const clean = pathname.split('?')[0].split('#')[0].replace(/^\/+|\/+$/g, '');
  if (!clean) return { lang: '', sub: '' };
  const parts = clean.split('/');
  const head = parts[0];
  if (LANGS.has(head)) return { lang: head, sub: parts.slice(1).join('/') };
  return { lang: '', sub: clean };
}

/** Candidate source files that can render a given path, most specific first. */
export function candidateSources(sub: string, lang: string): string[] {
  const prefix = lang ? `${lang}/` : '';
  const sources = sub
    ? [`src/pages/${prefix}${sub}.astro`, `src/pages/${prefix}${sub}/index.astro`]
    : [`src/pages/${prefix}index.astro`];

  // de/fr/nl articles are one dynamic route reading shared locale data.
  if (lang && lang !== 'zh' && sub.startsWith('insights/')) {
    sources.push(`src/pages/${lang}/insights/[slug].astro`, 'src/data/insights-locale.ts');
  }
  return sources;
}

/** Newest content date across the path's candidate sources, or undefined. */
export function lastmodForPath(pathname: string): string | undefined {
  const { lang, sub } = splitPath(pathname);
  const found = candidateSources(sub, lang)
    .map((file) => DATES[file])
    .filter((d): d is string => Boolean(d))
    .sort();
  return found.length > 0 ? found[found.length - 1] : undefined;
}
