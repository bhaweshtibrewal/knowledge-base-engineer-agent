#!/usr/bin/env python3
"""Build or check a derived search index over a Markdown corpus. The index stores pointers, never the text.

Usage: build_index.py CORPUS --out index.json
       build_index.py CORPUS --check index.json
       build_index.py CORPUS --search "query" --index index.json
"""
import argparse
import collections
import fnmatch
import hashlib
import json
import pathlib
import re
import sys

DENY = ["*.env", ".env*", "*secret*", "*credential*", "*token*", "*.pem", "*.key", "*password*"]
STOP = set("the a an and or of to in on for is are be it this that with as by at from not no never".split())


def denied(rel):
    parts = rel.lower().split("/")
    return any(fnmatch.fnmatch(p, pat) for p in parts for pat in DENY)


def terms(text, n=12):
    words = [w for w in re.findall(r"[a-z][a-z0-9-]{2,}", text.lower()) if w not in STOP]
    return [w for w, _ in collections.Counter(words).most_common(n)]


def chunks(text):
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if re.match(r"#{1,3} ", line)] or [0]
    if starts[0] != 0:
        starts.insert(0, 0)
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(lines)
        body = "\n".join(lines[s:e])
        if body.strip():
            heading = lines[s].lstrip("# ").strip() if lines[s].startswith("#") else "(top)"
            yield heading, s + 1, e, body


def file_hash(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build(corpus):
    corpus = pathlib.Path(corpus)
    files, items, refused = {}, [], []
    for p in sorted(corpus.rglob("*.md")):
        rel = p.relative_to(corpus).as_posix()
        if denied(rel):
            refused.append(rel)
            continue
        files[rel] = file_hash(p)
        for heading, a, b, body in chunks(p.read_text(encoding="utf-8", errors="ignore")):
            items.append({"path": rel, "heading": heading, "lines": [a, b],
                          "sha": hashlib.sha256(body.encode()).hexdigest()[:16], "terms": terms(heading + " " + body)})
    return {"files": files, "chunks": items, "refused": refused}


def stale(corpus, index):
    now = build(corpus)["files"]
    old = index["files"]
    return sorted(set(now) ^ set(old) | {f for f in now if f in old and now[f] != old[f]})


def search(corpus, index, query, k=5):
    q = terms(query, 20)
    scored = []
    for c in index["chunks"]:
        score = sum(1 for t in q if t in c["terms"]) + sum(1 for t in q if t in c["heading"].lower())
        if score:
            scored.append((score, c))
    scored.sort(key=lambda x: -x[0])
    out = []
    for score, c in scored[:k]:
        lines = (pathlib.Path(corpus) / c["path"]).read_text(encoding="utf-8").splitlines()
        a, b = c["lines"]
        out.append({"path": c["path"], "lines": c["lines"], "score": score, "text": "\n".join(lines[a - 1:b])})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("corpus")
    ap.add_argument("--out")
    ap.add_argument("--check")
    ap.add_argument("--search")
    ap.add_argument("--index")
    a = ap.parse_args(argv)
    if a.out:
        idx = build(a.corpus)
        pathlib.Path(a.out).write_text(json.dumps(idx, indent=1), encoding="utf-8")
        print(f"{len(idx['files'])} files, {len(idx['chunks'])} chunks, {len(idx['refused'])} refused")
        return 0
    if a.check:
        bad = stale(a.corpus, json.loads(pathlib.Path(a.check).read_text(encoding="utf-8")))
        for f in bad:
            print(f"stale: {f}")
        print("index is fresh" if not bad else "rebuild the index")
        return 1 if bad else 0
    if a.search and a.index:
        for hit in search(a.corpus, json.loads(pathlib.Path(a.index).read_text(encoding="utf-8")), a.search):
            print(f"{hit['path']}:{hit['lines'][0]}-{hit['lines'][1]}  score {hit['score']}")
        return 0
    ap.error("use --out, --check or --search with --index")


if __name__ == "__main__":
    sys.exit(main())
