#!/usr/bin/env python3
"""Builds boreale.dev into <out-dir> (site/README.md).

    python3 tools/build_site.py <out-dir>

site/template.html is the page around site/home.html (the home page),
site/legal.html (legal/: privacy and legal notice) or site/lost.html
(404.html): each has its title, under the sky the template opens, then its
<main>. Each {{key}} is the key's text in the language's catalog,
site/i18n/<language>.json. The consoles' fifteen languages (LANGUAGES):
English at the root, each other one in its folder (fr/, fr-ca/, de/ ... zh-hant/).

The look is boreale-site's landscape (its docs/design.md): its sky, header,
footer and pieces; tools/village.py draws the home page's own place, a village
with a building for each project.

site/support.html is support/: how to donate (GitHub Sponsors, Ko-fi) and
the hardware the donations buy to test on, as site/data/support.json says
(tools/support.py: the Ko-fi goal's progress and each device's state).

site/how.html is how/: how the projects are made (who decides, reviews and
signs, what AI coding assistants write), where every Boréale site's footer
links (boreale-site's Site.footer()).

site/brand.html is brand/: the shared look (the mark, the colours, the type) and the
kit's marks and tokens to download (branding/ is their source).

site/forks.html is forks/: the libraries under the apps, each a fork of someone
else's (FORKS): what it does, what the fork changes, who wrote it.

site/takedown.html is takedown/: removal and copyright (DMCA) requests for
every Boréale site and repository, asked on the form of
.github/ISSUE_TEMPLATE/takedown.yml.

site/insights.html is insights/: a pointer to Atlas's own site
(https://atlas.boreale.dev/, ATLAS), where PlayInsights' data now lives,
kept so that its old links still lead somewhere.

The projects' releases come from GitHub's API at each build: the latest
version beside each name, all of them on news/ and in feed.atom.
GITHUB_TOKEN, when set, lifts the API's rate limit; SITE_OFFLINE=1 builds
without them (no version, no releases then).
SITE_STRICT=1 fails the build when they cannot be read, rather than publish
a site without them (main's workflow: the site already served stays).
SITE_URL is the site's address (https://boreale.dev/ by default).
works-with.json is boreale-site's list of what works with Boréale's apps,
published at the site's root as it is (the apps read it there).
build.sha256 is a hash of everything built, for the workflow to tell whether
a scheduled build has anything new to publish.
"""
import html
import json
import os
import re
import shutil
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
# What Boréale's sites share (library/boreale-site, a submodule): the
# languages, the header's menus, the links out and their UTM tags, the
# common texts and assets.
sys.path.insert(0, str(ROOT / "library" / "boreale-site"))
import boreale_site as boreale  # noqa: E402
import support  # noqa: E402
import village  # noqa: E402
from boreale_site import landscape  # noqa: E402
from boreale_site import CODES, OG_LOCALES, attribute, fill, folder, html_lang  # noqa: E402

BOREALE = boreale.Site("boreale", os.environ.get("SITE_URL"))
SITE_URL = BOREALE.url
# The language the legal texts are written in, the others translating it
# (legal_translation, said on the other languages' legal page).
ORIGINAL = "fr"
OWNER = "JigSawFr"  # the maintainer's profile and name
ORG = "boreale-labs"  # the organisation that owns the repositories
# versions.json's schema: {"schema": 1, "projects": {project: "vX"}}, read by
# PlayGuard's, Pulka's and Aurore's builds (versions_of()), which also read
# the flat {project: "vX"} of before.
VERSIONS_SCHEMA = 1
SUPPORT = support.read(SITE / "data" / "support.json")  # support/'s goal and devices, by hand
SUMMARY_LENGTH = 280  # a release's lede, at most (feed.atom, news/)

