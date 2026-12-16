#!/usr/bin/env python3
"""Check that a cited source exists and is the source it is cited as, then read it.

    python3 sources.py check REF [REF ...] [--expect-title TITLE] [--json]
    python3 sources.py read REF [--grep PATTERN] [--context N] [--max-chars N]

REF is any of:
    an arXiv id or URL       2406.18109, arxiv.org/abs/2406.18109v2, cs/0101001
    a DOI or doi.org URL     10.1145/3669940.3707216
    a GitHub URL             a repo, issue, pull request or release tag
    any other URL            fetched as a web page
    anything else            treated as a paper title and matched on Semantic Scholar

`check` says, for each REF: found, not-found or unknown (the service could not answer), with the title, date and
the start of the abstract or body. With --expect-title it also says whether the source is the one that was cited:
an id that resolves to a different paper is the most common form of an invented citation. arXiv ids are looked up in
arXiv's API and, when it can't answer (it blocks for longer than the retries last), on the paper's normal page;
`source` says which one answered.

`read` prints the source's text: arXiv full text from its HTML version (the abstract and the PDF link when there is
none), a GitHub issue or pull request with its comments, a release's notes, a web page's text. With --grep it prints
only the paragraphs that match, so a long paper can be searched for the passage that decides the question.

Standard library only. Optional environment variables: GITHUB_TOKEN or GH_TOKEN (higher GitHub rate limits),
SEMANTIC_SCHOLAR_API_KEY, PRIOR_WORK_MAILTO (sent to Crossref for its polite pool; nothing is sent otherwise).

Checking ids against arXiv, Crossref and Semantic Scholar was suggested by verify_papers.py in ARIS
(github.com/wanshuiyin/Auto-claude-code-research-in-sleep); this is an independent implementation.
"""

from __future__ import annotations

import argparse
import html
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

UA = "prior-work-check/1.0 (python-urllib)"
TIMEOUT = 30
ATOM = "{http://www.w3.org/2005/Atom}"

ARXIV_NEW = re.compile(r"(?<![\d.])(\d{4}\.\d{4,5})(v\d+)?(?![\d])")
ARXIV_OLD = re.compile(r"\b([a-z\-]+(?:\.[A-Z]{2})?/\d{7})(v\d+)?\b")
DOI = re.compile(r"\b(10\.\d{4,9}/[^\s\"<>]+)", re.I)
GITHUB = re.compile(r"github\.com/([\w.\-]+)/([\w.\-]+?)(?:\.git)?(?:/(issues|pull|releases/tag|discussions)/([^/?#\s]+))?/?(?:[?#].*)?$")


# ── HTTP ─────────────────────────────────────────────────────────────────────

def get(url: str, headers: dict[str, str] | None = None, attempts: int = 3) -> tuple[int, str]:
    """Return (status, body). Status 0 means no answer (network error or timeout). Retries 429 and 5xx."""
    h = {"User-Agent": UA, **(headers or {})}
    status, body = 0, ""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=TIMEOUT) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            status, body = e.code, e.read().decode("utf-8", "replace") if e.fp else ""
            if status != 429 and status < 500:
                return status, body
        except (OSError, http.client.HTTPException) as e:  # no answer, or cut off partway
            status, body = 0, str(e)
        if attempt < attempts - 1:
            time.sleep(2 * (attempt + 1))
    return status, body


def github_headers() -> dict[str, str]:
    h = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


# ── Text helpers ─────────────────────────────────────────────────────────────

