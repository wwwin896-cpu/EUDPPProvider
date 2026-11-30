import os, re, json, collections, statistics

DIST = "dist"
SITE = "https://eudppprovider.com"
LANGS = {"zh", "de", "fr", "nl"}

re_canon = re.compile(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"')
re_alt = re.compile(r'<link[^>]+rel="alternate"[^>]+hreflang="([^"]+)"[^>]*href="([^"]+)"')
re_alt2 = re.compile(r'<link[^>]+hreflang="([^"]+)"[^>]*rel="alternate"[^>]*href="([^"]+)"')
re_robots = re.compile(r'<meta[^>]+name="robots"[^>]+content="([^"]*)"')
re_ld = re.compile(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', re.S)
re_main = re.compile(r"<main[^>]*>(.*?)</main>", re.S)
re_href = re.compile(r'\bhref="([^"]+)"')
re_details = re.compile(r"<details\b", re.I)
re_tag = re.compile(r"<[^>]+>")


def path_of(fp):
    rel = os.path.relpath(fp, DIST).replace("\\", "/")
    return "/" + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)


def norm(u):
    p = u.replace(SITE, "")
    p = p.split("#")[0].split("?")[0]
    if not p.startswith("/"):
        p = "/" + p
    return p


def text_of(h):
    h = re.sub(r"<script.*?</script>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S | re.I)
    return re.sub(r"\s+", " ", re_tag.sub(" ", h)).strip()


def shingles(txt, k=5, cap=40000):
    t = re.sub(r"\s+", "", txt)[:cap]
    return {t[i:i + k] for i in range(0, max(0, len(t) - k), 4)}


pages, noindex, ld, bodies = {}, set(), {}, {}
canon, alts = {}, {}
inbound = collections.Counter()
broken = []
edges = 0

for root, _, fs in os.walk(DIST):
    for f in fs:
        if f.endswith(".html"):
            fp = os.path.join(root, f)
            pages[path_of(fp)] = open(fp, encoding="utf-8", errors="ignore").read()

for p, raw in pages.items():
    m = re_canon.search(raw)
    canon[p] = norm(m.group(1)) if m else ""
    rb = re_robots.search(raw)
    if rb and "noindex" in rb.group(1).lower():
        noindex.add(p)
    a = {}
    for lg, u in re_alt.findall(raw) + re_alt2.findall(raw):
        a[lg.lower()] = norm(u)
    alts[p] = a
    blocks = []
    for blk in re_ld.findall(raw):
        try:
            blocks.append(json.loads(blk))
        except Exception:
            pass
    ld[p] = blocks
    mm = re_main.search(raw)
    bodies[p] = text_of(mm.group(1) if mm else raw)
    for h in re_href.findall(raw):
        if not h.startswith("/") or h.startswith("//"):
            continue
        tgt = h.split("#")[0].split("?")[0]
        if not tgt.endswith("/") and "." not in tgt.split("/")[-1]:
            tgt += "/"
        edges += 1
        last = tgt.rstrip('/').split('/')[-1]
        if '.' in last:
            if os.path.exists(os.path.join(DIST, tgt.lstrip('/'))):
                continue
            broken.append((p, h))
            continue
        if tgt in pages:
            inbound[tgt] += 1
        elif tgt.strip("/") == "":
            inbound["/"] += 1
        else:
            broken.append((p, h))

# sitemap
sm_urls, sm_lastmod = [], {}
smfile = None
for cand in ("dist/sitemap-0.xml", "dist/sitemap.xml", "dist/sitemap-index.xml"):
    if os.path.exists(cand):
        if cand.endswith("0.xml") or cand.endswith("sitemap.xml"):
            smfile = cand
            break
if smfile:
    sm = open(smfile, encoding="utf-8").read()
    sm_urls = re.findall(r"<loc>(.*?)</loc>", sm)
    for blk in re.findall(r"<url>(.*?)</url>", sm, re.S):
        loc = re.search(r"<loc>(.*?)</loc>", blk)
        lm = re.search(r"<lastmod>(.*?)</lastmod>", blk)
        if loc:
            sm_lastmod[norm(loc.group(1))] = (lm.group(1)[:10] if lm else "")
sm_paths = {norm(u) for u in sm_urls}

# FAQ alignment
faq_bad = []
faq_total = 0
for p, blocks in ld.items():
    qn, has_faq = 0, False

    def walk(o):
        global qn, has_faq
        if isinstance(o, dict):
            ty = o.get("@type")
            tys = ty if isinstance(ty, list) else ([ty] if ty else [])
            if "FAQPage" in tys:
                has_faq = True
            if "Question" in tys:
                qn += 1
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for b in blocks:
        walk(b)
    if has_faq:
        faq_total += 1
        vis = len(re_details.findall(pages[p]))
        if vis and vis != qn:
            faq_bad.append((p, qn, vis))

# Article image / url asset resolution
img_missing = []
for p, blocks in ld.items():
    def walk(o):
        if isinstance(o, dict):
            ty = o.get("@type")
            tys = ty if isinstance(ty, list) else ([ty] if ty else [])
            if any(x in tys for x in ("Article", "TechArticle", "BlogPosting")):
                imgs = o.get("image")
                if isinstance(imgs, str):
                    imgs = [imgs]
                for iu in (imgs or []):
                    if isinstance(iu, str) and iu.startswith(SITE):
                        rel = iu.replace(SITE, "").split("?")[0].lstrip("/")
                        if not os.path.exists(os.path.join(DIST, rel)):
                            img_missing.append((p, iu))
                if not imgs:
                    img_missing.append((p, "NO_IMAGE"))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for b in blocks:
        walk(b)

# same-language near duplicates
def lang_of(p):
    seg = [s for s in p.strip("/").split("/") if s]
    return seg[0] if seg and seg[0] in LANGS else "en"


idx = collections.defaultdict(list)
for p in pages:
    if p in noindex or p.endswith("404.html"):
        continue
    idx[lang_of(p)].append(p)

dup = []
for lg, ps in idx.items():
    ps = sorted(ps)
    sh = {p: shingles(bodies[p]) for p in ps}
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            a, b = sh[ps[i]], sh[ps[j]]
            if not a or not b:
                continue
            inter = len(a & b)
            if inter / max(1, min(len(a), len(b))) > 0.85:
                dup.append((round(inter / max(1, len(a | b)), 2), ps[i], ps[j]))

# llms coverage
llms_paths = {}
for name in ("llms.txt", "llms-full.txt"):
    raw = open(os.path.join(DIST, name), encoding="utf-8").read()
    urls = re.findall(r"https://eudppprovider\.com[^\s)\]\"'>]*", raw)
    llms_paths[name] = {norm(u) for u in urls}

indexable = [p for p in pages if p not in noindex and not p.endswith("404.html")]
missing_short = sorted(p for p in indexable if p not in llms_paths["llms.txt"])
missing_full = sorted(p for p in indexable if p not in llms_paths["llms-full.txt"])

out = []
A = out.append
A("PAGES=%d INDEXABLE=%d NOINDEX=%d EDGES=%d BROKEN=%d"
  % (len(pages), len(indexable), len(noindex), edges, len(broken)))
for b in broken[:8]:
    A("  BROKEN %s -> %s" % b)
A("SITEMAP urls=%d missing_targets=%d noindex_listed=%d unlisted=%d"
  % (len(sm_paths), sum(1 for p in sm_paths if p not in pages),
     sum(1 for p in sm_paths if p in noindex), sum(1 for p in indexable if p not in sm_paths)))
A("  lastmod dist=%s" % json.dumps(dict(collections.Counter(sm_lastmod.values())), ensure_ascii=False))
hre_bad = [p for p, a in alts.items() if any(t not in pages for t in a.values())]
A("HREFLANG pages_with_alts=%d dangling=%d" % (sum(1 for a in alts.values() if a), len(hre_bad)))
for p in hre_bad[:5]:
    A("  DANGLING %s %s" % (p, {k: v for k, v in alts[p].items() if v not in pages}))
A("")
A("FAQ aligned: pages=%d mismatch=%d" % (faq_total, len(faq_bad)))
for x in faq_bad[:6]:
    A("  FAQ %s schema_q=%d visible_details=%d" % x)
A("")
A("ARTICLE image problems=%d" % len(img_missing))
for x in img_missing[:6]:
    A("  IMG %s %s" % x)
A("")
A("SAME-LANG near-duplicate pairs (containment>0.85): %d" % len(dup))
for d in sorted(dup, reverse=True)[:8]:
    A("  %.2f %s | %s" % d)
A("")
A("INBOUND top15:")
for u, c in inbound.most_common(15):
    A("  %5d %s" % (c, u))
keys = ["/", "/pricing/", "/contact/", "/downloads/", "/battery-passport/",
        "/portal-simulator/", "/insights/", "/compliance/data-requirements/",
        "/pilot-program/", "/about/", "/security/", "/terms/", "/privacy/"]
A("KEY page inbound: " + " | ".join("%s=%d" % (k, inbound[k]) for k in keys))
A("")
A("LLMS missing pages: llms.txt=%d llms-full=%d" % (len(missing_short), len(missing_full)))
A("  short sample: %s" % ", ".join(missing_short[:10]))
A("  full sample: %s" % ", ".join(missing_full[:10]))
A("CORPUS sizes: llms=%d llms-full=%d"
  % (len(open(os.path.join(DIST, "llms.txt"), encoding="utf-8").read()),
     len(open(os.path.join(DIST, "llms-full.txt"), encoding="utf-8").read())))
tok = ["2023/1542", "2024/1781", "2025/1561", "2026/1736", "2026/1778", "910/2014", "2024/1183",
       "EN 18220", "EN 18219", "2027-02-18", "2028-02-18", "2031-08-18"]
for name in ("llms.txt", "llms-full.txt"):
    raw = open(os.path.join(DIST, name), encoding="utf-8").read()
    A("  %s missing_tokens=%s" % (name, [t for t in tok if t not in raw] or "none"))

txt = "\n".join(out)
open("audit3_report.txt", "w", encoding="utf-8").write(txt)
print(txt)