# Each project: its repository, its site at its sub-domain of boreale.dev
# (the same language folders as this one's), and its simulator or demo there.
PROJECTS = {
    "playguard": {"name": "PlayGuard", "repo": "PlayGuard", "site": "https://guard.boreale.dev/",
                  "try": "https://guard.boreale.dev/simulator/"},
    "pulka": {"name": "Pulka", "repo": "Pulka", "site": "https://pulka.boreale.dev/",
                  "try": "https://pulka.boreale.dev/simulator/"},
    "aurore": {"name": "Aurore", "repo": "Aurore", "site": "https://aurore.boreale.dev/",
               "try": "https://aurore.boreale.dev/demo/"},
}
# The latest version of each of Boréale's sites, for the menu and the home
# page's list: the projects above are not the only ones with releases
# (main() reads them).
VERSIONS = {}
# The languages of Aurore's demo menu (web/page/index.html): for another one,
# the demo opens in the browser's language.
DEMO_LANGUAGES = {"fr", "de", "es", "it", "nl", "pt-BR", "ru", "ja", "ko", "zh-Hans", "zh-Hant"}


def project_url(key: str, language: str) -> str:
    """A project's site in a language: the same folder as this site's."""
    return PROJECTS[key]["site"] + folder(language)


def try_url(key: str, language: str) -> str:
    """A project's simulator (or Aurore's demo) in a language: the apps'
    codes (en-US for English)."""
    if key == "aurore":
        return PROJECTS[key]["try"] + (f"?lang={language}" if language in DEMO_LANGUAGES else "")
    return PROJECTS[key]["try"] + f"?lang={language}"


# The pages other than 404.html, by their path under each language's folder.
PAGES = {"": "home.html", "support/": "support.html", "how/": "how.html", "legal/": "legal.html",
         "insights/": "insights.html", "brand/": "brand.html", "forks/": "forks.html", "news/": "news.html",
         "takedown/": "takedown.html"}
# Each project's releases, with its site's picture for a shared link: news/<project>/.
PAGES.update({f"news/{key}/": "news.html" for key in PROJECTS})

# Atlas, the open data Pulka reads (https://github.com/boreale-labs/Atlas),
# has its own site; insights/ leads there.
ATLAS = "https://atlas.boreale.dev/"

# The home page's list of every project, by what brings a visitor here: the
# catalogs' heading (and its line, *_text), then boreale-site's sites (sites.json's keys).
FINDER = (("for_kids", ("playguard",)), ("for_server", ("pulka", "bridge")), ("for_house", ("ha",)),
          ("for_homebrew", ("bivouac",)), ("for_dev", ("aurore", "sdk", "lantern", "atlas")))
SITES = {s["key"]: s for _, group in BOREALE.groups for s in group}

# The home page's school night: the hour, the catalogs' words (evening_*), the
# project it shows, and whether its capture has a light one (site/README.md, "The captures").
EVENING = (("17:00", "pick", "pulka", True), ("18:50", "more", "ha", True), ("19:15", "stop", "playguard", False),
           ("21:00", "day", "playguard", False))
EVENING_SIZE = (800, 600)

# The libraries under Aurore and the apps, from the one that shows most: each a
# fork of ORG's (`repo`) of someone else's project (`origin`), its authors and
# licence as the fork's own licence file names them. What it does, what the
# fork changes and where it is used are in the catalogs (forks_<key>...).
FORKS = {
    "nanovg": {"name": "NanoVG", "origin": "memononen/nanovg", "authors": "Mikko Mononen", "licence": "zlib"},
    "stb": {"name": "stb", "origin": "nothings/stb", "authors": "Sean Barrett", "licence": None},  # two: forks_stb_licence
    "libromfs": {"name": "libromfs", "origin": "WerWolv/libromfs", "authors": "WerWolv", "licence": "MIT"},
    "glfw": {"name": "GLFW", "origin": "glfw/glfw", "authors": "Marcus Geelnard, Camilla Löwy", "licence": "zlib/libpng"},
}
# What rests on what, from the top: the catalogs' label, then the projects
# (sites.json's keys) or the forks above.
STACK = (("apps", ("playguard", "pulka")), ("interface", ("aurore",)), ("libraries", ("nanovg", "libromfs", "glfw")), ("beneath", ("stb",)))

# The captures of the apps, in each language's folder of assets/shots/ and in
# both themes (site/README.md, "The captures"): their size, then the phone's cut's.
SHOTS = {"playguard": ((1600, 900), (800, 700)), "pulka": ((1280, 720), (800, 700)), "aurore": ((1280, 720), None)}