class _Text(HTMLParser):
    """HTML to plain text: drops scripts, styles and page furniture, breaks lines at block elements."""
    SKIP = {"script", "style", "nav", "header", "footer", "noscript", "svg", "math", "button", "form"}
    BLOCK = {"p", "div", "section", "article", "li", "tr", "br", "h1", "h2", "h3", "h4", "h5", "h6",
             "figcaption", "caption", "blockquote", "pre", "table", "dd", "dt"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip = 0
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag == "title":
            self._in_title = True
        if tag in self.BLOCK:
            self.out.append("\n")
        if tag in ("h1", "h2", "h3", "h4"):
            self.out.append("\n## ")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        if tag == "title":
            self._in_title = False
        if tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif not self.skip:
            self.out.append(data)


def html_to_text(page: str) -> tuple[str, str]:
    p = _Text()
    p.feed(page)
    text = "".join(p.out)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return p.title.strip(), text.strip()


def norm_title(t: str) -> list[str]:
    return re.sub(r"[^a-z0-9 ]", " ", t.lower()).split()


def title_overlap(a: str, b: str) -> float:
    wa, wb = set(norm_title(a)), set(norm_title(b))
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / max(len(wa), len(wb))


def short(s: str | None, n: int = 400) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


# ── Reference parsing ────────────────────────────────────────────────────────

def classify(ref: str) -> tuple[str, str]:
    """Return (kind, key): arxiv, doi, github, url or title."""
    r = ref.strip()
    if "arxiv.org" in r or not re.match(r"^[a-z]+://", r, re.I):
        m = ARXIV_NEW.search(r) if ("arxiv.org" in r or re.fullmatch(r"(arxiv:)?\d{4}\.\d{4,5}(v\d+)?", r, re.I)) else None
        if m:
            return "arxiv", m.group(1) + (m.group(2) or "")
        m = ARXIV_OLD.search(r) if ("arxiv.org" in r or re.fullmatch(r"(arxiv:)?[a-z\-]+(\.[A-Z]{2})?/\d{7}(v\d+)?", r, re.I)) else None
        if m:
            return "arxiv", m.group(1) + (m.group(2) or "")
    if r.lower().startswith(("10.", "doi:", "https://doi.org/", "http://doi.org/", "doi.org/", "http://dx.doi.org/", "https://dx.doi.org/")):
        m = DOI.search(r)
        if m:
            return "doi", m.group(1).rstrip(".,;)")
    if "github.com/" in r:
        return "github", r
    if re.match(r"^https?://", r, re.I):
        return "url", r
    return "title", r


# ── Sources ──────────────────────────────────────────────────────────────────

class _Meta(HTMLParser):
    """The citation_* <meta> tags of a page, as {name: [contents]}."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: dict[str, list[str]] = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("name") or "").startswith("citation_"):
            self.tags.setdefault(a["name"], []).append((a.get("content") or "").strip())


_arxiv_api_error = ""  # set once the API fails: its blocks outlast our retries, so later lookups skip it


def arxiv_meta(aid: str) -> dict:
    """Metadata from arXiv's API, or from the paper's normal page when the API can't answer; `source` says which."""
    global _arxiv_api_error
    base = re.sub(r"v\d+$", "", aid)
    if not _arxiv_api_error:
        out = _arxiv_api(base)
        if out["status"] != "unknown":
            return {**out, "source": "arXiv API"}
        _arxiv_api_error = out["error"]
    out = _arxiv_page(base)
    if out["status"] == "unknown":
        return {"status": "unknown", "error": f"{_arxiv_api_error}; {out['error']}"}
    return {**out, "source": f"arXiv paper page ({_arxiv_api_error})"}


def _arxiv_page(base: str) -> dict:
    url = f"https://arxiv.org/abs/{base}"
    st, body = get(url)
    if st == 404:
        return {"status": "not-found", "url": url}
    if st != 200:
        return {"status": "unknown", "error": f"arXiv paper page answered {st or 'nothing'}"}
    p = _Meta()
    p.feed(body)

    def first(name: str) -> str:
        return (p.tags.get(name) or [""])[0]

    # A block or error page can also answer 200: accept only a page that names this paper.
    if first("citation_arxiv_id") != base or not first("citation_title"):
        return {"status": "unknown", "error": "arXiv paper page had no metadata for this id"}
    authors = [" ".join(reversed(a.split(", ", 1))) for a in p.tags.get("citation_author", [])]
    return {
        "status": "found",
        "title": short(first("citation_title"), 300),
        "date": first("citation_date").replace("/", "-"),
        "updated": first("citation_online_date").replace("/", "-"),
        "authors": authors[:3] + (["et al."] if len(authors) > 3 else []),
        "abstract": first("citation_abstract"),
        "url": url,
    }


def _arxiv_api(base: str) -> dict:
    st, body = get(f"https://export.arxiv.org/api/query?id_list={urllib.parse.quote(base)}&max_results=1")
    if st != 200:
        return {"status": "unknown", "error": f"arXiv API answered {st or 'nothing'}"}
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        return {"status": "unknown", "error": "arXiv API returned unreadable XML"}
    for e in root.findall(f"{ATOM}entry"):
        eid = (e.findtext(f"{ATOM}id") or "").strip()
        # Anchored match: 2501.1234 must not match the entry of 2501.12345.
        if re.search(rf"/abs/{re.escape(base)}(v\d+)?$", eid):
            authors = [a.findtext(f"{ATOM}name") for a in e.findall(f"{ATOM}author")]
            return {
                "status": "found",
                "title": short(e.findtext(f"{ATOM}title"), 300),
                "date": (e.findtext(f"{ATOM}published") or "")[:10],
                "updated": (e.findtext(f"{ATOM}updated") or "")[:10],
                "authors": authors[:3] + (["et al."] if len(authors) > 3 else []),
                "abstract": (e.findtext(f"{ATOM}summary") or "").strip(),
                "url": f"https://arxiv.org/abs/{base}",
            }
    return {"status": "not-found", "url": f"https://arxiv.org/abs/{base}"}


def doi_meta(doi: str) -> dict:
    m = re.fullmatch(r"10\.48550/arxiv\.(.+)", doi, re.I)
    if m:  # arXiv's own DOIs are registered with DataCite, not Crossref
        return arxiv_meta(m.group(1))
    mailto = os.environ.get("PRIOR_WORK_MAILTO", "").strip()
    q = f"?mailto={urllib.parse.quote(mailto)}" if mailto else ""
    st, body = get(f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='/')}{q}")
    if st == 404:
        # Not in Crossref: it may still be registered elsewhere (DataCite, mEDRA). Ask the DOI resolver itself.
        hst, hbody = get(f"https://doi.org/api/handles/{urllib.parse.quote(doi, safe='/')}")
        if hst == 200 and '"responseCode":1' in hbody.replace(" ", ""):
            return {"status": "found", "note": "registered DOI, but no Crossref metadata: open it with `read`",
                    "url": f"https://doi.org/{doi}"}
        if hst == 404:
            return {"status": "not-found", "url": f"https://doi.org/{doi}"}
        return {"status": "unknown", "error": f"not in Crossref; DOI resolver answered {hst or 'nothing'}"}
    if st != 200:
        return {"status": "unknown", "error": f"Crossref answered {st or 'nothing'}"}
    m = json.loads(body).get("message", {})
    parts = (m.get("issued") or {}).get("date-parts") or [[]]
    authors = [" ".join(filter(None, [a.get("given"), a.get("family")])) for a in m.get("author", [])]
    return {
        "status": "found",
        "title": short(" ".join(m.get("title") or []), 300),
        "date": "-".join(str(x) for x in parts[0]),
        "venue": " ".join(m.get("container-title") or []),
        "authors": authors[:3] + (["et al."] if len(authors) > 3 else []),
        "abstract": html_to_text(m.get("abstract", ""))[1] if m.get("abstract") else "",
        "url": f"https://doi.org/{doi}",
    }


