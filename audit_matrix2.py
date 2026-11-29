import os, re, json, collections, statistics
from datetime import date

DIST = "dist"
SITE = "https://eudppprovider.com"

re_canon = re.compile(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"')
re_title = re.compile(r"<title>(.*?)</title>", re.S)
re_desc = re.compile(r'<meta[^>]+name="description"[^>]+content="([^"]*)"')
re_robots = re.compile(r'<meta[^>]+name="robots"[^>]+content="([^"]*)"')
re_h1 = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)
re_ld = re.compile(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', re.S)
re_main = re.compile(r"<main[^>]*>(.*?)</main>", re.S)
re_href = re.compile(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.S | re.I)
re_tag = re.compile(r"<[^>]+>")


def path_of(fp):
    rel = os.path.relpath(fp, DIST).replace("\\", "/")
    return "/" + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)


def text_of(html):
    html = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<style.*?</style>", " ", html, flags=re.S | re.I)
    return re.sub(r"\s+", " ", re_tag.sub(" ", html)).strip()


def shingles(txt, k=4, cap=60000):
    t = re.sub(r"\s+", "", txt)[:cap]
    return {t[i:i + k] for i in range(0, max(0, len(t) - k), 3)}


pages = {}
for root, _, fs in os.walk(DIST):
    for f in fs:
        if f.endswith(".html"):
            fp = os.path.join(root, f)
            pages[path_of(fp)] = open(fp, encoding="utf-8", errors="ignore").read()

meta = {}
bodies = {}
h1map = collections.defaultdict(list)
noindex = set()
ld_all = {}
article_dates = []
anchor_total = 0
anchor_generic = 0
generic_set = {"learn more", "read more", "more", "here", "click here", "details",
               "view", "see more", "→", "了解更多", "阅读更多", "详情", "查看", "更多"}
html_sizes = []

for p, raw in pages.items():
    html_sizes.append((len(raw.encode("utf-8")), p))
    m = re_canon.search(raw)
    canon = m.group(1) if m else ""
    rb = re_robots.search(raw)
    if rb and "noindex" in rb.group(1).lower():
        noindex.add(p)
    t = re_title.search(raw)
    d = re_desc.search(raw)
    meta[p] = {
        "title": re.sub(r"\s+", " ", t.group(1)).strip() if t else "",
        "desc": d.group(1).strip() if d else "",
        "canon": canon,
    }
    h = re_h1.search(raw)
    if h:
        ht = re.sub(r"\s+", " ", text_of(h.group(1))).strip().lower()
        if ht:
            h1map[ht].append(p)

    mm = re_main.search(raw)
    bodies[p] = text_of(mm.group(1) if mm else raw)

    blocks = []
    for blk in re_ld.findall(raw):
        try:
            blocks.append(json.loads(blk))
        except Exception:
            pass
    ld_all[p] = blocks

    def walk(o):
        if isinstance(o, dict):
            ty = o.get("@type")
            tys = ty if isinstance(ty, list) else ([ty] if ty else [])
            if any(x in tys for x in ("Article", "TechArticle", "BlogPosting", "NewsArticle")):
                article_dates.append((p, o.get("datePublished"), o.get("dateModified")))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for b in blocks:
        walk(b)

    for href, inner in re_href.findall(raw):
        if not href.startswith("/") or href.startswith("//"):
            continue
        anchor_total += 1
        at = re.sub(r"\s+", " ", text_of(inner)).strip().lower()
        if len(at) <= 2 or at in generic_set:
            anchor_generic += 1

# localized body duplication
def slug_of(p):
    seg = [s for s in p.strip("/").split("/") if s]
    langs = {"zh", "de", "fr", "nl"}
    if seg and seg[0] in langs:
        return "/".join(seg[1:])
    return "/".join(seg)


by_slug = collections.defaultdict(dict)
for p in pages:
    if p in noindex:
        continue
    seg = [s for s in p.strip("/").split("/") if s]
    lang = seg[0] if seg and seg[0] in {"zh", "de", "fr", "nl"} else "en"
    by_slug[slug_of(p)][lang] = p