def releases() -> list:
    """The projects' published releases, the newest first (none offline)."""
    if os.environ.get("SITE_OFFLINE") == "1":
        return []
    found = []
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "boreale-site"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    for key, project in PROJECTS.items():
        url = f"https://api.github.com/repos/{ORG}/{project['repo']}/releases?per_page=10"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as answer:
                listed = json.load(answer)
        except Exception as error:  # the site still builds, without them, unless strict
            if os.environ.get("SITE_STRICT") == "1":
                sys.exit(f"build_site: {project['name']}'s releases not read ({error}), nothing built")
            print(f"build_site: {project['name']}'s releases not read ({error})", file=sys.stderr)
            continue
        for r in listed:
            if r.get("draft") or r.get("prerelease") or not r.get("published_at"):
                continue
            found.append({
                "project": key, "name": project["name"], "version": r["tag_name"].lstrip("v"),
                "url": r["html_url"], "date": datetime.fromisoformat(r["published_at"].replace("Z", "+00:00")),
                "summary": summary(r.get("body") or ""),
            })
    return sorted(found, key=lambda r: r["date"], reverse=True)


def summary(notes: str) -> str:
    """A release in a few words, as plain text: the first paragraph of its
    notes (Markdown) that is only text, the projects' highlights' lede, not
    their headings, download links (HTML), lists, quotes or code."""
    notes = re.sub(r"<!--.*?-->", " ", notes.replace("\r\n", "\n"), flags=re.S)
    # Fenced code, indented under a list item included: commands, not a lede.
    notes = re.sub(r"^[ \t]*(```|~~~).*?(^[ \t]*\1[ \t]*$|\Z)", "", notes, flags=re.S | re.M)
    # From "Use it" on, a release page is the same for every release (how to
    # install, the build report): no lede there.
    notes = re.split(r"^#{2,3} [^\n]*\bUse it\b", notes, maxsplit=1, flags=re.M)[0]
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", notes)]
    text = next((p for p in paragraphs if p and not re.match(r"(#|<|>|[-*+]\s|\||!\[|---|\d+\.\s)", p)), "")
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)  # images: nothing
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)  # [text](link): its text
    text = " ".join(re.sub(r"[`*_]", "", text).split())
    if len(text) > SUMMARY_LENGTH:
        text = text[:SUMMARY_LENGTH].rsplit(" ", 1)[0] + " …"
    return text


def state(key: str, catalog: dict, latest: dict) -> str:
    """Where a project stands: its latest version, or the menu's own word for it."""
    status = SITES[key]["status"]
    if key in latest and status in (None, "soon"):  # "soon" is only until a release is out
        return f'<span class="state">{html.escape(latest[key])}</span>'
    return f'<span class="state {status}">{catalog["sites_" + status]}</span>' if status else ""


def finder(language: str, catalog: dict, root: str, latest: dict) -> str:
    """The home page's list: under what brings a visitor here, each project
    with its mark, where it stands and what it does for them."""
    def entry(key):
        site = SITES[key]
        return (f'<li><a href="{site["url"]}{folder(language)}"><img src="{root}assets/marks/{key}.svg" alt="" width="52" height="52">'
                f'<span class="name"><strong>{site["name"]}</strong> {state(key, catalog, latest)}</span>'
                f'<span class="what">{catalog["is_" + key]}</span></a></li>')

    return '<div class="finder">' + "".join(
        f'<section><div><h3>{catalog[title]}</h3><p>{catalog[title + "_text"]}</p></div>'
        f'<ul>{"".join(entry(key) for key in keys)}</ul></section>'
        for title, keys in FINDER) + "</div>"


def evening(language: str, catalog: dict, root: str, latest: dict) -> str:
    """The home page's school night, hour by hour: what happens, the capture
    of the app at that hour, and that app with where it stands."""
    base = f"{root}assets/shots/{folder(language)}evening-"

    def beat(hour, what, key, light):
        light, dark = (f"{base}{what}-light.webp", f"{base}{what}-dark.webp") if light else (f"{base}{what}.webp", None)
        return (f'<li><div class="beat"><time>{hour}</time><h3>{catalog[f"evening_{what}"]}</h3>'
                f'<p>{catalog[f"evening_{what}_text"]}</p></div>'
                f'{landscape.shot(light, catalog[f"evening_{what}_shot"], *EVENING_SIZE, dark=dark)}'
                f'<a class="with" href="{SITES[key]["url"]}{folder(language)}"><img src="{root}assets/marks/{key}.svg" alt="" width="32" height="32">'
                f'<strong>{SITES[key]["name"]}</strong> {state(key, catalog, latest)}</a></li>')

    return '<ol class="evening swipe">' + "".join(beat(*one) for one in EVENING) + "</ol>"