def title_meta(title: str) -> dict:
    """Match a title on Semantic Scholar; when it can't answer or finds nothing close, try arXiv's title search."""
    s2 = _title_s2(title)
    if s2["status"] == "found":
        return s2
    ax = _title_arxiv(title)
    if ax["status"] == "found":
        return ax
    if s2["status"] == "unknown" and ax["status"] == "unknown":
        return {"status": "unknown", "error": f"{s2.get('error')}; {ax.get('error')}"}
    return {"status": "not-found", "note": "; ".join(filter(None, [s2.get("note") or s2.get("error"),
                                                                    ax.get("note") or ax.get("error")]))}


def _title_arxiv(title: str) -> dict:
    words = " ".join(norm_title(title)[:20])
    if not words:
        return {"status": "not-found", "note": "empty title"}
    q = urllib.parse.quote(f'ti:"{words}"')
    st, body = get(f"https://export.arxiv.org/api/query?search_query={q}&max_results=5")
    if st != 200:
        return {"status": "unknown", "error": f"arXiv search answered {st or 'nothing'}"}
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        return {"status": "unknown", "error": "arXiv search returned unreadable XML"}
    best, best_ov = None, 0.0
    for e in root.findall(f"{ATOM}entry"):
        ov = title_overlap(title, e.findtext(f"{ATOM}title") or "")
        if ov > best_ov:
            best, best_ov = e, ov
    if best is None or best_ov < 0.6:
        return {"status": "not-found", "note": "no arXiv paper with a close title"}
    aid = re.sub(r"v\d+$", "", (best.findtext(f"{ATOM}id") or "").rsplit("/abs/", 1)[-1])
    out = arxiv_meta(aid)
    out["arxiv"] = aid
    return out


