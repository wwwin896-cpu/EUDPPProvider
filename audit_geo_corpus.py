# -*- coding: utf-8 -*-
"""GEO corpus URL health + JSON-LD required-property audit."""
import os, re, json, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
UA = "Mozilla/5.0 (compatible; EUDPP-audit/1.0)"

# ---------- 1. URLs referenced inside the AI corpus ----------
corpus_urls = {}
for name in ("llms.txt", "llms-full.txt"):
    path = os.path.join(ROOT, "public", name)
    if not os.path.isfile(path):
        continue
    text = open(path, encoding="utf-8").read()
    for raw in re.findall(r"https?://[^\s\)\]<>,;\"']+", text):
        u = raw.rstrip(".,;:")
        corpus_urls.setdefault(u, set()).add(name)

def check(u):
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA}, method="GET")
        with urllib.request.urlopen(req, timeout=20) as r:
            return u, r.status
    except urllib.error.HTTPError as e:
        return u, e.code
    except Exception as e:
        return u, "ERR:%s" % type(e).__name__

results = []
with ThreadPoolExecutor(max_workers=8) as ex:
    for u, st in ex.map(check, sorted(corpus_urls)):
        results.append((u, st, sorted(corpus_urls[u])))

bad = [r for r in results if r[1] != 200]
print("corpus_urls=%d  ok=%d  bad=%d" % (len(results), len(results) - len(bad), len(bad)))
for u, st, files in bad:
    print("  [%s] %s  (%s)" % (st, u, ",".join(files)))

# ---------- 2. JSON-LD required properties ----------
REQ = {
    "Article": ["headline", "image", "datePublished", "dateModified", "author", "publisher", "mainEntityOfPage"],
    "FAQPage": ["mainEntity"],
    "BreadcrumbList": ["itemListElement"],
    "Organization": ["name", "url"],
    "SoftwareApplication": ["name", "applicationCategory", "offers"],
    "Service": ["name", "provider"],
}

missing = {}
types_seen = {}
pages = []
for root, _, files in os.walk(DIST):
    for f in files:
        if f.endswith(".html"):
            pages.append(os.path.join(root, f))

def walk_nodes(o, out):
    if isinstance(o, dict):
        t = o.get("@type")
        if isinstance(t, str):
            out.append((t, o))
        elif isinstance(t, list):
            for x in t:
                if isinstance(x, str):
                    out.append((x, o))
        for v in o.values():
            walk_nodes(v, out)
    elif isinstance(o, list):
        for v in o:
            walk_nodes(v, out)

for p in pages:
    html = open(p, encoding="utf-8", errors="ignore").read()
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            data = json.loads(block)
        except Exception:
            continue
        nodes = []
        walk_nodes(data, nodes)
        for t, node in nodes:
            if t in REQ:
                types_seen[t] = types_seen.get(t, 0) + 1
                for k in REQ[t]:
                    if k not in node or node[k] in (None, "", [], {}):
                        key = "%s.%s" % (t, k)
                        missing.setdefault(key, []).append(os.path.relpath(p, DIST))

print("\njsonld_nodes=" + ", ".join("%s:%d" % (k, v) for k, v in sorted(types_seen.items())))
if missing:
    print("missing_required_props:")
    for k, v in sorted(missing.items(), key=lambda x: -len(x[1])):
        print("  %s -> %d pages (e.g. %s)" % (k, len(v), v[0]))
else:
    print("missing_required_props: 0")