def stack(language: str, catalog: dict, root: str) -> str:
    """forks/'s drawing of what rests on what: the projects lead to their
    sites, the libraries to their part of the page."""
    def entry(key):
        if key in FORKS:
            return f'<li><a href="#{key}">{FORKS[key]["name"]}</a></li>'
        return (f'<li><a href="{SITES[key]["url"]}{folder(language)}"><img src="{root}assets/marks/{key}.svg" alt="" width="28" height="28">'
                f'{SITES[key]["name"]}</a></li>')

    return '<ol class="stack">' + "".join(
        f'<li><h3>{catalog[f"forks_stack_{layer}"]}</h3><ul>{"".join(entry(key) for key in keys)}</ul></li>'
        for layer, keys in STACK) + "</ol>"


def forks(catalog: dict) -> str:
    """forks/'s libraries, one section each: the original project first, then the fork."""
    def section(key, fork):
        changes = "".join(f'<li>{catalog[f"forks_{key}_{n}"]}</li>' for n in (1, 2, 3))
        about = landscape.rows([
            (catalog["forks_changes"], f"<ul>{changes}</ul>"),
            (catalog["forks_used"], catalog[f"forks_{key}_used"]),
            (catalog["forks_author"], catalog["forks_by"].replace("%authors%", fork["authors"])),
            (catalog["forks_licence"], fork["licence"] or catalog[f"forks_{key}_licence"])])
        return (f'<section class="section split fork" id="{key}">\n    <div class="section-head">\n'
                f'      <h2>{catalog[f"forks_{key}_title"]}</h2>\n      <p>{catalog[f"forks_{key}_text"]}</p>\n'
                f'      <div class="actions"><a class="button" href="https://github.com/{fork["origin"]}">'
                f'{catalog["forks_original"].replace("%name%", fork["name"])}</a>'
                f'<a class="button" href="https://github.com/{ORG}/{key}">{catalog["forks_ours"].replace("%name%", fork["name"])}</a></div>\n'
                f'    </div>\n    {about}\n  </section>')

    return "\n  ".join(section(key, fork) for key, fork in FORKS.items())


def shot(name: str, language: str, catalog: dict, root: str, frame: str = "") -> str:
    """The capture of an app, in the page's language and the visitor's theme."""
    base = f"{root}assets/shots/{folder(language)}{name}"
    (width, height), phone = SHOTS[name]
    return landscape.shot(f"{base}-light.webp", catalog[f"{name}_shot"], width, height, dark=f"{base}-dark.webp", frame=frame,
                          phone=(f"{base}-phone-light.webp", f"{base}-phone-dark.webp", *phone) if phone else None)


def release(r: dict, language: str, root: str) -> str:
    """One release of a list: the project's mark, its version, its day and what it brings."""
    return (f'<li><img src="{root}assets/marks/{r["project"]}.svg" alt="" width="36" height="36">'
            f'<a href="{html.escape(r["url"])}">{r["name"]} {html.escape(r["version"])}</a>'
            f'<time datetime="{r["date"].date().isoformat()}">{boreale.day(r["date"], language)}</time>'
            # The notes are in English: their lede only on the English page.
            + (f'<p>{html.escape(r["summary"])}</p>' if r["summary"] and language == "en-US" else "") + "</li>")


def changelog(found: list, language: str, catalog: dict, root: str, only: str = "") -> str:
    """The news page: each project's releases (the same data as feed.atom),
    the newest first; one
    project's alone on its own page (`only`). A project with none says so;
    the notes' lede is English, so only on the English page."""
    sections = []
    for key, project in PROJECTS.items():
        if only and key != only:
            continue
        mine = [r for r in found if r["project"] == key]
        items = "".join(release(r, language, root) for r in mine)
        body = f'<ul class="releases">{items}</ul>' if items else f'<p class="none">{catalog["no_release"]}</p>'
        github = f'<p><a href="https://github.com/{ORG}/{project["repo"]}/releases">{catalog["news_github"]}</a></p>'
        if only:
            sections.append(f'<section class="section" id="{key}">\n      {body}\n      {github}\n    </section>')
        else:
            sections.append(f'<section class="section split" id="{key}">\n      <div class="section-head">'
                            f'<h2><a href="{root}{folder(language)}news/{key}/">{project["name"]}</a></h2>{github}</div>\n'
                            f'      {body}\n    </section>')
    return "\n    ".join(sections)