def _title_s2(title: str) -> dict:
    h = {}
    key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    if key:
        h["x-api-key"] = key
    fields = "title,year,publicationDate,venue,authors,abstract,externalIds,url"
    st, body = get(f"https://api.semanticscholar.org/graph/v1/paper/search/match?query={urllib.parse.quote(title[:300])}&fields={fields}", h)
    if st == 404:
        return {"status": "not-found", "note": "no Semantic Scholar paper matches this title"}
    if st != 200:
        return {"status": "unknown", "error": f"Semantic Scholar answered {st or 'nothing'}"}
    data = (json.loads(body).get("data") or [{}])[0]
    ext = data.get("externalIds") or {}
    authors = [a.get("name") for a in data.get("authors") or []]
    out = {
        "status": "found",
        "title": data.get("title", ""),
        "date": data.get("publicationDate") or str(data.get("year") or ""),
        "venue": data.get("venue", ""),
        "authors": authors[:3] + (["et al."] if len(authors) > 3 else []),
        "abstract": data.get("abstract") or "",
        "arxiv": ext.get("ArXiv", ""),
        "doi": ext.get("DOI", ""),
        "url": f"https://arxiv.org/abs/{ext['ArXiv']}" if ext.get("ArXiv") else data.get("url", ""),
    }
    ov = title_overlap(title, out["title"])
    if ov < 0.6:
        out["status"] = "not-found"
        out["note"] = f"closest Semantic Scholar title differs (overlap {ov:.2f}): {out['title']}"
    return out


def github_meta(url: str) -> dict:
    m = GITHUB.search(url)
    if not m:
        return {"status": "unknown", "error": "not a GitHub repo, issue, pull request or release URL"}
    owner, repo, kind, num = m.groups()
    api = f"https://api.github.com/repos/{owner}/{repo}"
    if kind in ("issues", "pull"):
        st, body = get(f"{api}/issues/{num}", github_headers())
    elif kind == "releases/tag":
        st, body = get(f"{api}/releases/tags/{urllib.parse.quote(num)}", github_headers())
    elif kind == "discussions":
        return {"status": "unknown", "note": "discussions are not in the REST API; open the page with `read`", "url": url}
    else:
        st, body = get(api, github_headers())
    if st == 404:
        return {"status": "not-found", "url": url}
    if st != 200:
        hint = " (rate limited: set GITHUB_TOKEN)" if st in (403, 429) else ""
        return {"status": "unknown", "error": f"GitHub answered {st or 'nothing'}{hint}"}
    d = json.loads(body)
    if kind in ("issues", "pull"):
        return {
            "status": "found",
            "title": d.get("title", ""),
            "kind": "pull request" if d.get("pull_request") else "issue",
            "state": d.get("state", "") + (" (merged)" if (d.get("pull_request") or {}).get("merged_at") else ""),
            "date": (d.get("created_at") or "")[:10],
            "updated": (d.get("updated_at") or "")[:10],
            "comments": d.get("comments", 0),
            "abstract": d.get("body") or "",
            "url": d.get("html_url", url),
        }
    if kind == "releases/tag":
        return {"status": "found", "title": d.get("name") or d.get("tag_name", ""), "kind": "release",
                "date": (d.get("published_at") or "")[:10], "abstract": d.get("body") or "", "url": d.get("html_url", url)}
    return {
        "status": "found",
        "title": d.get("full_name", ""),
        "kind": "repository" + (" (archived)" if d.get("archived") else ""),
        "date": (d.get("created_at") or "")[:10],
        "updated": (d.get("pushed_at") or "")[:10],
        "stars": d.get("stargazers_count"),
        "abstract": d.get("description") or "",
        "url": d.get("html_url", url),
    }