dup_pairs = []
for slug, langs in by_slug.items():
    if "en" not in langs:
        continue
    en_s = shingles(bodies[langs["en"]])
    if not en_s:
        continue
    for lg, p in langs.items():
        if lg == "en":
            continue
        s = shingles(bodies[p])
        if not s:
            continue
        j = len(en_s & s) / max(1, len(en_s | s))
        if j > 0.70:
            dup_pairs.append((round(j, 2), lg, p))

# @id integrity
id_unresolved = collections.defaultdict(set)
id_pages = collections.defaultdict(set)
for p, blocks in ld_all.items():
    defined = set()
    refs = set()

    def walk(o):
        if isinstance(o, dict):
            if "@id" in o:
                (refs if len(o) == 1 else defined).add(o["@id"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for b in blocks:
        walk(b)
    missing = refs - defined
    for mid in missing:
        if mid.startswith(SITE):
            id_unresolved[p] |= {mid}

# date sanity
bad_order = []
missing_modified = []
for p, pub, mod in article_dates:
    if mod is None:
        missing_modified.append(p)
        continue
    try:
        dp = date.fromisoformat(str(pub)[:10]) if pub else None
        dm = date.fromisoformat(str(mod)[:10])
        if dp and dm < dp:
            bad_order.append((p, str(pub)[:10], str(mod)[:10]))
    except Exception:
        bad_order.append((p, str(pub)[:10], str(mod)[:10]))

# llms regulation coverage
tokens = ["2023/1542", "2024/1781", "2025/1561", "2026/1736", "2026/1778",
          "910/2014", "2024/1183", "EN 18220", "EN 18219", "2027-02-18", "2028-02-18"]
cov = {}
for name in ("llms.txt", "llms-full.txt"):
    raw = open(os.path.join(DIST, name), encoding="utf-8").read()
    cov[name] = {t: (t in raw) for t in tokens}

dup_h1 = {k: v for k, v in h1map.items() if len(v) > 1}
sizes = sorted(s[0] for s in html_sizes)

out = []
A = out.append
A("PAGES=%d NOINDEX=%d" % (len(pages), len(noindex)))
A("HTML bytes: median=%d p90=%d max=%d (%s)  over200KB=%d"
  % (statistics.median(sizes), sizes[int(len(sizes) * 0.9)], sizes[-1],
     max(html_sizes)[1], sum(1 for s in sizes if s > 200000)))
A("H1 duplicate groups=%d  pages involved=%d" % (len(dup_h1), sum(len(v) for v in dup_h1.values())))
for k, v in sorted(dup_h1.items(), key=lambda x: -len(x[1]))[:5]:
    A("  H1 '%s' x%d: %s" % (k[:50], len(v), ", ".join(v[:4])))
A("")
A("LOCALIZED BODY near-duplicate (jaccard>0.70, vs EN): %d pairs" % len(dup_pairs))
for j, lg, p in sorted(dup_pairs, reverse=True)[:12]:
    A("  %.2f %s" % (j, p))
A("")
A("LD @id unresolved refs: pages=%d  distinct=%d"
  % (len(id_unresolved), len({i for s in id_unresolved.values() for i in s})))
for p, ids in list(id_unresolved.items())[:6]:
    A("  %s -> %s" % (p, list(ids)[:2]))
A("")
A("ARTICLES=%d  missing dateModified=%d  modified<published=%d"
  % (len(article_dates), len(missing_modified), len(bad_order)))
for x in bad_order[:5]:
    A("  DATE %s pub=%s mod=%s" % x)
A("")
A("ANCHOR internal=%d generic_or_short=%d (%.1f%%)"
  % (anchor_total, anchor_generic, 100.0 * anchor_generic / max(1, anchor_total)))
A("")
for name, d in cov.items():
    miss = [k for k, v in d.items() if not v]
    A("CORPUS %s missing=%s" % (name, miss if miss else "none"))
A("")
A("META empty_desc=%d  title>60=%d  desc>160=%d"
  % (sum(1 for m in meta.values() if not m["desc"]),
     sum(1 for m in meta.values() if len(m["title"]) > 60),
     sum(1 for m in meta.values() if len(m["desc"]) > 160)))

txt = "\n".join(out)
open("audit2_report.txt", "w", encoding="utf-8").write(txt)
print(txt)