def share_image(news_of: str, language: str, catalog: dict) -> str:
    """The picture shown for a link to a page: this site's, or, on a project's
    news, the project's own, which its site serves in the same languages."""
    if not news_of:
        return BOREALE.share_image(language, catalog["title"])
    project = boreale.Site(news_of)
    return project.share_image(language, f'{project.name} — {catalog[f"sites_{news_of}"]}')


def structured(language: str, catalog: dict, found: list) -> str:
    """schema.org data for search engines: Boréale and its projects."""
    latest = {}
    for r in found:
        latest.setdefault(r["project"], r["version"])
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Organization", "@id": SITE_URL + "#boreale", "name": "Boréale", "url": SITE_URL,
             "logo": SITE_URL + "assets/icon-512.png", "description": catalog["description"],
             "sameAs": [f"https://github.com/{ORG}", f"https://github.com/{OWNER}"]},
            {"@type": "WebSite", "name": "Boréale", "url": SITE_URL, "inLanguage": html_lang(language),
             "publisher": {"@id": SITE_URL + "#boreale"}},
        ],
    }
    for key, project in PROJECTS.items():
        item = {"@type": "SoftwareApplication" if key != "aurore" else "SoftwareSourceCode",
                "name": project["name"], "url": project_url(key, language),
                "description": catalog[f"is_{key}"], "license": "https://www.gnu.org/licenses/gpl-3.0.html",
                "codeRepository" if key == "aurore" else "sameAs": f"https://github.com/{ORG}/{project['repo']}",
                "publisher": {"@id": SITE_URL + "#boreale"}}
        if key != "aurore":
            item.update(applicationCategory="GameApplication", operatingSystem="Nintendo Switch (custom firmware)",
                        isAccessibleForFree=True, screenshot=f"{SITE_URL}assets/shots/{folder(language)}{key}-dark.webp",
                        offers={"@type": "Offer", "price": "0", "priceCurrency": "EUR"})
        if key in latest:
            item["softwareVersion"] = latest[key]
        data["@graph"].append(item)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{text}</script>'


def lastmod(found: list) -> dict:
    """{path: day} for the sitemap: the last commit that touched the site's
    sources (none in a shallow clone), and for the pages whose content follows
    the releases (the home page, news/) the latest release's day if later. A
    date a build invented would teach crawlers to ignore them all."""
    source = boreale.changed(ROOT, "site", "tools/build_site.py", "tools/village.py")
    dates = dict.fromkeys(PAGES, source)
    for path in dates:
        if path and not path.startswith("news/"):
            continue
        project = path.removeprefix("news/").rstrip("/") if path else ""
        day = next((r["date"].date().isoformat() for r in found if not project or r["project"] == project), None)
        dates[path] = max(filter(None, (day, source)), default=None)
    return dates


def page_title(path: str, catalog: dict) -> str:
    """A page's <title>: its catalog key, or a project's releases page's:
    '<project> · Releases · Boréale'."""
    if path.startswith("news/") and path != "news/":
        return f'{PROJECTS[path.split("/")[1]]["name"]} · {catalog["news_eyebrow"]} · Boréale'
    return catalog[f"{path.strip('/')}_page_title"]


def page_description(path: str, catalog: dict, lost: bool = False) -> str:
    """A page's own description, for search results and shared links: the home
    page's (and 404.html's, which no engine indexes) is the site's; each other
    page has its catalog key, and a project's releases page names it."""
    if not path or lost:
        return catalog["description"]
    if path.startswith("news/") and path != "news/":
        return catalog["news_project_description"].replace("%project%", PROJECTS[path.split("/")[1]]["name"])
    return catalog[f"{path.strip('/')}_page_description"]