def url_meta(url: str) -> dict:
    st, body = get(url, attempts=2)
    if st in (404, 410):
        return {"status": "not-found", "url": url}
    if st != 200:
        return {"status": "unknown", "error": f"the site answered {st or 'nothing'}", "url": url}
    title, text = html_to_text(body)
    return {"status": "found", "title": short(title, 300), "abstract": text, "url": url}


def meta(ref: str) -> dict:
    kind, key = classify(ref)
    fn = {"arxiv": arxiv_meta, "doi": doi_meta, "title": title_meta, "github": github_meta, "url": url_meta}[kind]
    out = fn(key)
    out = {"ref": ref, "type": kind, **out}
    return out


# ── read ─────────────────────────────────────────────────────────────────────

def read_text(ref: str) -> tuple[str, str]:
    """Return (header, text) for the source's full text, or as much of it as can be had."""
    kind, key = classify(ref)
    if kind == "arxiv":
        m = arxiv_meta(key)
        if m["status"] != "found":
            raise SystemExit(f"{ref}: {m['status']} {m.get('error', '')}".strip())
        st, page = get(f"https://arxiv.org/html/{key}", attempts=2)
        head = f"{m['title']} ({m['date']}) {m['url']}"
        if st == 200 and "ltx_document" in page:
            return head + "  [full text, arXiv HTML]", html_to_text(page)[1]
        why = ("no HTML version" if st in (200, 404) else
               f"the HTML version could not be fetched just now ({f'HTTP {st}' if st else 'no answer'}), so try again")
        return (head + f"  [abstract only: {why}; full text at https://arxiv.org/pdf/{key}]",
                m["abstract"])
    if kind == "github":
        m = GITHUB.search(key)
        if m and m.group(3) in ("issues", "pull"):
            owner, repo, _, num = m.groups()
            meta_ = github_meta(key)
            if meta_["status"] != "found":
                raise SystemExit(f"{ref}: {meta_['status']} {meta_.get('error', '')}".strip())
            parts = [meta_["abstract"]]
            page = 1
            while True:
                st, body = get(f"https://api.github.com/repos/{owner}/{repo}/issues/{num}/comments?per_page=100&page={page}",
                               github_headers())
                if st != 200:
                    parts.append(f"[comments not read: GitHub answered {st or 'nothing'}]")
                    break
                batch = json.loads(body)
                for c in batch:
                    parts.append(f"--- {c.get('user', {}).get('login', '?')} {(c.get('created_at') or '')[:10]}\n{c.get('body') or ''}")
                if len(batch) < 100:
                    break
                page += 1
            head = f"{meta_['title']} [{meta_['kind']}, {meta_['state']}, opened {meta_['date']}] {meta_['url']}"
            return head, "\n\n".join(parts)
        if m and not m.group(3):
            owner, repo = m.group(1), m.group(2)
            st, body = get(f"https://api.github.com/repos/{owner}/{repo}/readme",
                           {**github_headers(), "Accept": "application/vnd.github.raw"})
            if st == 200:
                return f"{owner}/{repo} README", body
        meta_ = github_meta(key)
        if meta_["status"] == "found" and meta_.get("kind") == "release":
            return f"{meta_['title']} [release {meta_['date']}] {meta_['url']}", meta_["abstract"]
        kind = "url"
    if kind == "doi":
        m = doi_meta(key)
        if m["status"] != "found":
            raise SystemExit(f"{ref}: {m['status']} {m.get('error', '')}".strip())
        st, page = get(m["url"], attempts=2)
        if st == 200:
            t = html_to_text(page)[1]
            if len(t) > 2000:
                return f"{m['title']} ({m['date']}) {m['url']}  [publisher page; may be abstract only]", t
        return f"{m['title']} ({m['date']}) {m['url']}  [abstract only]", m["abstract"]
    if kind == "title":
        m = title_meta(key)
        if m["status"] != "found":
            raise SystemExit(f"{ref}: {m['status']} {m.get('note') or m.get('error', '')}".strip())
        if m.get("arxiv"):
            return read_text(m["arxiv"])
        return f"{m['title']} ({m['date']}) {m['url']}  [abstract only]", m["abstract"]
    st, page = get(key, attempts=2)
    if st != 200:
        raise SystemExit(f"{ref}: the site answered {st or 'nothing'}")
    title, text = html_to_text(page)
    return f"{title} {key}", text


