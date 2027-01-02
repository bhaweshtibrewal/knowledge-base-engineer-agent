#!/usr/bin/env python3
"""Build or check a derived search index over a Markdown corpus. The index stores pointers, never the text.

Usage: build_index.py CORPUS --out index.json
       build_index.py CORPUS --check index.json
       build_index.py CORPUS --search "query" --index index.json

It reads .md files. It skips and counts files whose name looks like a secret and links that are dead or lead out of the folder. It does not look for secrets inside a file,
and search matches words, not meaning. Exit codes: 0 fine, 1 the index is stale, 2 nothing was read or a file is missing.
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
WORD = re.compile(r"[^\W_](?:[^\W_]|-){2,}")  # three signs or more, in any language, also 2027
STOP = set("the a an and or of to in on for is are be it this that with as by at from not no never".split())


def denied(rel):
    parts = rel.lower().split("/")
    return any(fnmatch.fnmatch(p, pat) for p in parts for pat in DENY)


def terms(text, n=12):
    words = [w for w in WORD.findall(text.lower()) if w not in STOP]
    return [w for w, _ in collections.Counter(words).most_common(n)]


def chunks(text):
    lines = text.splitlines()
    starts, code = [], False
    for i, line in enumerate(lines):
        if re.match(r"\s*(```|~~~)", line):
            code = not code
        elif not code and re.match(r"#{1,3} ", line):  # a "# comment" inside a code block is not a heading
            starts.append(i)
    starts = starts or [0]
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
    files, items, refused, links = {}, [], [], []
    for p in sorted(corpus.rglob("*.md")):
        rel = p.relative_to(corpus).as_posix()
        if denied(rel):
            refused.append(rel)
            continue
        if not p.is_file() or corpus.resolve() not in p.resolve().parents:
            links.append(rel)
            continue
        files[rel] = file_hash(p)
        for heading, a, b, body in chunks(p.read_text(encoding="utf-8-sig", errors="ignore")):
            items.append({"path": rel, "heading": heading, "lines": [a, b],
                          "sha": hashlib.sha256(body.encode()).hexdigest()[:16], "terms": terms(heading + " " + body)})
    return {"files": files, "chunks": items, "refused": refused, "links": links}


def load(path):
    """An index file, or None when it is missing or something else."""
    try:
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get("chunks"), list) and isinstance(data.get("files"), dict) else None


def stale(corpus, index):
    now = build(corpus)["files"]
    old = index["files"]
    return sorted(set(now) ^ set(old) | {f for f in now if f in old and now[f] != old[f]})


def search(corpus, index, query, k=5):
    q = terms(query, 20)
    scored, texts = [], {}
    for c in index["chunks"]:
        if c["path"] not in texts:
            texts[c["path"]] = (pathlib.Path(corpus) / c["path"]).read_text(encoding="utf-8-sig", errors="ignore").splitlines()
        text = "\n".join(texts[c["path"]][c["lines"][0] - 1:c["lines"][1]])
        words = set(WORD.findall(text.lower()))  # all of them: the index names only the 12 most used
        score = sum(1 for t in q if t in words) + sum(1 for t in q if t in c["heading"].lower())
        if score:
            scored.append((score, c, text))
    scored.sort(key=lambda x: -x[0])
    return [{"path": c["path"], "lines": c["lines"], "score": score, "text": text} for score, c, text in scored[:k]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("corpus")
    ap.add_argument("--out")
    ap.add_argument("--check")
    ap.add_argument("--search")
    ap.add_argument("--index")
    a = ap.parse_args(argv)
    if not pathlib.Path(a.corpus).is_dir():
        print(f"build_index: no folder {a.corpus}. Nothing was written", file=sys.stderr)
        return 2
    if a.out:
        idx = build(a.corpus)
        if not idx["files"]:
            print(f"build_index: no .md file to index in {a.corpus} ({len(idx['refused'])} refused). Nothing was written", file=sys.stderr)
            return 2
        out = pathlib.Path(a.out)
        if out.exists() and out.stat().st_size and load(out) is None:
            print(f"build_index: {a.out} exists and is not an index. Nothing was written", file=sys.stderr)
            return 2
        out.write_text(json.dumps(idx, indent=1), encoding="utf-8")
        print(f"{len(idx['files'])} files, {len(idx['chunks'])} chunks, {len(idx['refused'])} refused"
              + (f", {len(idx['links'])} not read (a folder, a dead link or a link that leads out)" if idx["links"] else ""))
        return 0
    if not (a.check or (a.search and a.index)):
        ap.error("use --out, --check or --search with --index")
    index = load(a.check or a.index)
    if index is None:
        print(f"build_index: {a.check or a.index} is missing or is not an index. Build it with --out", file=sys.stderr)
        return 2
    bad = stale(a.corpus, index)
    if a.check:
        for f in bad:
            print(f"stale: {f}")
        print("index is fresh" if not bad else "rebuild the index")
        return 1 if bad else 0
    if bad:
        print(f"the index is stale ({', '.join(bad[:5])}{' and more' if len(bad) > 5 else ''}): rebuild it with --out, then search again", file=sys.stderr)
        return 1
    hits = search(a.corpus, index, a.search)
    for hit in hits:
        print(f"{hit['path']}:{hit['lines'][0]}-{hit['lines'][1]}  score {hit['score']}")
    if not hits:
        print(f"no match in {len(index['chunks'])} chunks of {len(index['files'])} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