def page(language: str, catalog: dict, body: str, root: str, url: str, title: str,
         found: list, path: str = "", first_visit: bool = False, lost: bool = False) -> str:
    values = dict(catalog)
    # The catalogs' texts may hold HTML, but these two are also in attributes
    # (content="..."): plain text, escaped.
    values["description"] = attribute(page_description(path, catalog, lost))
    title = attribute(title)
    latest = {}
    for r in found:
        latest.setdefault(r["project"], r["version"])
    # Kept as boreale-site's Releases when GitHub was read: in a plain dict the
    # menu keeps sites.json's last known "soon" for a project that has a release.
    unknown = getattr(VERSIONS, "unknown", None)
    latest = {**VERSIONS, **latest}
    if unknown is not None:
        latest = boreale.Releases(latest, unknown=unknown - set(latest))
    for key, one in SITES.items():
        values[f"{key}_url"] = one["url"] + folder(language)
    for key in PROJECTS:
        values[f"{key}_try"] = try_url(key, language)
    # The legal page's texts are translations of the French one, which
    # prevails: each other language says so under its lede, with a link to it.
    values["legal_translation"] = ("" if language == ORIGINAL else
                                   f'<p class="translation">{catalog["legal_translation"]}</p>')
    values["lang"] = html_lang(language)
    values["home"] = folder(language)
    values["og_locale"] = OG_LOCALES[language]
    # The root's home page sends a first visit to the browser's language (assets/lang.js).
    values["first_visit"] = " data-first-visit" if first_visit else ""
    # 404.html at the root sends a visitor reading another language to that
    # language's (assets/lang.js); the site's address path tells it where.
    values["lost"] = f' data-lost="{root}"' if lost and language == CODES[0] else ""
    values["indexing"] = BOREALE.indexing(language, path, lost)
    values["og_alternates"] = "\n".join(
        f'<meta property="og:locale:alternate" content="{OG_LOCALES[code]}">' for code in CODES if code != language)
    values.update(root=root, site=SITE_URL, url=url, title=title)
    # The page's look is boreale-site's (README.md, "The landscape"): the skip
    # link, the sky (the scene's on the home page, the quieter one elsewhere),
    # the header and the footer.
    home = f"{root}{folder(language)}"
    front = not path and not lost
    values["base"] = home
    values["theme"] = landscape.theme(root if front else None)
    values["skip_link"] = BOREALE.skip(catalog)
    values["sky"] = landscape.sky() if front else BOREALE.sky()
    here = {"news": "news_eyebrow", "how": "chrome_how", "support": "nav_support", "brand": "nav_brand"}
    values["header"] = landscape.header(
        BOREALE, language, catalog, root, "" if lost else path,
        links=[("news_eyebrow", f"{home}news/"), ("chrome_how", f"{home}how/"), ("nav_brand", f"{home}brand/"),
               ("nav_support", f"{home}support/")],
        cta=("nav_projects", f"{home}#projects"), current=here.get(path.split("/")[0]),
        github=f"https://github.com/{ORG}", label=catalog["nav_label"], latest=latest)
    values["footer"] = landscape.footer(
        BOREALE, language, catalog, root,
        columns=[(catalog["footer_try"], [("PlayGuard", try_url("playguard", language)), ("Pulka", try_url("pulka", language)),
                                          ("Aurore", try_url("aurore", language)), ("Atlas", f"{ATLAS}{folder(language)}explore/")]),
                 (catalog["footer_label"],
                  [(catalog["news_eyebrow"], f"{home}news/"),
                   (catalog["footer_feed"], f"{root}feed.atom", {"type": "application/atom+xml"}),
                   (catalog["nav_brand"], f"{home}brand/"),
                   (catalog["forks_title"], f"{home}forks/"),
                   (catalog["footer_issues"], f"https://github.com/{ORG}/boreale/issues")])],
        about=[catalog["footer_made"]], fine=catalog["footer_nintendo"],
        legal=(catalog["chrome_legal"], f"{home}legal/"))
    if front:
        names = {key: one["name"] for key, one in SITES.items()}
        values["scene"] = village.scene(catalog["scene_label"])
        values["places"] = village.places(names, {key: catalog[f"sites_{key}"] for key in village.ORDER},
                                          {key: values[f"{key}_url"] for key in village.ORDER}, catalog["sites_label"])
        values["finder"] = finder(language, catalog, root, latest)
        values["evening"] = evening(language, catalog, root, latest)
        values["pg_facts"] = landscape.facts([(catalog[f"pg_{n}"], catalog[f"pg_{n}_text"]) for n in (1, 2, 3)], phone="swipe")
        for key in SHOTS:
            values[f"{key}_shot_figure"] = shot(key, language, catalog, root, "console" if key == "playguard" else "")
    if path == "forks/":
        values["forks_stack"] = stack(language, catalog, root)
        values["forks"] = forks(catalog)
        values["forks_why"] = landscape.rows([(catalog[f"forks_why_{n}"], catalog[f"forks_why_{n}_text"]) for n in (1, 2, 3, 4)])
    values["audience"] = BOREALE.audience(root)
    news_of = path.split("/")[1] if path.startswith("news/") and path != "news/" else ""
    values["changelog"] = changelog(found, language, catalog, root, news_of) if path.startswith("news/") else ""
    values["news_heading"] = (f'{PROJECTS[news_of]["name"]} · {catalog["news_eyebrow"]}' if news_of
                              else catalog["news_eyebrow"])
    values["news_intro"] = (f'<p class="lede"><a href="{home}news/">{catalog["news_all"]}</a></p>' if news_of
                            else f'<p class="lede">{catalog["news_page_lede"]}</p>')
    values["share_image"] = share_image(news_of, language, catalog)
    values["hardware"] = support.render(SUPPORT, catalog, "") if path == "support/" else ""
    values["jsonld"] = structured(language, catalog, found)
    values["body"] = fill(body, values)
    return BOREALE.links_out(fill((SITE / "template.html").read_text(encoding="utf-8"), values))