def grep_paragraphs(text: str, pattern: str, context: int) -> str:
    paras = [p for p in re.split(r"\n\s*\n|\n(?=## )", text) if p.strip()]
    rx = re.compile(pattern, re.I)
    hits = [i for i, p in enumerate(paras) if rx.search(p)]
    if not hits:
        return f"[no paragraph matches /{pattern}/ in {len(paras)} paragraphs]"
    keep: list[int] = []
    for i in hits:
        for j in range(max(0, i - context), min(len(paras), i + context + 1)):
            if j not in keep:
                keep.append(j)
    out, last = [], None
    for j in sorted(keep):
        if last is not None and j != last + 1:
            out.append("[…]")
        out.append(paras[j].strip())
        last = j
    return f"[{len(hits)} matching paragraphs of {len(paras)}]\n\n" + "\n\n".join(out)


# ── CLI ──────────────────────────────────────────────────────────────────────

def cmd_check(a: argparse.Namespace) -> int:
    results = []
    for ref in a.refs:
        r = meta(ref)
        if a.expect_title and r.get("status") == "found":
            ov = title_overlap(a.expect_title, r.get("title", ""))
            r["title_match"] = ov >= 0.6
            r["title_overlap"] = round(ov, 2)
        results.append(r)
        if r["type"] == "title":
            time.sleep(1.1)  # Semantic Scholar's anonymous rate limit is about 1 request a second
    if a.json:
        print(json.dumps(results, indent=1, ensure_ascii=False))
    else:
        for r in results:
            flag = r["status"].upper()
            if r.get("title_match") is False:
                flag = "MISMATCH"
            print(f"{flag:10} {r['ref']}")
            if r.get("title_match") is False:
                print(f"           cited as: {a.expect_title}\n           resolves to a different source:")
            for k in ("title", "kind", "state", "date", "updated", "venue", "authors", "stars", "url", "source", "note", "error"):
                v = r.get(k)
                if v not in (None, "", []):
                    print(f"           {k:8} {', '.join(v) if isinstance(v, list) else v}")
            if r.get("abstract"):
                print(f"           {'start':8} {short(r['abstract'])}")
            print()
    bad = [r for r in results if r["status"] != "found" or r.get("title_match") is False]
    return 1 if bad else 0


def cmd_read(a: argparse.Namespace) -> int:
    head, text = read_text(a.ref)
    body = grep_paragraphs(text, a.grep, a.context) if a.grep else text
    if a.max_chars and len(body) > a.max_chars:
        body = body[: a.max_chars] + f"\n[… {len(body) - a.max_chars} more characters; use --grep or --max-chars]"
    print(head)
    print("=" * min(len(head), 100))
    print(body)
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="does each source exist, and is it the one cited?")
    c.add_argument("refs", nargs="+")
    c.add_argument("--expect-title", help="the title the source is cited as; flags an id that resolves elsewhere")
    c.add_argument("--json", action="store_true")
    c.set_defaults(fn=cmd_check)
    r = sub.add_parser("read", help="print a source's full text, or the paragraphs matching --grep")
    r.add_argument("ref")
    r.add_argument("--grep", help="regular expression (case-insensitive); print only matching paragraphs")
    r.add_argument("--context", type=int, default=1, help="paragraphs of context around each match (default 1)")
    r.add_argument("--max-chars", type=int, default=60000, help="cut the output after this many characters (0: no limit)")
    r.set_defaults(fn=cmd_read)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
