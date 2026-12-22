"""Metadata for search engines and link previews.

Every page gets a description taken from its first paragraph, unless its front
matter sets one, plus Open Graph tags. The home page takes its <title> from
`seo_title`. Pages called "Overview" take the name of their section, and reference
pages say so in theirs, because they share names with the guides.
"""

import html
import json
import re
from pathlib import Path

import yaml

LIMIT = 155
IMAGE = "assets/social.png"
AUTHOR = "https://antoniopaya22.github.io/"


def _authors(config):
    """Everyone listed in CITATION.cff, so that co-authors get their credit."""
    citation = Path(config["config_file_path"]).parent / "CITATION.cff"
    people = (
        yaml.safe_load(citation.read_text(encoding="utf-8")).get("authors", [])
        if citation.exists()
        else []
    )
    if not people:
        people = [{"given-names": "Antonio", "family-names": "Payá González"}]
    result = []
    for person in people:
        entry = {
            "@type": "Person",
            "name": f"{person.get('given-names', '')} {person.get('family-names', '')}".strip(),
        }
        if person.get("family-names", "").startswith("Payá"):
            entry.update({"@id": AUTHOR + "#person", "url": AUTHOR})
        elif person.get("orcid"):
            entry["sameAs"] = person["orcid"]
        result.append(entry)
    return result


def _plain(fragment):
    fragment = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", fragment, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", "", fragment))
    return re.sub(r"\s+", " ", text.replace("¶", "")).strip()


def _summary(content):
    """The first paragraph that reads like a sentence, cut at a word."""
    for match in re.finditer(r"<p\b[^>]*>(.*?)</p>", content, flags=re.S):
        text = _plain(match.group(1))
        if text.endswith(":"):  # introduces a list or a block: keep what comes before
            text = text[: text.rfind(". ") + 1]
        if len(text) < 50:
            continue
        if len(text) <= LIMIT:
            return text
        sentence = text[: LIMIT + 1].rfind(". ")
        if sentence >= 70:
            return text[: sentence + 1]
        return text[:LIMIT].rsplit(" ", 1)[0].rstrip(" ,;:(") + "…"
    return None


def _spanish(page, config):
    return (page.canonical_url or "").startswith(config["site_url"].rstrip("/") + "/es/")


def on_page_content(content, page, config, files):
    if _spanish(page, config) and page.meta.get("description_es"):
        page.meta["description"] = page.meta["description_es"]
    if not page.meta.get("description"):
        summary = _summary(content)
        if summary:
            page.meta["description"] = summary
    return content


def on_post_page(output, page, config):
    site = config["site_name"]
    base = config["site_url"].rstrip("/") + "/"
    url = page.canonical_url or base
    home = page.meta.get("template") == "home.html"
    found = re.search(r"<title>(.*?)</title>", output, flags=re.S)
    title = html.unescape(found.group(1)) if found else site
    # a home page without its own translation keeps both languages in one file
    suffix = "_es" if _spanish(page, config) else ""
    seo_title = page.meta.get("seo_title" + suffix) or page.meta.get("seo_title")
    if seo_title:
        title = seo_title
    elif page.title == "Overview" and page.parent:
        title = f"{page.parent.title} - {site}"
    elif "/reference/" in url and page.title and "API" not in page.title:
        title = f"{page.title} ({'referencia' if suffix else 'reference'}) - {site}"
    elif title == f"{site} - {site}":
        title = site
    output = re.sub(
        r"<title>.*?</title>",
        lambda _: f"<title>{html.escape(title, quote=False)}</title>",
        output,
        count=1,
        flags=re.S,
    )

    description = page.meta.get("description") or config["site_description"]
    # hreflang only counts when the address is complete
    host = re.match(r"https?://[^/]+", base).group(0)
    output = re.sub(
        r'(<link rel="alternate" href=")(/[^"]*)(" hreflang=)',
        lambda m: m.group(1) + host + m.group(2) + m.group(3),
        output,
    )

    tags = {
        "og:type": "website" if home else "article",
        "og:site_name": site,
        "og:title": title,
        "og:description": description,
        "og:url": url,
        "og:image": base + IMAGE,
        "twitter:card": "summary_large_image",
    }
    head = ""
    for key, value in tags.items():
        attribute = "name" if key.startswith("twitter") else "property"
        head += f'<meta {attribute}="{key}" content="{html.escape(value)}">\n'
    if home:
        code = {
            "@context": "https://schema.org",
            "@type": "SoftwareSourceCode",
            "name": site,
            "description": description,
            "url": url,
            "codeRepository": config["repo_url"],
            "author": _authors(config),
        }
        head += (
            f'<script type="application/ld+json">{json.dumps(code, ensure_ascii=False)}</script>\n'
        )
    return output.replace("</head>", head + "</head>", 1)