def feed(found: list, catalog: dict) -> str:
    """feed.atom: the projects' releases, the newest first."""
    now = (found[0]["date"] if found else datetime.now(timezone.utc)).isoformat(timespec="seconds")
    entries = "".join(
        f"  <entry>\n    <title>{r['name']} {html.escape(r['version'])}</title>\n"
        f'    <link href="{html.escape(r["url"])}"/>\n    <id>{html.escape(r["url"])}</id>\n'
        f"    <updated>{r['date'].isoformat()}</updated>\n"
        + (f"    <summary>{html.escape(r['summary'])}</summary>\n" if r["summary"] else "")
        + "  </entry>\n"
        for r in found[:20])
    return ('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n'
            f"  <title>Boréale</title>\n  <subtitle>{html.escape(catalog['feed_subtitle'])}</subtitle>\n"
            f'  <link href="{SITE_URL}"/>\n  <link rel="self" href="{SITE_URL}feed.atom"/>\n'
            f"  <id>{SITE_URL}</id>\n  <updated>{now}</updated>\n"
            f"  <author><name>{OWNER}</name></author>\n  <icon>{SITE_URL}assets/favicon.svg</icon>\n"
            f"{entries}</feed>\n")


def manifest(catalog: dict) -> str:
    return json.dumps({
        "name": "Boréale", "short_name": "Boréale", "description": catalog["description"],
        "start_url": "/", "display": "browser", "background_color": "#0b1424", "theme_color": "#0b1424",
        "icons": [{"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "assets/favicon.svg", "sizes": "any", "type": "image/svg+xml"}],
    }, ensure_ascii=False, indent=2) + "\n"


def llms(catalogs: dict) -> str:
    """llms.txt: the home page in each language, then each project's site (with
    its state while it has no release, as the menu says it) and where the
    releases, the making of and the code are."""
    first = catalogs[CODES[0]]
    links = []
    for key, site in SITES.items():
        if key == BOREALE.key:
            continue
        status = None if site["status"] == "soon" and key in VERSIONS else site["status"]
        what = first[f"is_{key}"] + (f' ({first["sites_" + status]})' if status else "")
        links.append((site["name"], site["url"], what))
    links += [(first["news_eyebrow"], BOREALE.address(CODES[0], "news/"), first["news_page_description"]),
              (first["how_title"], BOREALE.address(CODES[0], "how/"), first["how_page_description"]),
              ("GitHub", f"https://github.com/{ORG}", "The code of every project.")]
    return BOREALE.llms("Boréale", first["description"],
                        {code: catalogs[code]["description"] for code in CODES}, links)


def security(now: datetime) -> str:
    """.well-known/security.txt (RFC 9116): where to report a flaw privately.
    It expires a year after the month it was built in, so that a daily build
    changes it only once a month."""
    expires = now.replace(year=now.year + 1, month=now.month, day=1, hour=0, minute=0, second=0, microsecond=0)
    return (f"Contact: https://github.com/{ORG}/boreale/security/advisories/new\n"
            f"Expires: {expires.strftime('%Y-%m-%dT%H:%M:%SZ')}\n"
            "Preferred-Languages: en, fr\n"
            f"Canonical: {SITE_URL}.well-known/security.txt\n")


def main() -> None:
    global VERSIONS
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    found = releases()  # first: a strict build that fails leaves <out-dir> as it was
    VERSIONS = boreale.latest_versions()
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(SITE / "assets", out / "assets")
    boreale.copy_assets(out)
    # The brand kit's marks and tokens, offered on brand/ (branding/ is the source).
    (out / "assets" / "brand").mkdir()
    for name in ("mark", "mark-small", "mark-mono-white", "mark-mono-black", "wordmark", "wordmark-light"):
        shutil.copy(ROOT / "branding" / "boreale" / f"{name}.svg", out / "assets" / "brand" / f"{name}.svg")
    for name in ("wordmark", "wordmark-light"):  # an <img> loads no font: the pictures, not the SVGs, in the page
        shutil.copy(ROOT / "branding" / "boreale" / "png" / f"{name}.png", out / "assets" / "brand" / f"{name}.png")
    for name in ("tokens.css", "tokens.json"):
        shutil.copy(ROOT / "branding" / name, out / "assets" / "brand" / name)

    bodies = {path: (SITE / name).read_text(encoding="utf-8") for path, name in PAGES.items()}
    lost = (SITE / "lost.html").read_text(encoding="utf-8")
    base = urlparse(SITE_URL).path  # 404.html is served at any depth
    catalogs = boreale.catalogs(SITE / "i18n")
    for lang, catalog in catalogs.items():
        for path, body in bodies.items():
            where = folder(lang) + path
            root = "../" * where.count("/")
            home = not path
            (out / where).mkdir(parents=True, exist_ok=True)
            (out / where / "index.html").write_text(
                page(lang, catalog, body, root, SITE_URL + where,
                     catalog["title"] if home else page_title(path, catalog), found, path=path,
                     first_visit=home and lang == CODES[0]),
                encoding="utf-8")
        # 404.html for each language: GitHub Pages serves the root's at any
        # address, which sends a visitor reading another language to theirs.
        (out / folder(lang) / "404.html").write_text(
            page(lang, catalog, lost, base, SITE_URL, catalog["lost_page_title"], found, lost=True),
            encoding="utf-8")
    first = catalogs[CODES[0]]

    (out / "feed.atom").write_text(feed(found, first), encoding="utf-8")
    (out / "llms.txt").write_text(llms(catalogs), encoding="utf-8")
    # The projects' latest releases, for the menu of Boréale's sites in the
    # projects' own sites, read when they are built.
    latest = {}
    for r in found:
        latest.setdefault(r["project"], r["version"])
    versions = {"schema": VERSIONS_SCHEMA, "projects": latest}
    (out / "versions.json").write_text(json.dumps(versions, indent=1) + "\n", encoding="utf-8")
    # What works with Boréale's apps: the apps read it here, so a new entry needs no release of theirs.
    shutil.copy(boreale.LIBRARY / "works-with.json", out / "works-with.json")
    (out / "manifest.webmanifest").write_text(manifest(first), encoding="utf-8")
    shutil.copy(SITE / "assets" / "favicon.ico", out / "favicon.ico")  # asked for at the root by old browsers
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    (out / ".well-known").mkdir()
    (out / ".well-known" / "security.txt").write_text(security(datetime.now(timezone.utc)), encoding="utf-8")
    # Each page in each language, with every language's (search engines read hreflang there too).
    (out / "sitemap.xml").write_text(BOREALE.sitemap(PAGES, lastmod=lastmod(found)), encoding="utf-8")
    (out / ".nojekyll").touch()
    # What was built, as one hash: the scheduled builds publish only when it
    # differs from the one served (.github/workflows/site.yml).
    (out / "build.sha256").write_text(boreale.digest(out) + "\n", encoding="utf-8")
    print(f"build_site: {len(CODES)} languages in {out} for {SITE_URL}, {len(found)} release(s)")


if __name__ == "__main__":
    main()
