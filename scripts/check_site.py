#!/usr/bin/env python3
"""Check generated public artifacts; no network or production submissions.

The published long-form section is Articles (`/articles/`, feed
`/articles/index.xml`). Old `/notes/<slug>/` paths stay as aliases that refresh
to the matching article; `/notes/` refreshes to `/articles/`.
"""
import hashlib
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from email.utils import parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, urljoin, urlsplit, unquote
from urllib.robotparser import RobotFileParser
import xml.etree.ElementTree as ET


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.duplicates = set()
        self.elements = []
        self.schema_text = []
        self.in_schema = False
        self.text_parts = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.elements.append((tag, attrs))
        if attrs.get('id'):
            if attrs['id'] in self.ids:
                self.duplicates.add(attrs['id'])
            self.ids.add(attrs['id'])
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.in_schema = True

    def handle_endtag(self, tag):
        if tag == 'script':
            self.in_schema = False

    def handle_data(self, data):
        self.text_parts.append(data)
        if self.in_schema:
            self.schema_text.append(data)


SITE = 'https://ermolov.dev/'
BRAND = 'Viktor E.'
ARTICLES_SECTION = SITE + 'articles/'
ARTICLES_FEED = SITE + 'articles/index.xml'
ATOM_LINK = '{http://www.w3.org/2005/Atom}link'
REPO_ROOT = Path(__file__).resolve().parents[1]
# Built HTML must reference static/img files with ?v=<first 12 hex of md5>.
STATIC_IMG_REF = re.compile(
    r'(?:https://ermolov\.dev)?(/img/[^\s"\'<>?]+)(?:\?v=([0-9a-f]+))?'
)
STATIC_IMG_VERSION_LEN = 12


def versioned_static_img(path):
    """Return `/img/...?v=<md5[:12]>` for a site path under static/img/."""
    if not path.startswith('/img/'):
        raise AssertionError(f'expected /img/... path, got {path!r}')
    asset = REPO_ROOT / 'static' / path.lstrip('/')
    assert asset.is_file(), f'Missing static asset: {path}'
    digest = hashlib.md5(asset.read_bytes()).hexdigest()[:STATIC_IMG_VERSION_LEN]
    return f'{path}?v={digest}'
ARTICLE_SLUGS = (
    'clipboard-history-chrome',
    'notes-on-a-website-chrome',
    'chrome-side-panel-notes',
    'pins-shortcuts-chrome',
    'browser-notes-backup',
    'clipboard-managers-manifest-v2',
    'copied-text-and-page-notes-chrome',
    'workspace-mcp',
    'clipboard-permissions-chrome',
    'why-no-account-no-analytics',
)
# product front matter per article (#152 step 1 / #153 Guides). Lists are multi-product.
ARTICLE_PRODUCTS = {
    'clipboard-history-chrome': ('clipstay',),
    'notes-on-a-website-chrome': ('pagestay',),
    'chrome-side-panel-notes': ('pagestay',),
    'pins-shortcuts-chrome': ('clipstay',),
    'browser-notes-backup': ('pagestay',),
    'clipboard-managers-manifest-v2': ('clipstay',),
    'copied-text-and-page-notes-chrome': ('clipstay', 'pagestay'),
    'workspace-mcp': ('workspace-mcp',),
    'clipboard-permissions-chrome': ('clipstay',),
    'why-no-account-no-analytics': ('clipstay', 'pagestay'),
}
PRIMARY_NAV = re.compile(r'<nav class="site-nav"[^>]*>(.*?)</nav>', re.DOTALL)
VALID_ARTICLE_PRODUCTS = frozenset({
    'clipstay', 'pagestay', 'workspace-mcp', 'companies-house',
})
CWS_ARTICLE_PRODUCTS = frozenset({'clipstay', 'pagestay'})
GA_MEASUREMENT_ID = 'G-CV3FSD2MY4'
GA_TAG_SRC = f'https://www.googletagmanager.com/gtag/js?id={GA_MEASUREMENT_ID}'
GA_CONFIG = re.compile(r"gtag\(\s*'config'\s*,\s*'([^']*)'\s*(,\s*\{.*?\})?\s*\)", re.DOTALL)
CF_BEACON_SRC = 'https://static.cloudflareinsights.com/beacon.min.js'
# EU27 + IS LI NO + GB + CH, plus Cloudflare's separate codes for EU outermost
# regions (GF GP MQ RE YT MF), Åland (AX), and GI JE GG IM.
GA_BLOCKED_COUNTRIES = (
    'AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR',
    'DE', 'GR', 'HU', 'IE', 'IT', 'LV', 'LT', 'LU', 'MT', 'NL',
    'PL', 'PT', 'RO', 'SK', 'SI', 'ES', 'SE',
    'IS', 'LI', 'NO', 'GB', 'CH',
    'GF', 'GP', 'MQ', 'RE', 'YT', 'MF', 'AX',
    'GI', 'JE', 'GG', 'IM',
)
# Retired in October 2026. Cloudflare 301s these paths; the origin publishes the same redirect.
REMOVED_NOTE_SLUGS = (
    'dependable-automation',
    'does-this-need-ai',
    'first-saas-release',
)


def assert_alias_has_no_email(path, html):
    """Email invariants from check_page() that do not require an email_off region.

    Alias stubs have no mailto exemption, so the contact address, any other address,
    an entity-encoded mailto, and the Cloudflare rewrite markers are all rejected.
    """
    plain = unescape(html)
    folded = plain.casefold()
    assert 'viktor@ermolov.dev' not in html and 'viktor@ermolov.dev' not in plain, (
        f'{path}: contact address is outside email_off')
    assert '/cdn-cgi/l/email-protection' not in html and '/cdn-cgi/l/email-protection' not in plain, (
        f'{path}: built HTML must not contain the edge rewrite')
    assert '__cf_email__' not in html and '__cf_email__' not in plain, (
        f'{path}: built HTML must not contain the edge rewrite')
    assert 'mailto:' not in folded, f'{path}: mailto link is outside email_off'
    assert '@' not in plain, f'{path}: email address in alias redirect'


def alias_redirect(html, target):
    """True for a Hugo alias stub that refreshes to target and is not a content page."""
    page = Page()
    page.feed(html)
    canonical = [attrs.get('href') for tag, attrs in page.elements
                 if tag == 'link' and 'canonical' in attrs.get('rel', '').split()]
    refresh = [attrs.get('content') for tag, attrs in page.elements
               if tag == 'meta' and attrs.get('http-equiv', '').lower() == 'refresh']
    robots = [attrs.get('content', '') for tag, attrs in page.elements
              if tag == 'meta' and attrs.get('name', '').lower() == 'robots']
    plain = unescape(html)
    folded = plain.casefold()
    return (canonical == [target] and refresh == [f'0; url={target}'] and robots == ['noindex']
            and not any(tag == 'h1' for tag, _ in page.elements)
            and 'mailto:' not in html and GA_MEASUREMENT_ID not in html
            and 'viktor@ermolov.dev' not in html and 'viktor@ermolov.dev' not in plain
            and '/cdn-cgi/l/email-protection' not in html and '/cdn-cgi/l/email-protection' not in plain
            and '__cf_email__' not in html and '__cf_email__' not in plain
            and 'mailto:' not in folded
            and '@' not in plain)


def homepage_alias_redirect(html):
    """True for a Hugo alias stub that refreshes to the homepage and is not a content page."""
    return alias_redirect(html, SITE)


def check_removed_note_alias_source():
    """Both slash forms are declared. Hugo publishes one index.html per slug."""
    text = (Path(__file__).resolve().parents[1] / 'content' / '_index.md').read_text()
    listed = re.findall(r'(?m)^\s*-\s+(\S+)\s*$', text)
    expected = [path for slug in REMOVED_NOTE_SLUGS for path in (f'/notes/{slug}', f'/notes/{slug}/')]
    assert listed == expected, (
        'Homepage aliases must be the three removed notes, with and without a trailing slash: '
        f'{listed}')


def front_matter_list(front, key):
    """Values under a YAML list key such as aliases: or product:."""
    # Front matter extracted without a trailing newline still has a final list item.
    match = re.search(
        rf'(?m)^{re.escape(key)}:\n((?:  - .+(?:\n|$))+)',
        front if front.endswith('\n') else front + '\n',
    )
    if not match:
        return []
    return re.findall(r'(?m)^  - (\S+)\s*$', match.group(1))


def check_article_alias_source():
    """Each published article keeps a /notes/<slug>/ alias that refreshes to Articles."""
    articles = Path(__file__).resolve().parents[1] / 'content' / 'articles'
    listed = []
    for path in sorted(articles.glob('*.md')):
        if path.name == '_index.md':
            continue
        text = path.read_text()
        front = text.split('---\n', 2)[1]
        aliases = front_matter_list(front, 'aliases')
        listed.append((path.stem, aliases))
    expected = [(slug, [f'/notes/{slug}/']) for slug in sorted(ARTICLE_SLUGS)]
    assert listed == expected, f'Article aliases must map each slug to /notes/<slug>/: {listed}'
    section = (articles / '_index.md').read_text()
    section_front = section.split('---\n', 2)[1]
    section_aliases = front_matter_list(section_front, 'aliases')
    assert section_aliases == ['/notes/'], (
        f'Articles section must alias /notes/ to preserve inbound links: {section_aliases}')


def removed_note_alias_paths(root):
    """Origin redirect files for the retired notes. Callers exclude these from content-page checks."""
    found = set()
    for slug in REMOVED_NOTE_SLUGS:
        path = root / 'notes' / slug / 'index.html'
        label = f'notes/{slug}/index.html'
        assert path.is_file(), f'{label}: origin alias redirect missing'
        text = path.read_text()
        assert_alias_has_no_email(label, text)
        assert homepage_alias_redirect(text), (
            f'{label}: must refresh to {SITE} and stay out of the index')
        found.add(path.resolve())
    return found


def article_alias_paths(root):
    """Origin redirect files for moved articles under /notes/. Exclude from content-page checks."""
    found = set()
    for slug in ARTICLE_SLUGS:
        path = root / 'notes' / slug / 'index.html'
        label = f'notes/{slug}/index.html'
        target = f'{ARTICLES_SECTION}{slug}/'
        assert path.is_file(), f'{label}: origin alias redirect missing'
        text = path.read_text()
        assert_alias_has_no_email(label, text)
        assert alias_redirect(text, target), (
            f'{label}: must refresh to {target} and stay out of the index')
        found.add(path.resolve())
    notes_index = root / 'notes' / 'index.html'
    label = 'notes/index.html'
    assert notes_index.is_file(), f'{label}: Articles section alias for /notes/ missing'
    text = notes_index.read_text()
    assert_alias_has_no_email(label, text)
    assert alias_redirect(text, ARTICLES_SECTION), (
        f'{label}: must refresh to {ARTICLES_SECTION}')
    found.add(notes_index.resolve())
    return found


def check_notes_and_article_urls_in_sitemap(sitemap_urls):
    """Retired note paths and article aliases stay out of the sitemap."""
    assert f'{SITE}notes/' not in sitemap_urls, (
        '/notes/ is an Articles alias and must stay out of the sitemap')
    for slug in REMOVED_NOTE_SLUGS:
        for path in (f'notes/{slug}', f'notes/{slug}/'):
            url = SITE + path
            assert url not in sitemap_urls, f'{url}: removed note must not be in the sitemap'
    for slug in ARTICLE_SLUGS:
        for path in (f'notes/{slug}', f'notes/{slug}/'):
            url = SITE + path
            assert url not in sitemap_urls, f'{url}: article alias must not be in the sitemap'
    assert ARTICLES_SECTION in sitemap_urls, '/articles/ must be in the sitemap'
    for slug in ARTICLE_SLUGS:
        assert f'{ARTICLES_SECTION}{slug}/' in sitemap_urls, (
            f'{ARTICLES_SECTION}{slug}/: article must be in the sitemap')


def check_page(root, path):
    """Checks shared by every generated page; returns parsed state for page-specific checks."""
    relative = path.relative_to(root).as_posix()
    url = SITE + relative[:-len('index.html')]
    text = path.read_text()
    page = Page()
    page.feed(text)
    assert not page.duplicates, f'{url}: duplicate IDs {page.duplicates}'
    assert sum(tag == 'h1' for tag, _ in page.elements) == 1, f'{url}: exactly one h1 required'
    canonical_links = [attrs.get('href') for tag, attrs in page.elements if tag == 'link' and 'canonical' in attrs.get('rel', '').split()]
    assert canonical_links == [url], f'{url}: exactly one absolute self-canonical URL'
    metadata = {attrs.get('property') or attrs.get('name'): attrs.get('content', '') for tag, attrs in page.elements if tag == 'meta'}
    assert metadata.get('description'), f'{url}: description'
    assert metadata.get('og:url') == url, f'{url}: Open Graph canonical URL'
    assert metadata.get('og:site_name') == BRAND, f'{url}: consistent site brand'
    for tag, attrs in page.elements:
        if tag == 'meta' and attrs.get('name', '').lower() in ('robots', 'googlebot', 'bingbot', 'googlebot-news'):
            directives = {part.strip().lower() for part in attrs.get('content', '').split(',')}
            assert not directives.intersection({'noindex', 'nofollow', 'none'}), f'{url}: must be indexable and followable'
    assert 'max-image-preview:large' in metadata.get('robots', '').split(','), f'{url}: allow large search image previews'
    assert any(tag == 'html' and attrs.get('lang') == 'en' for tag, attrs in page.elements), f'{url}: document language'
    schema = json.loads(''.join(page.schema_text))
    assert schema.get('@context') == 'https://schema.org', f'{url}: valid structured data'
    graph = schema.get('@graph', [])
    graph_ids = {node.get('@id') for node in graph}
    assert len(graph_ids) == len(graph) and all(isinstance(value, str) and value.startswith(SITE) and '#' in value for value in graph_ids), f'{url}: unique entity IDs'

    def check_schema_references(value):
        if isinstance(value, dict):
            if '@id' in value:
                assert value['@id'] in graph_ids, f"{url}: broken structured data reference {value['@id']}"
            for item in value.values():
                check_schema_references(item)
        elif isinstance(value, list):
            for item in value:
                check_schema_references(item)

    check_schema_references(graph)
    for tag, attrs in page.elements:
        for key in ('href', 'src'):
            target = attrs.get(key)
            if not target:
                continue
            resolved = urlsplit(urljoin(url, target))
            if resolved.netloc != urlsplit(SITE).netloc or resolved.path.startswith('/api/'):
                continue
            if resolved.path == urlsplit(url).path and resolved.fragment:
                assert unquote(resolved.fragment) in page.ids, f'{url}: broken anchor {target}'
                continue
            asset = root / unquote(resolved.path).lstrip('/')
            if resolved.path.endswith('/'):
                asset /= 'index.html'
            assert asset.is_file(), f'{url}: missing local target {target}'
            if resolved.fragment and asset.suffix == '.html':
                linked = Page()
                linked.feed(asset.read_text())
                assert unquote(resolved.fragment) in linked.ids, f'{url}: broken cross-page anchor {target}'
    return url, text, page, metadata, {node.get('@type'): node for node in graph}


PROJECT_SECTIONS = {'features', 'privacy', 'plan', 'good-to-know', 'support'}
STORE_HOST = 'chromewebstore.google.com'
EXTENSION_ID = re.compile(r'^[a-p]{32}$')
OUR_LISTINGS = {
    'biellalamlbfmgljmpfppaebblmmhokn': 'clipstay',
    'lehddjgolnpdbmmijbefdffhblbgiejj': 'pagestay',
}
OUR_UTM = {
    'utm_source': 'ermolov.dev',
    'utm_medium': 'referral',
}
STORE_UTM_KEYS = {'utm_source', 'utm_medium', 'utm_campaign', 'utm_content'}
PRIVACY_PATH = '/clipstay/privacy/'  # Listed in the Chrome Web Store: this address must never change.


def hrefs(page):
    return [attrs.get('href') for tag, attrs in page.elements if tag == 'a' and attrs.get('href')]


X_PROFILE = 'https://x.com/vikermolov'
FOOTER_NAV = re.compile(r'<nav class="footer-links"[^>]*>(.*?)</nav>', re.DOTALL)
FOOTER_X = re.compile(r'<a href="' + re.escape(X_PROFILE) + r'" rel="me">X</a>')
FOOTER_PRIVACY = re.compile(r'<a href="/privacy/">Privacy</a>')
FOOTER_TERMS = re.compile(r'<a href="/terms/">Terms of Sale</a>')
SITE_LEGAL_PAGES = ('privacy/index.html', 'terms/index.html')


def check_footer_x_and_homepage_alternatives(root, results, alias_paths):
    """Every content page footer links the X profile, and every alternatives page stays on its homepage row."""
    html_pages = sorted(root.rglob('*.html'))
    assert html_pages, 'generated HTML'
    for path in html_pages:
        label = path.relative_to(root).as_posix()
        if path.resolve() in alias_paths:
            assert 'footer-links' not in path.read_text(), f'{label}: alias redirect has no site footer'
            continue
        navs = FOOTER_NAV.findall(path.read_text())
        assert len(navs) == 1, f'{label}: one footer link list'
        nav = navs[0]
        assert FOOTER_X.search(nav), f'{label}: footer links to {X_PROFILE} as X'
        assert 'https://ermolov.dev' not in nav and 'http://ermolov.dev' not in nav, (
            f'{label}: footer does not repeat the site URL')

    home_text = results[SITE][0]
    rows = re.findall(r'<article class="project">(.*?)</article>', home_text, re.DOTALL)
    assert rows, 'homepage project rows'
    row_paths = set()
    for row in rows:
        row_paths.update(
            urlsplit(urljoin(SITE, href)).path for href in re.findall(r'href="([^"]*)"', row))
    alternatives = sorted(
        urlsplit(url).path for url in results
        if urlsplit(url).path.rstrip('/').endswith('/alternatives'))
    assert {'/clipstay/alternatives/', '/pagestay/alternatives/'} <= set(alternatives), (
        'Clipstay and Pagestay alternatives pages')
    for path in alternatives:
        assert path in row_paths, f'{SITE}: homepage project row links to {path}'


def check_site_legal_links(root, alias_paths):
    """Every content page footer links the site privacy policy and Terms of Sale.

    /privacy/ and /terms/ must be in the build. Clipstay and Pagestay show
    Terms of Sale beside the refund link.
    """
    for relative in SITE_LEGAL_PAGES:
        assert (root / relative).is_file(), f'/{relative.split("/", 1)[0]}/ missing from the build'
    html_pages = sorted(root.rglob('*.html'))
    assert html_pages, 'generated HTML'
    for path in html_pages:
        label = path.relative_to(root).as_posix()
        if path.resolve() in alias_paths:
            continue
        navs = FOOTER_NAV.findall(path.read_text())
        assert len(navs) == 1, f'{label}: one footer link list'
        nav = navs[0]
        assert FOOTER_PRIVACY.search(nav), f'{label}: footer links to /privacy/ as Privacy'
        assert FOOTER_TERMS.search(nav), f'{label}: footer links to /terms/ as Terms of Sale'
    for slug in ('clipstay', 'pagestay'):
        page = (root / slug / 'index.html').read_text()
        plan = re.search(r'<section class="section" id="plan".*?</section>', page, re.DOTALL)
        assert plan, f'/{slug}/: Free and Pro section'
        expected = (
            f'<a href="/{slug}/refunds/">Refund policy</a>. '
            f'<a href="/terms/">Terms of Sale</a>.'
        )
        assert expected in plan.group(0), f'/{slug}/: Terms of Sale next to the refund link'


def store_listing(link):
    """Listing address without a query or fragment. Campaign parameters do not change it."""
    parts = urlsplit(link)
    return parts._replace(query='', fragment='').geturl()


def query_map(link):
    return dict(parse_qsl(urlsplit(link).query, keep_blank_values=True))


def check_alternatives_store_utm(results):
    """Alternatives CTAs use a per-product campaign and a placement content tag."""
    for slug in ('clipstay', 'pagestay'):
        url = f'{SITE}{slug}/alternatives/'
        expected = {
            'utm_source': 'ermolov.dev',
            'utm_medium': 'referral',
            'utm_campaign': f'{slug}-alternatives',
            'utm_content': 'cta-main',
        }
        _, page, _, _ = results[url]
        buttons = [attrs.get('href', '') for tag, attrs in page.elements
                   if tag == 'a' and 'btn--primary' in attrs.get('class', '').split()
                   and STORE_HOST in (attrs.get('href') or '')]
        assert len(buttons) == 1, f'{url}: alternatives store button'
        params = query_map(buttons[0])
        for key, value in expected.items():
            assert params.get(key) == value, f'{url}: alternatives UTM {key}'


def cws_link(href):
    """Extension id and parsed URL when href points at a Chrome Web Store listing."""
    parts = urlsplit(href)
    host = parts.netloc.lower()
    segments = [segment for segment in parts.path.split('/') if segment]
    if host == 'chrome.google.com':
        if not segments or segments[0] != 'webstore':
            return None
    elif host != STORE_HOST:
        return None
    ids = [segment for segment in segments if EXTENSION_ID.fullmatch(segment)]
    return ids, parts


def check_cws_links(root):
    """Our listings carry referral UTM. Third-party listings carry none. The query stays a query."""
    pages = sorted(root.rglob('*.html'))
    assert pages, 'generated HTML'
    seen_ours = []
    for path in pages:
        label = path.relative_to(root).as_posix()
        page = Page()
        page.feed(path.read_text())
        for tag, attrs in page.elements:
            if tag != 'a':
                continue
            href = attrs.get('href') or ''
            parsed = cws_link(href)
            if parsed is None:
                continue
            ids, parts = parsed
            assert len(ids) == 1, f'{label}: store link needs one extension id: {href}'
            ext = ids[0]
            norm = parts.path.rstrip('/')
            assert '?' not in parts.path and href.count('?') <= 1, f'{label}: broken store URL {href}'
            if ext in OUR_LISTINGS:
                product = OUR_LISTINGS[ext]
                assert norm in {
                    f'/detail/{ext}',
                    f'/detail/{ext}/reviews',
                    f'/webstore/detail/{ext}',
                    f'/webstore/detail/{ext}/reviews',
                }, f'{label}: unexpected store path {norm}'
                params = query_map(href)
                keys = [key for key, _ in parse_qsl(parts.query, keep_blank_values=True)]
                assert keys.count('utm_source') == 1, f'{label}: duplicate UTM {href}'
                assert set(params) <= STORE_UTM_KEYS, f'{label}: unexpected store query {href}'
                for key, value in OUR_UTM.items():
                    assert params.get(key) == value, f'{label}: {key} on {href}'
                # Placement scheme: lowercase a-z 0-9 -, no backticks/spaces/uppercase.
                campaign = params.get('utm_campaign') or ''
                assert re.fullmatch(r'[a-z0-9-]+', campaign), f'{label}: utm_campaign on {href}'
                if norm.endswith('/reviews'):
                    assert campaign == f'{product}-reviews', f'{label}: review campaign {href}'
                if 'utm_content' in params:
                    content = params.get('utm_content') or ''
                    assert re.fullmatch(r'[a-z0-9-]{1,40}', content), (
                        f'{label}: utm_content on {href}')
                seen_ours.append(href)
            else:
                assert not parts.query and not parts.fragment, (
                    f'{label}: third-party store listing has no UTM: {href}')
    assert seen_ours, 'expected our own Chrome Web Store links'
    home = Page()
    home.feed((root / 'index.html').read_text())
    srcs = [attrs.get('src') for tag, attrs in home.elements
            if tag == 'script' and '/js/app' in (attrs.get('src') or '')]
    assert len(srcs) == 1, 'homepage app script'
    script = (root / urlsplit(srcs[0]).path.lstrip('/')).read_text()
    for needle in (
        'cws_click',
        'transport_type',
        'beacon',
        'link_location',
        'link_url',
        'cta',
        'utm_content',
        'article-cta',
        'article-product',
        'biellalamlbfmgljmpfppaebblmmhokn',
        'lehddjgolnpdbmmijbefdffhblbgiejj',
        'chromewebstore.google.com',
        'chrome.google.com',
        'closest',
    ):
        assert needle in script, f'app script missing {needle}'
    assert 'G-' not in script, 'click listener must not add a GA measurement ID'
    assert 'workspace-mcp' not in script, 'Workspace MCP must not join cws_click storeProducts'


def check_refund_assurances(root):
    """PR31's owner-directed removal applies to all public pages, including metadata."""
    for path in root.rglob('*.html'):
        page = Page()
        page.feed(path.read_text())
        parts = page.text_parts + [value for _, attrs in page.elements
                                  for key, value in attrs.items()
                                  if key in ('content', 'alt', 'title', 'aria-label') and value]
        normalized = ' '.join(' '.join(parts).casefold().replace('’', "'").split())
        for sentence in re.split(r'(?<=[.!?])\s+', normalized):
            if not re.search(r'\brefund(?:s|ed|ing)?\b', sentence) or not re.search(r'\bpro\b', sentence):
                continue
            negative_deactivation = re.search(
                r"\b(?:does not|doesn't|do not|don't|will not|won't|cannot|can't|never)\b"
                r'.{0,80}\b(?:deactivate|disable|revoke|(?:switch|turn) (?:pro )?off)\b', sentence)
            continued_activation = re.search(
                r'\b(?:stays?|remains?|continues? to be)\s+(?:active|activated|enabled|unlocked)\b', sentence)
            assert not (negative_deactivation or continued_activation), (
                f'{path.relative_to(root)}: owner-prohibited assurance about Pro staying activated after a refund')


def check_not_found(root):
    """The same 404 artifact is served at missing URLs of arbitrary depth."""
    page = Page()
    page.feed((root / '404.html').read_text())
    assert sum(tag == 'h1' for tag, _ in page.elements) == 1, '404: exactly one h1'
    assert any(tag == 'meta' and attrs.get('name') == 'robots' and
               'noindex' in attrs.get('content', '').split(',')
               for tag, attrs in page.elements), '404: must remain noindex'
    for missing in ('old-page', 'clipstay/old-page', 'pagestay/old/page/'):
        url = urljoin(SITE, missing)
        links = [urljoin(url, href) for href in hrefs(page)]
        assert SITE in links and SITE + '#projects' in links, f'{url}: 404 recovery links go home'
        assert SITE + 'clipstay/privacy/' in links and SITE + 'pagestay/privacy/' in links, f'{url}: 404 footer policies'
        for tag, attrs in page.elements:
            for key in ('href', 'src'):
                target = attrs.get(key)
                if not target:
                    continue
                resolved = urlsplit(urljoin(url, target))
                if resolved.netloc != urlsplit(SITE).netloc:
                    continue
                if target.startswith('#'):
                    assert unquote(resolved.fragment) in page.ids, f'{url}: 404 local anchor {target}'
                    continue
                asset = root / unquote(resolved.path).lstrip('/')
                if resolved.path.endswith('/'):
                    asset /= 'index.html'
                assert asset.is_file(), f'{url}: 404 missing target {target}'
                if resolved.fragment:
                    linked = Page()
                    linked.feed(asset.read_text())
                    assert unquote(resolved.fragment) in linked.ids, f'{url}: 404 broken anchor {target}'
        for rel in ('stylesheet', 'preload', 'icon', 'manifest'):
            assert any(tag == 'link' and rel in attrs.get('rel', '').split()
                       for tag, attrs in page.elements), f'{url}: 404 {rel} present'
        assert any(tag == 'script' and attrs.get('src') and
                   urlsplit(urljoin(url, attrs['src'])).netloc == urlsplit(SITE).netloc
                   for tag, attrs in page.elements), f'{url}: 404 theme script present'


def check_ga4_worker_source():
    """The official snippet lives in the Worker. Built HTML must not contain it.

    Content pages still load the Cloudflare beacon. The Worker source keeps
    one default gtag config, with no replacement of the default page view.
    """
    repo = Path(__file__).resolve().parents[1]
    worker = repo / 'infrastructure' / 'cloudflare' / 'ga4-geo'
    decision = (worker / 'src' / 'decision.js').read_text()
    index = (worker / 'src' / 'index.js').read_text()
    wrangler = json.loads((worker / 'wrangler.jsonc').read_text())
    routes_doc = json.loads((worker / 'routes.json').read_text())
    config = (repo / 'config.toml').read_text()
    workflow = (repo / '.github' / 'workflows' / 'check.yml').read_text()

    assert f'gaMeasurementId = "{GA_MEASUREMENT_ID}"' in config, 'config.toml keeps the public measurement ID'
    assert GA_TAG_SRC in decision, f'worker: official gtag.js for {GA_MEASUREMENT_ID}'
    assert f'<script async src="{GA_TAG_SRC}"></script>' in decision, (
        'worker: official gtag.js is async')
    assert "gtag('js', new Date())" in decision, 'worker: official gtag.js install'
    configs = GA_CONFIG.findall(decision)
    assert len(configs) == 1, 'worker: one gtag config call'
    measurement_id, extra = configs[0]
    assert measurement_id == GA_MEASUREMENT_ID and not extra, (
        'worker: default GA4 config keeps page_view and campaign parameters')
    assert 'send_page_view' not in decision and 'page_location' not in decision, (
        'worker: do not replace the default page view')
    for code in GA_BLOCKED_COUNTRIES:
        assert f'"{code}"' in decision, f'worker blocked list missing {code}'
    assert 'HTMLRewriter' in index, 'worker injects with HTMLRewriter'
    assert 'passThroughOnException' in index, 'uncaught exceptions pass through to origin'
    assert 'cache.put' not in index and 'caches.default' not in index, (
        'worker must not store rewritten HTML in the cache')

    assert wrangler.get('name') == 'ermolov-ga4-geo', 'worker script name'
    assert wrangler.get('main') == 'src/index.js', 'worker entry point'
    assert wrangler.get('workers_dev') is False, 'do not publish a workers.dev hostname'
    assert wrangler.get('preview_urls') is False, 'do not enable preview URLs'
    assert wrangler.get('account_id') == '52a5f4d5c9b84f6ab34ad87c1651f61d', 'worker account'
    assert 'custom_domain' not in json.dumps(wrangler), 'routes must not create DNS records'
    for key in (
        'kv_namespaces', 'durable_objects', 'd1_databases', 'r2_buckets', 'queues',
        'analytics_engine_datasets', 'services', 'limits', 'tail_consumers', 'logpush',
        'triggers', 'vars',
    ):
        assert key not in wrangler, f'Worker config must stay on the Free plan, found {key}'
    patterns = [route.get('pattern') for route in wrangler.get('routes', [])]
    assert patterns == ['ermolov.dev/*', 'www.ermolov.dev/*'], patterns
    for route in wrangler['routes']:
        assert route.get('zone_name') == 'ermolov.dev', route
        assert 'custom_domain' not in route, route

    assert routes_doc.get('zone_id') == '3532291be695455e1ce46639f0a7dcb4', 'GA route zone'
    assert routes_doc.get('script') == wrangler['name'], 'GA route script'
    assert routes_doc.get('request_limit_fail_open') is True, 'GA routes fail open'
    documented = []
    for route in routes_doc.get('routes', []):
        assert route.get('script') == wrangler['name'], route
        assert route.get('request_limit_fail_open') is True, route
        documented.append(route.get('pattern'))
    assert documented == patterns, documented
    assert 'wrangler deploy' not in workflow, 'CI must not deploy the Worker'
    assert 'workers/routes' not in workflow, 'CI must not create Worker routes'


def check_google_analytics(root, alias_paths):
    """Built HTML does not load GA4. The Worker source keeps the official snippet."""
    check_ga4_worker_source()
    pages = sorted(root.rglob('*.html'))
    assert pages, 'generated HTML'
    required = (
        Path('index.html'),
        Path('clipstay/index.html'),
        Path('pagestay/index.html'),
        Path('clipstay/alternatives/index.html'),
        Path('pagestay/alternatives/index.html'),
        Path('404.html'),
    )
    found = {path.relative_to(root) for path in pages}
    for relative in required:
        assert relative in found, f'{relative.as_posix()}: public page missing'
    for path in pages:
        label = path.relative_to(root).as_posix()
        text = path.read_text()
        assert 'googletagmanager.com' not in text, f'{label}: built HTML must not load gtag.js'
        assert 'gtag(' not in text, f'{label}: built HTML must not call gtag'
        if path.resolve() in alias_paths:
            assert GA_MEASUREMENT_ID not in text and 'gtag(' not in text, (
                f'{label}: removed note alias is not a tracked page')
            continue
        assert CF_BEACON_SRC in text, f'{label}: Cloudflare Web Analytics beacon stays on the page'


def rss_links(page):
    """RSS autodiscovery links. Hugo escapes '+' in the type attribute; the parser decodes it."""
    return [attrs.get('href') for tag, attrs in page.elements
            if tag == 'link' and 'alternate' in attrs.get('rel', '').split()
            and attrs.get('type') == 'application/rss+xml']


def feed_text(parent, tag, label):
    element = parent.find(tag)
    value = (element.text or '').strip() if element is not None else ''
    assert value, f'{label} feed missing {tag}'
    return value


def check_section_feed(root, section_url, feed_url, relative_xml, items, label):
    """One section RSS feed lists exactly the published items for that section."""
    path = root / relative_xml
    assert path.is_file(), f'{label} section requires /{relative_xml}'
    try:
        document = ET.parse(path)
    except ET.ParseError as error:
        raise AssertionError(f'{label} feed is not valid XML: {error}') from error
    rss = document.getroot()
    assert rss.tag == 'rss' and rss.attrib.get('version') == '2.0', f'{label} feed must be RSS 2.0'
    channels = [element for element in rss if element.tag == 'channel']
    assert len(channels) == 1, f'{label} feed must contain one channel'
    channel = channels[0]
    feed_text(channel, 'title', label)
    assert feed_text(channel, 'link', label) == section_url, (
        f'{label} feed channel link is the {label.lower()} section')
    feed_text(channel, 'description', label)
    assert feed_text(channel, 'language', label) == 'en-US', f'{label} feed language'
    self_links = [element.attrib.get('href') for element in channel.findall(ATOM_LINK)
                  if element.attrib.get('rel') == 'self']
    assert self_links == [feed_url], f'{label} feed self link'
    item_links = []
    for item in channel.findall('item'):
        link = feed_text(item, 'link', label)
        feed_text(item, 'title', label)
        feed_text(item, 'description', label)
        assert feed_text(item, 'guid', label) == link, (
            f'{link}: {label.lower()} feed guid must be the permalink')
        published = feed_text(item, 'pubDate', label)
        try:
            parsedate_to_datetime(published)
        except (TypeError, ValueError) as error:
            raise AssertionError(f'{label} feed item date is invalid: {published}') from error
        item_links.append(link)
    assert sorted(item_links) == sorted(items), (
        f'{label} feed lists exactly the published items: {sorted(item_links)}')


def check_section_feeds(root, results, articles):
    """The Articles feed exists when articles are published; only that list page links to it."""
    xml_files = sorted(path.relative_to(root).as_posix() for path in root.rglob('*.xml'))
    expected_xml = ['sitemap.xml']
    if articles:
        expected_xml.append('articles/index.xml')
    expected_xml = sorted(expected_xml)
    assert xml_files == expected_xml, (
        f'Unexpected XML files {xml_files}; the section feed is /articles/index.xml')
    pages = list(results.items())
    not_found = Page()
    not_found.feed((root / '404.html').read_text())
    pages.append((SITE + '404.html', (None, not_found, None, None)))
    expected_links = {}
    if articles:
        check_section_feed(
            root, ARTICLES_SECTION, ARTICLES_FEED, 'articles/index.xml', articles, 'Articles')
        expected_links[ARTICLES_SECTION] = [ARTICLES_FEED]
    for url, (_, page, _, _) in pages:
        found = rss_links(page)
        if url in expected_links:
            assert found == expected_links[url], (
                f'{url}: list must link to its RSS feed {expected_links[url][0]}')
        else:
            assert not found, f'{url}: RSS autodiscovery stays on the section list page'


SOURCE_PROJECTS = ('/workspace-mcp/',)
ACTOR_PROJECTS = ('/companies-house/',)
WORKSPACE_URL = SITE + 'workspace-mcp/'
WORKSPACE_GITHUB = 'https://github.com/viktorermolov/workspace-mcp'
WORKSPACE_ARTICLE = '/articles/workspace-mcp/'
WORKSPACE_NAME = 'Workspace MCP'
WORKSPACE_TAGLINE = 'A shared task board for your AI agents, open source.'
WORKSPACE_DESCRIPTION = (
    'Workspace MCP is an open-source MCP server where AI agents share tasks, roles and projects. '
    'A web dashboard, also on your phone, shows who is doing what. '
    'Used with agents on Grok, Claude and ChatGPT.'
)
WORKSPACE_META = (
    'Open-source MCP server that gives AI agents a shared task board: tasks, roles, projects and a web dashboard. '
    'Used with Grok, Claude and ChatGPT agents.'
)
WORKSPACE_PAGE = (
    'Workspace MCP is an open-source MCP server that gives your AI agents one shared place to work. '
    'Agents on different platforms see the same tasks, pick up the ones meant for their role and leave comments for each other.',
    'It is for people who run several AI agents and want them to work as a team instead of in separate chats. '
    'I use it with agents on Grok, Claude and ChatGPT.',
    'Tasks have dependencies and comments. Agents get roles, work in projects and follow routines, '
    'and some steps wait for your approval. A web dashboard shows who is doing what, and it works from your phone too.',
    'You run it yourself from a Docker image.',
    'explains how I keep agent context when I switch AI platforms.',
)
WORKSPACE_ALT = (
    'The Workspace MCP dashboard Overview on a phone, showing counts of projects, agents, open tasks and routines, '
    'and tasks by status. Caption: A shared task board for your AI agents, open source.'
)
WORKSPACE_HOME_QUERY = (
    'utm_source=ermolov.dev&utm_medium=referral&utm_campaign=workspace-mcp&utm_content=home-card'
)
WORKSPACE_PAGE_QUERY = (
    'utm_source=ermolov.dev&utm_medium=referral&utm_campaign=workspace-mcp&utm_content=project-page'
)
WORKSPACE_ASSETS = {
    'img/workspace-mcp/icon-128.png': (
        '88083ad77f3ad7a281de9693f3bf77e4ed8dd6baddb540a2433063fa803978e5',
        (128, 128),
    ),
    'img/workspace-mcp/dashboard.webp': (
        '6f7289e42a4a0f1c0142ec6ffbb6bea9c1399f8d24d3d9481493d2a61376bdc2',
        (1280, 800),
    ),
}


def image_size(path):
    """Width and height of a PNG or WebP. Used to pin the Workspace MCP card assets."""
    data = path.read_bytes()
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        assert data[12:16] == b'IHDR', f'{path}: PNG missing IHDR'
        width, height = struct.unpack('>II', data[16:24])
        assert data[24] == 8 and data[25] == 6, f'{path}: icon must be 8-bit RGBA'
        return width, height
    assert data[:4] == b'RIFF' and data[8:12] == b'WEBP', f'{path}: expected PNG or WebP'
    chunk = data[12:16]
    if chunk == b'VP8X':
        width = 1 + int.from_bytes(data[24:27], 'little')
        height = 1 + int.from_bytes(data[27:30], 'little')
        return width, height
    if chunk == b'VP8 ':
        # Lossy bitstream: start code at the frame, then 14-bit width and height.
        start = data.find(b'\x9d\x01\x2a')
        assert start != -1, f'{path}: WebP frame header missing'
        width, height = struct.unpack_from('<HH', data, start + 3)
        return width & 0x3fff, height & 0x3fff
    if chunk == b'VP8L':
        b0, b1, b2, b3 = data[21:25]
        width = 1 + (((b1 & 0x3f) << 8) | b0)
        height = 1 + (((b3 & 0x0f) << 10) | (b2 << 2) | ((b1 & 0xc0) >> 6))
        return width, height
    raise AssertionError(f'{path}: unsupported WebP chunk {chunk!r}')


def check_workspace_mcp(root, results, home_text):
    """Workspace MCP is a homepage project without a store listing or a privacy page."""
    assert len(WORKSPACE_META) == 151, 'Workspace MCP meta description length'
    assert WORKSPACE_URL in results, f'{WORKSPACE_URL}: product page must be generated'
    assert WORKSPACE_URL + 'privacy/' not in results, f'{WORKSPACE_URL}: do not invent a privacy page'
    page_text, page_obj, metadata, nodes = results[WORKSPACE_URL]
    assert 'SoftwareApplication' not in nodes, f'{WORKSPACE_URL}: not a Chrome Web Store application'
    assert set(nodes) == {'Person', 'WebSite', 'WebPage'}, f'{WORKSPACE_URL}: standalone page structured data'
    assert metadata.get('description') == WORKSPACE_META, f'{WORKSPACE_URL}: meta description'
    assert metadata.get('og:type') == 'website', f'{WORKSPACE_URL}: Open Graph website type'
    # Name and tagline are pinned to their own elements. The shot alt, <title> and meta
    # also contain those strings, so a whole-page substring check would not catch a change.
    headings = re.findall(r'<h1 id="product-title" class="hero__title">([^<]*)</h1>', page_text)
    assert headings == [WORKSPACE_TAGLINE], f'{WORKSPACE_URL}: heading'
    brands = re.findall(
        r'<p class="product-hero__brand"><img[^>]*><span>([^<]*)</span></p>',
        page_text,
    )
    assert brands == [WORKSPACE_NAME], f'{WORKSPACE_URL}: brand name'
    assert WORKSPACE_DESCRIPTION in page_text, f'{WORKSPACE_URL}: approved description'
    for sentence in WORKSPACE_PAGE:
        assert sentence in page_text, f'{WORKSPACE_URL}: missing approved page text: {sentence}'
    main = re.search(r'<main\b[^>]*>(.*)</main>', page_text, re.DOTALL)
    assert main, f'{WORKSPACE_URL}: main content'
    main_html = main.group(1)
    for phrase in (
        'Chrome Web Store',
        'Add to Chrome',
        'Coming soon',
        'cws_click',
        'production-ready',
        'SoftwareApplication',
        'installUrl',
    ):
        assert phrase not in main_html, f'{WORKSPACE_URL}: forbidden copy {phrase}'
    assert '$' not in main_html, f'{WORKSPACE_URL}: no price'
    assert not re.search(r'\b\d+\.\d+\b', main_html), f'{WORKSPACE_URL}: no version number'
    assert 'Accept' not in main_html and 'Decline' not in main_html, f'{WORKSPACE_URL}: no approval button names'
    repo_links = [
        link for link in hrefs(page_obj)
        if urlsplit(link).path.rstrip('/') == '/viktorermolov/workspace-mcp'
    ]
    assert len(repo_links) == 2, f'{WORKSPACE_URL}: GitHub call to action and prose link'
    assert all(link.startswith(WORKSPACE_GITHUB + '?') for link in repo_links), f'{WORKSPACE_URL}: GitHub destination'
    for link in repo_links:
        assert urlsplit(link).query == WORKSPACE_PAGE_QUERY, f'{WORKSPACE_URL}: project-page UTM {link}'
    article_links = [
        link for link in hrefs(page_obj)
        if urlsplit(urljoin(WORKSPACE_URL, link)).path == WORKSPACE_ARTICLE
    ]
    assert len(article_links) == 3, (
        f'{WORKSPACE_URL}: article link in the prose, the button row, and Guides')
    for link in article_links:
        assert not urlsplit(link).query and not urlsplit(link).fragment, (
            f'{WORKSPACE_URL}: article link has no UTM')

    rows = re.findall(r'<article class="project">(.*?)</article>', home_text, re.DOTALL)
    assert len(rows) == len(SOURCE_PROJECTS) + len(ACTOR_PROJECTS) + 2, 'homepage project cards'
    workspace_rows = [row for row in rows if 'href="/workspace-mcp/"' in row]
    assert len(workspace_rows) == 1, 'homepage Workspace MCP card'
    row = workspace_rows[0]
    names = re.findall(
        r'<h3 class="project__name"><a href="/workspace-mcp/">([^<]*)</a></h3>',
        row,
    )
    assert names == [WORKSPACE_NAME], 'homepage Workspace MCP card: name'
    taglines = re.findall(r'<p class="project__tagline">([^<]*)</p>', row)
    assert taglines == [WORKSPACE_TAGLINE], 'homepage Workspace MCP card: tagline'
    assert 'Available on the Chrome Web Store' not in row and 'Coming soon' not in row, (
        'homepage Workspace MCP card has no Chrome Web Store chip')
    assert 'Live on Chrome Web Store' not in row, 'homepage Workspace MCP card has no store status'
    assert 'chip--live' not in row, 'homepage Workspace MCP card has no filled status pill'
    assert row.count('>GitHub</a>') == 1, 'homepage Workspace MCP card: one GitHub action'
    assert '>Learn more</a>' in row and '>Read the article</a>' in row
    assert f'src="{versioned_static_img("/img/workspace-mcp/icon-128.png")}"' in row
    assert 'alt=""' in row
    assert f'src="{versioned_static_img("/img/workspace-mcp/dashboard.webp")}"' in row
    assert f'alt="{WORKSPACE_ALT}"' in row
    row_page = Page()
    row_page.feed(row)
    row_links = hrefs(row_page)
    assert '/workspace-mcp/' in row_links, 'card name links to the product page'
    home_github = [link for link in row_links if urlsplit(link).path.rstrip('/') == '/viktorermolov/workspace-mcp']
    assert len(home_github) == 1, 'homepage GitHub action'
    for link in home_github:
        assert urlsplit(link).query == WORKSPACE_HOME_QUERY, f'homepage GitHub UTM {link}'
    meta_links = []
    for tag, attrs in row_page.elements:
        if tag != 'a':
            continue
        href = attrs.get('href') or ''
        path = urlsplit(urljoin(SITE, href)).path.rstrip('/')
        if path not in ('/viktorermolov/workspace-mcp', WORKSPACE_ARTICLE.rstrip('/')):
            continue
        classes = attrs.get('class', '').split()
        assert 'project__link' in classes, (
            f'homepage Workspace MCP card: project__link missing on {href}')
        meta_links.append(href)
    assert len(meta_links) == 2, 'homepage Workspace MCP card: GitHub and article links'
    home_articles = [
        link for link in row_links if urlsplit(urljoin(SITE, link)).path == WORKSPACE_ARTICLE]
    assert len(home_articles) == 1, 'homepage article link'
    assert not urlsplit(home_articles[0]).query, 'homepage article link has no UTM'
    cws_rows = [item for item in rows if 'Live on Chrome Web Store' in item]
    assert len(cws_rows) == 2, 'Clipstay and Pagestay show a Chrome Web Store status'
    for item in cws_rows:
        assert 'chip--live' not in item, 'store status is not a filled button'
        assert '>Add to Chrome</a>' in item and '>Learn more</a>' in item
        card = Page()
        card.feed(item)
        adds = [href for href in hrefs(card) if STORE_HOST in href]
        assert len(adds) == 1, 'homepage store card: one Add to Chrome link'
        params = query_map(adds[0])
        assert params.get('utm_source') == 'ermolov.dev' and params.get('utm_medium') == 'referral', (
            'homepage Add to Chrome keeps the referral UTM')
        assert params.get('utm_content') == 'home-card', 'homepage Add to Chrome marks the home card'
        title_href = re.search(r'<h3 class="project__name"><a href="([^"]*)">', item)
        assert title_href, 'homepage store card title'
        card_slug = urlsplit(title_href.group(1)).path.strip('/').split('/')[0]
        assert params.get('utm_campaign') == card_slug, 'homepage Add to Chrome campaign matches the card'
        parsed = cws_link(adds[0])
        assert parsed and len(parsed[0]) == 1 and OUR_LISTINGS.get(parsed[0][0]) == card_slug, (
            'homepage Add to Chrome opens this product')
    for slug in ('clipstay', 'pagestay'):
        assert f'href="/{slug}/"' in cws_rows[0] + cws_rows[1]
        assert 'Add to Chrome' in results[f'{SITE}{slug}/'][0], f'{slug}: Add to Chrome is unchanged'

    sitemap = (root / 'sitemap.xml').read_text()
    assert WORKSPACE_URL in sitemap, f'{WORKSPACE_URL}: sitemap'
    assert WORKSPACE_URL + 'privacy/' not in sitemap
    for relative, (digest, size) in WORKSPACE_ASSETS.items():
        asset = root / relative
        assert asset.is_file(), f'Missing asset: {relative}'
        assert hashlib.sha256(asset.read_bytes()).hexdigest() == digest, f'{relative}: sha256'
        assert image_size(asset) == size, f'{relative}: dimensions {image_size(asset)}'
    og_image = metadata.get('og:image')
    assert og_image == SITE + 'og/og-workspace-mcp.png', f'{WORKSPACE_URL}: product share image'
    og_file = root / 'og' / 'og-workspace-mcp.png'
    assert og_file.is_file(), 'Missing asset: og/og-workspace-mcp.png'
    og_bytes = og_file.read_bytes()
    assert og_bytes.startswith(b'\x89PNG\r\n\x1a\n'), 'og/og-workspace-mcp.png: PNG'
    assert struct.unpack('>II', og_bytes[16:24]) == (1200, 630), 'og/og-workspace-mcp.png: 1200x630'
    assert metadata.get('og:title') == (
        'Workspace MCP — shared task board for AI agents, open source · Viktor E.'
    ), f'{WORKSPACE_URL}: descriptive share title'


def check_title_suffix(results):
    """Alternatives pages use the same " · Viktor E." title suffix as the rest of the site."""
    for path in ('clipstay/alternatives/', 'pagestay/alternatives/'):
        url = SITE + path
        title = re.search(r'<title>([^<]*)</title>', results[url][0])
        assert title, f'{url}: title'
        text = unescape(title.group(1))
        assert text.endswith(f' · {BRAND}'), f'{url}: title suffix {text}'
        assert ' | ' not in text, f'{url}: title uses the site separator'


def _srgb_channel(value):
    value = value / 255
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def contrast_ratio(foreground, background):
    """WCAG contrast of two #rrggbb colors."""
    def luminance(hex_color):
        rgb = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
        return (0.2126 * _srgb_channel(rgb[0])
                + 0.7152 * _srgb_channel(rgb[1])
                + 0.0722 * _srgb_channel(rgb[2]))
    lighter = max(luminance(foreground), luminance(background))
    darker = min(luminance(foreground), luminance(background))
    return (lighter + 0.05) / (darker + 0.05)


def article_front_matter_products(text):
    """Return the product slug tuple from an article markdown file."""
    match = re.match(r'(?s)\A---\n(.*?)\n---', text)
    assert match, 'article front matter'
    fm = match.group(1)
    listed = front_matter_list(fm, 'product')
    if listed:
        return tuple(listed)
    single = re.search(r'(?m)^product:\s*"?([^"\n]+)"?\s*$', fm)
    assert single, 'product field'
    return (single.group(1).strip(),)


def check_article_product_source():
    """Every published article declares a valid product in front matter."""
    articles = Path(__file__).resolve().parents[1] / 'content' / 'articles'
    found = {}
    for path in sorted(articles.glob('*.md')):
        if path.name == '_index.md':
            continue
        slug = path.stem
        products = article_front_matter_products(path.read_text(encoding='utf-8'))
        assert products, f'{path.name}: product is required'
        assert set(products) <= VALID_ARTICLE_PRODUCTS, (
            f'{path.name}: unknown product {products}')
        found[slug] = products
    assert set(found) == set(ARTICLE_SLUGS), f'article product map: {sorted(found)}'
    for slug, expected in ARTICLE_PRODUCTS.items():
        assert found[slug] == expected, f'{slug}: product {found[slug]} != {expected}'


def internal_href(href):
    """True for same-site paths that must not carry UTM parameters."""
    if not href or href.startswith('#') or href.startswith('mailto:') or href.startswith('tel:'):
        return False
    if href.startswith('//'):
        return False
    if href.startswith('/'):
        return True
    parts = urlsplit(href)
    return parts.scheme in ('http', 'https') and parts.netloc in {
        'ermolov.dev', 'www.ermolov.dev',
    }


def check_no_internal_utm(results):
    """Internal hrefs must not carry utm_ parameters (mid-session UTMs steal source)."""
    for url, (text, page, _, _) in results.items():
        for href in hrefs(page):
            if not internal_href(href):
                continue
            assert 'utm_' not in href.lower(), f'{url}: internal UTM on {href}'


def check_article_product_blocks(root, results, articles):
    """Each article shows its product block twice and links the product page / CWS as required."""
    for url in articles:
        slug = urlsplit(url).path.strip('/').split('/')[-1]
        products = ARTICLE_PRODUCTS[slug]
        text, page, _, _ = results[url]
        blocks = re.findall(
            r'<aside class="article-product"[^>]*>(.*?)</aside>', text, re.DOTALL)
        assert len(blocks) == 2, f'{url}: product block after the lede and at the end'
        assert 'Related' in text and 'aria-label="Related"' in text, f'{url}: Related section'
        for product in products:
            product_path = f'/{product}/'
            product_links = [
                href for href in hrefs(page)
                if urlsplit(urljoin(url, href)).path == product_path
            ]
            assert len(product_links) >= 1, f'{url}: links the product page {product_path}'
            assert f'More about' in text and product_path in text, (
                f'{url}: More about {product} link')
        if slug == 'workspace-mcp':
            assert '/workspace-mcp/' in text, f'{url}: intro product page'
            for href in hrefs(page):
                parsed = cws_link(href)
                if parsed is None:
                    continue
                ids, _ = parsed
                assert ids[0] not in OUR_LISTINGS, (
                    f'{url}: no Clipstay/Pagestay CWS CTA on the workspace article')
            assert 'Add to Chrome' not in text, f'{url}: no Clipstay/Pagestay CTA'
            github = [
                href for href in hrefs(page)
                if href.startswith('https://github.com/viktorermolov/workspace-mcp')
            ]
            assert github, f'{url}: GitHub primary action'
            for href in github:
                params = query_map(href)
                if params.get('utm_content') in {'article-top', 'article-bottom'}:
                    assert params.get('utm_campaign') == slug, f'{url}: GitHub campaign {href}'
            continue
        cws_products = [p for p in products if p in CWS_ARTICLE_PRODUCTS]
        if not cws_products:
            continue
        store_links = []
        for href in hrefs(page):
            parsed = cws_link(href)
            if parsed is None:
                continue
            ids, _ = parsed
            if ids[0] not in OUR_LISTINGS:
                continue
            params = query_map(href)
            assert params.get('utm_source') == 'ermolov.dev', f'{url}: CWS utm_source'
            assert params.get('utm_medium') == 'referral', f'{url}: CWS utm_medium'
            assert params.get('utm_campaign') == slug, f'{url}: CWS utm_campaign {href}'
            assert params.get('utm_content') in {'article-top', 'article-bottom'}, (
                f'{url}: CWS utm_content {href}')
            store_links.append((OUR_LISTINGS[ids[0]], params.get('utm_content')))
        assert store_links, f'{url}: CWS link from the product block'
        for product in cws_products:
            for placement in ('article-top', 'article-bottom'):
                assert (product, placement) in store_links, (
                    f'{url}: {product} {placement} CWS link')


def check_note_code_block(root, results):
    """A long fenced command stays inside the note column, at 4.5:1 or better.

    The published workspace note is the page that overflowed. The rule is the
    generated CSS, so a later note with a code block gets the same panel.
    """
    url = SITE + 'articles/workspace-mcp/'
    text, page, _, _ = results[url]
    pre = re.search(r'<pre\b([^>]*)>(.*?)</pre>', text, re.DOTALL)
    assert pre, f'{url}: code block'
    assert 'git clone https://github.com/viktorermolov/workspace-mcp.git' in pre.group(2), (
        f'{url}: long command stays inside the code block')
    background = re.search(r'background-color:\s*(#[0-9a-fA-F]{6})', pre.group(1))
    assert background, f'{url}: code block background'
    bg = background.group(1).lower()
    colors = {match.lower() for match in re.findall(r'(?<!background-)color:\s*(#[0-9a-fA-F]{6})', pre.group(0))}
    assert colors, f'{url}: highlighted code colors'
    for color in sorted(colors):
        ratio = contrast_ratio(color, bg)
        assert ratio >= 4.5, f'{url}: {color} on {bg} is {ratio:.2f}:1, under 4.5:1'
    css_hrefs = [
        attrs.get('href', '') for tag, attrs in page.elements
        if tag == 'link' and 'stylesheet' in attrs.get('rel', '').split()
    ]
    assert len(css_hrefs) == 1, f'{url}: stylesheet'
    css = (root / urlsplit(css_hrefs[0]).path.lstrip('/')).read_text(encoding='utf-8')
    compact = re.sub(r'\s+', '', css)
    assert '.prosepre{overflow-x:auto' in compact, f'{url}: code block scrolls inside itself'
    # Production CSS is minified: `background: none` becomes `background:0 0`,
    # which is the background shorthand and still clears the inline-code fill.
    code_rule = re.search(r'\.prose pre code\{([^}]*)\}', css)
    assert code_rule, f'{url}: code inside the block drops the inline-code pill'
    body = code_rule.group(1).replace(' ', '')
    assert 'padding:0' in body and 'border-radius:0' in body and 'font-size:inherit' in body, (
        f'{url}: code inside the block drops the inline-code pill')
    assert 'background:none' in body or 'background:00' in body or 'background:transparent' in body, (
        f'{url}: code inside the block drops the inline-code fill')


COMPANIES_URL = SITE + 'companies-house/'
COMPANIES_STORE = (
    'https://apify.com/vermolov/companies-house'
    '?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=companies-house'
)
COMPANIES_NAME = 'UK Companies House'
COMPANIES_TAGLINE = 'UK company profiles, officers and PSC from the public register, on Apify.'
COMPANIES_LEDE = (
    'An Apify actor that looks up UK companies on the Companies House public register. '
    'For each company it returns the profile and, if you want them, its officers and persons with significant control (PSC). '
    'You bring your own free Companies House API key.'
)
COMPANIES_META = (
    'An Apify actor that looks up UK company profiles, officers and persons with significant control (PSC) '
    'from the Companies House Public Data API. $0.004 per company returned.'
)
COMPANIES_DISCLAIMER = (
    'This actor is not affiliated with or endorsed by Companies House or the UK Government.'
)
COMPANIES_PRICE = (
    '$0.004 per company returned and $0.00005 per run start, charged by Apify per event. '
    'Lookups that fail are not charged the per-company price.'
)
COMPANIES_HOME_LEDE = (
    'I’m Viktor, an independent developer. I make small software products: Chrome extensions, '
    'an MCP server for AI agents and an Apify actor, all built and maintained by me.'
)
COMPANIES_ICON = (
    'ecdf657437f3c40f00066e25941f596c43f3320a1363899cd3e02319e28d9569',
    (128, 128),
)


def check_companies_house(root, results, home_text):
    """UK Companies House is an Apify actor: no Chrome Web Store listing and no GitHub repo."""
    assert len(COMPANIES_META) == 172, 'Companies House meta description length'
    assert COMPANIES_URL in results, f'{COMPANIES_URL}: product page must be generated'
    assert COMPANIES_URL + 'privacy/' not in results, f'{COMPANIES_URL}: do not invent a privacy page'
    page_text, page_obj, metadata, nodes = results[COMPANIES_URL]
    assert 'SoftwareApplication' not in nodes, f'{COMPANIES_URL}: not a Chrome Web Store application'
    assert set(nodes) == {'Person', 'WebSite', 'WebPage'}, f'{COMPANIES_URL}: standalone page structured data'
    assert 'installUrl' not in page_text, f'{COMPANIES_URL}: no Chrome Web Store installUrl'
    assert metadata.get('description') == COMPANIES_META, f'{COMPANIES_URL}: meta description'
    assert metadata.get('og:type') == 'website', f'{COMPANIES_URL}: Open Graph website type'
    headings = re.findall(r'<h1 id="product-title" class="hero__title">([^<]*)</h1>', page_text)
    assert headings == [COMPANIES_TAGLINE], f'{COMPANIES_URL}: heading'
    brands = re.findall(
        r'<p class="product-hero__brand"><img[^>]*><span>([^<]*)</span></p>',
        page_text,
    )
    assert brands == [COMPANIES_NAME], f'{COMPANIES_URL}: brand name'
    ledes = re.findall(r'<p class="hero__lede">([^<]*)</p>', page_text)
    assert ledes == [COMPANIES_LEDE], f'{COMPANIES_URL}: lede'
    assert f'<em>{COMPANIES_DISCLAIMER}</em>' in page_text, f'{COMPANIES_URL}: disclaimer'
    assert COMPANIES_PRICE in page_text, f'{COMPANIES_URL}: price'
    assert 'The current price is always on the <a href="' in page_text
    assert '>Apify Store page</a>.' in page_text
    assert '$0.004' in COMPANIES_META and '$0.004' in COMPANIES_PRICE
    assert 'plus Apify usage' not in page_text, f'{COMPANIES_URL}: unverified usage phrase'
    for phrase in ('Add to Chrome', 'Coming soon', 'Chrome Web Store', 'Leave a review'):
        assert phrase not in page_text, f'{COMPANIES_URL}: {phrase}'
    buttons = [attrs.get('href', '') for tag, attrs in page_obj.elements
               if tag == 'a' and 'btn--primary' in attrs.get('class', '').split()]
    assert buttons == [COMPANIES_STORE], f'{COMPANIES_URL}: store button'
    assert '>Open on the Apify Store</a>' in page_text
    store_links = [link for link in hrefs(page_obj) if urlsplit(link).netloc == 'apify.com']
    assert store_links == [COMPANIES_STORE, COMPANIES_STORE], f'{COMPANIES_URL}: store links'
    gov_links = [link for link in hrefs(page_obj)
                 if urlsplit(link).netloc == 'developer.company-information.service.gov.uk']
    assert len(gov_links) == 2, f'{COMPANIES_URL}: Companies House API links'
    assert all(not urlsplit(link).query and not urlsplit(link).fragment for link in gov_links)
    assert 'write to ' in page_text and 'viktor@ermolov.dev' in page_text
    assert page_text.count('<!--email_off-->') == page_text.count('<!--/email_off-->')
    assert f'src="{versioned_static_img("/img/companies-house/icon-128.png")}"' in page_text

    assert f'<p class="hero__lede">{COMPANIES_HOME_LEDE}</p>' in home_text, 'homepage intro'
    assert 'starting with Chrome extensions' not in home_text, 'retired homepage intro'
    _, _, home_meta, _ = results[SITE]
    assert home_meta.get('description') == COMPANIES_HOME_LEDE, 'homepage meta description'
    rows = re.findall(r'<article class="project">(.*?)</article>', home_text, re.DOTALL)
    actor_rows = [row for row in rows if 'href="/companies-house/"' in row]
    assert len(actor_rows) == 1, 'homepage Companies House card'
    row = actor_rows[0]
    assert f'<h3 class="project__name"><a href="/companies-house/">{COMPANIES_NAME}</a></h3>' in row
    assert f'<p class="project__tagline">{COMPANIES_TAGLINE}</p>' in row
    assert 'project__shot' not in row, 'Companies House card has no screenshot'
    assert '>Open on Apify</a>' in row, 'homepage Companies House primary action'
    assert '>Learn more</a>' in row, 'homepage Companies House secondary action'
    assert 'chip--live' not in row, 'homepage Companies House status is not a filled button'
    assert 'Add to Chrome' not in row, 'homepage Companies House is not a Chrome install'
    assert '>Available on the Apify Store</a>' not in row, 'homepage Companies House has no duplicate store link'
    assert '<span class="status-label">Live on Apify Store</span>' in row
    assert 'Chrome Web Store' not in row and 'Coming soon' not in row and 'GitHub' not in row
    row_page = Page()
    row_page.feed(row)
    row_store = [link for link in hrefs(row_page) if urlsplit(link).netloc == 'apify.com']
    assert row_store == [COMPANIES_STORE], 'homepage store links'
    cws_rows = [item for item in rows if 'Live on Chrome Web Store' in item]
    assert len(cws_rows) == 2, 'Clipstay and Pagestay show a Chrome Web Store status'
    for cws_row in cws_rows:
        assert 'chip--live' not in cws_row, 'store status is not a filled button'
        assert '<span class="status-label">Live on Chrome Web Store' in cws_row, (
            'Clipstay and Pagestay status is plain text')
        assert '>Add to Chrome</a>' in cws_row and '>Learn more</a>' in cws_row
        assert 'apify.com' not in cws_row

    sitemap = (root / 'sitemap.xml').read_text()
    assert COMPANIES_URL in sitemap, f'{COMPANIES_URL}: sitemap'
    assert COMPANIES_URL + 'privacy/' not in sitemap
    relative = 'img/companies-house/icon-128.png'
    asset = root / relative
    digest, size = COMPANIES_ICON
    assert asset.is_file(), f'Missing asset: {relative}'
    assert hashlib.sha256(asset.read_bytes()).hexdigest() == digest, f'{relative}: sha256'
    assert image_size(asset) == size, f'{relative}: dimensions'


def _anchor_attr(raw, name):
    """Read a real attribute; data-href / data-class must not match href / class."""
    match = re.search(rf'(?<![\w-]){name}="([^"]*)"', raw)
    return match.group(1) if match else ''


VOID_HTML_TAGS = frozenset({
    'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta',
    'param', 'source', 'track', 'wbr',
})


def element_is_hidden(attrs):
    if 'hidden' in attrs:
        return True
    if (attrs.get('aria-hidden') or '').strip().lower() == 'true':
        return True
    if (attrs.get('tabindex') or '').strip() == '-1':
        return True
    style = re.sub(r'\s+', '', (attrs.get('style') or '')).lower()
    return 'display:none' in style or 'visibility:hidden' in style


class HeroProductsParser(HTMLParser):
    """Parse the hero products nav; HTML comments are ignored."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.nav_at = None
        self.nav_count = 0
        self.items = []
        self.links = []
        self.current_item = None
        self.current_link = None
        self.current_span = None
        self.span_text = []

    def in_nav(self):
        return self.nav_at is not None

    def hidden_in_nav(self):
        return any(element_is_hidden(attrs) for _tag, attrs in self.stack[self.nav_at:])

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == 'nav' and 'hero-products' in attrs.get('class', '').split():
            self.nav_count += 1
            if self.nav_at is None:
                self.nav_at = len(self.stack)
        self.stack.append((tag, attrs))
        if not self.in_nav():
            if tag in VOID_HTML_TAGS:
                self.close_tag(tag)
            return
        if tag == 'li':
            self.current_item = {
                'hidden': self.hidden_in_nav(),
                'links': [],
                'name': '',
                'caption': '',
                'icon': '',
                'icon_alt': None,
            }
        if tag == 'a':
            self.current_link = {
                'href': attrs.get('href') or '',
                'hidden': self.hidden_in_nav(),
                'text': [],
            }
        if tag == 'img' and self.current_item is not None:
            self.current_item['icon'] = attrs.get('src') or ''
            self.current_item['icon_alt'] = attrs.get('alt')
        if tag == 'span':
            classes = attrs.get('class', '').split()
            if 'hero-products__name' in classes or 'hero-products__caption' in classes:
                self.current_span = classes
                self.span_text = []
            else:
                self.current_span = None
        if tag in VOID_HTML_TAGS:
            self.close_tag(tag)

    def close_tag(self, tag):
        if self.in_nav() and tag == 'span' and getattr(self, 'current_span', None) and self.current_item is not None:
            text = ' '.join(unescape(''.join(self.span_text)).split())
            if 'hero-products__name' in self.current_span:
                self.current_item['name'] = text
            if 'hero-products__caption' in self.current_span:
                self.current_item['caption'] = text
            self.current_span = None
        if self.in_nav() and tag == 'a' and self.current_link is not None:
            text = ' '.join(unescape(''.join(self.current_link['text'])).split())
            link = {
                'href': self.current_link['href'],
                'hidden': self.current_link['hidden'],
                'text': text,
            }
            self.links.append(link)
            if self.current_item is not None:
                self.current_item['links'].append(link)
            self.current_link = None
        if self.in_nav() and tag == 'li' and self.current_item is not None:
            self.items.append(self.current_item)
            self.current_item = None
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] != tag:
                continue
            del self.stack[index:]
            if self.nav_at is not None and len(self.stack) <= self.nav_at:
                self.nav_at = None
            break

    def handle_endtag(self, tag):
        self.close_tag(tag)

    def handle_data(self, data):
        if self.current_link is not None:
            self.current_link['text'].append(data)
        if getattr(self, 'current_span', None) is not None:
            self.span_text.append(data)


HERO_PRODUCTS = (
    {
        'name': 'Clipstay',
        'caption': 'Clipboard history for Chrome',
        'href': '/clipstay/',
        'icon': versioned_static_img('/img/clipstay/icon-128.png'),
    },
    {
        'name': 'Pagestay',
        'caption': 'Page notes in the side panel',
        'href': '/pagestay/',
        'icon': versioned_static_img('/img/pagestay/icon-128.png'),
    },
    {
        'name': 'Workspace MCP',
        'caption': 'Task board for AI agents',
        'href': '/workspace-mcp/',
        'icon': versioned_static_img('/img/workspace-mcp/icon-128.png'),
    },
    {
        'name': 'UK Companies House',
        'caption': 'Apify actor',
        'href': '/companies-house/',
        'icon': versioned_static_img('/img/companies-house/icon-128.png'),
    },
)


def check_hero_products(home_text):
    """The hero lists every product, in weight order, and keeps the headline and lede.

    Each tile is one visible link: a decorative icon, the product name and the short caption.
    """
    hero = re.search(
        r'<section class="hero" id="top" aria-labelledby="hero-title">(.*?)</section>',
        home_text,
        re.DOTALL,
    )
    assert hero, 'homepage hero'
    hero_html = hero.group(1)
    assert '<h1 id="hero-title" class="hero__title">Small products that keep working.</h1>' in hero_html, (
        'homepage hero heading')
    assert f'<p class="hero__lede">{COMPANIES_HOME_LEDE}</p>' in hero_html, 'homepage hero lede'
    assert '<a class="btn btn--primary" href="#projects">See products</a>' in hero_html, (
        'homepage hero keeps See products')
    parser = HeroProductsParser()
    parser.feed(hero_html)
    parser.close()
    assert parser.nav_count == 1, 'one hero products row'
    assert len(parser.items) == len(HERO_PRODUCTS), 'hero products follow project weight'
    assert len(parser.links) == len(HERO_PRODUCTS), 'hero products row has exactly one link per tile'
    for item, expected in zip(parser.items, HERO_PRODUCTS, strict=True):
        assert not item['hidden'], f"{expected['href']}: hero tile must be visible"
        assert len(item['links']) == 1, f"{expected['href']}: the whole tile is one link"
        link = item['links'][0]
        assert not link['hidden'], f"{expected['href']}: hero product link must be visible"
        assert link['href'] == expected['href'], f"hero product link {link['href']}"
        assert not urlsplit(link['href']).query and not urlsplit(link['href']).fragment, (
            f"{link['href']}: hero link has no query")
        assert item['icon'] == expected['icon'], f"{expected['href']}: icon"
        assert item['icon_alt'] == '', f"{expected['href']}: decorative icon"
        assert item['name'] == expected['name'], f"{expected['href']}: name"
        assert item['caption'] == expected['caption'], f"{expected['href']}: caption"
    visible_names = [item['name'] for item in parser.items if not item['hidden']]
    assert visible_names and visible_names[0] == 'Clipstay', 'hero products row has no visible label'
    assert 'Products' not in visible_names, 'hero products row has no visible label'


def check_primary_nav(results):
    """Header is Products · Articles · Contact; no Notes link."""
    assert set(ARTICLE_PRODUCTS) == set(ARTICLE_SLUGS), 'ARTICLE_PRODUCTS covers every published article'
    for url, (text, _, _, _) in results.items():
        navs = PRIMARY_NAV.findall(text)
        assert len(navs) == 1, f'{url}: one primary nav'
        nav = navs[0]
        labels = re.findall(r'>([^<]+)</a>', nav)
        assert labels[0] == 'Products', f'{url}: Products is the first header link'
        assert 'Articles' in labels, f'{url}: Articles in header'
        assert labels[-1] == 'Contact', f'{url}: Contact is the last header link'
        assert 'Projects' not in labels, f'{url}: header says Products, not Projects'
        assert 'Notes' not in labels, f'{url}: no Notes link'
        products = re.search(r'<a href="/#projects"([^>]*)>Products</a>', nav)
        articles = re.search(r'<a href="/articles/"([^>]*)>Articles</a>', nav)
        assert products, f'{url}: Products → /#projects'
        assert articles, f'{url}: Articles → /articles/'
        path = urlsplit(url).path
        products_current = 'aria-current="page"' in (products.group(1) or '')
        articles_current = 'aria-current="page"' in (articles.group(1) or '')
        expect_articles = path == '/articles/' or path.startswith('/articles/')
        expect_products = (
            path == '/'
            or path.startswith('/clipstay/')
            or path.startswith('/pagestay/')
            or path.startswith('/workspace-mcp/')
            or path.startswith('/companies-house/')
        ) and not expect_articles
        assert products_current == expect_products, f'{url}: Products aria-current'
        assert articles_current == expect_articles, f'{url}: Articles aria-current'
        contact = re.search(r'<a href="/#contact"([^>]*)>Contact</a>', nav)
        assert contact and 'aria-current' not in (contact.group(1) or ''), (
            f'{url}: Contact has no persistent current state')


def check_latest_articles_home(home_text, articles):
    """Homepage Latest articles shows at most 3 article links plus All articles."""
    if not articles:
        assert 'id="latest-articles"' not in home_text, 'hide Latest articles when empty'
        return
    section = re.search(
        r'<section class="section" id="latest-articles"[^>]*>(.*?)</section>',
        home_text,
        re.DOTALL,
    )
    assert section, 'homepage Latest articles section'
    html = section.group(1)
    assert '<h2 id="latest-articles-title">Latest articles</h2>' in html, 'Latest articles heading'
    article_links = re.findall(r'href="(/articles/[^"]+/)"', html)
    assert len(article_links) <= 3, f'homepage shows at most 3 articles: {article_links}'
    assert len(article_links) == min(3, len(articles)), 'homepage shows the newest articles'
    assert re.search(r'href="/articles/"[^>]*>All articles</a>', html), 'All articles link'
    assert 'id="articles"' not in home_text, 'homepage uses #latest-articles, not #articles'


def check_product_guides(results):
    """Clipstay/Pagestay (and other products) link every article tagged with them."""
    by_product = {}
    for slug, products in ARTICLE_PRODUCTS.items():
        for product in products:
            by_product.setdefault(product, []).append(slug)
    for product in ('clipstay', 'pagestay', 'workspace-mcp', 'companies-house'):
        url = f'{SITE}{product}/'
        assert url in results, f'{url}: product page'
        text = results[url][0]
        expected = by_product.get(product, [])
        if not expected:
            assert 'id="guides"' not in text, f'{url}: Guides hidden when empty'
            continue
        section = re.search(
            r'<section class="section" id="guides"[^>]*>(.*?)</section>',
            text,
            re.DOTALL,
        )
        assert section, f'{url}: Guides section'
        html = section.group(1)
        assert '<h2 id="guides-title">Guides</h2>' in html, f'{url}: Guides heading'
        linked = re.findall(r'href="(/articles/[^"]+/)"', html)
        assert len(linked) == len(expected), f'{url}: Guides lists every tagged article'
        for slug in expected:
            assert f'/articles/{slug}/' in linked, f'{url}: Guides links /articles/{slug}/'
        # Newest first: dates on the built article pages decline through the list.
        dates = []
        for href in linked:
            article_url = urljoin(SITE, href)
            article_text = results[article_url][0]
            match = re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})"', article_text)
            assert match, f'{article_url}: article date'
            dates.append(match.group(1))
        assert dates == sorted(dates, reverse=True), f'{url}: Guides newest first'
RESPONSIVE_SHOT_WIDTHS = (400, 800, 1200)
RESPONSIVE_PRODUCTS = ('clipstay', 'pagestay')


def check_product_responsive_shots(root, results):
    """Clipstay and Pagestay screenshots ship with srcset/sizes from assets/ processing."""
    for slug in RESPONSIVE_PRODUCTS:
        url = SITE + f'{slug}/'
        page_text, page_obj, _, nodes = results[url]
        shots = [
            attrs for tag, attrs in page_obj.elements
            if tag == 'img' and any(
                token.endswith('__shot') for token in (attrs.get('class') or '').split()
            )
        ]
        assert shots, f'{url}: product screenshots'
        hero = [attrs for attrs in shots if 'product-hero__shot' in (attrs.get('class') or '').split()]
        highlights = [attrs for attrs in shots if 'highlight__shot' in (attrs.get('class') or '').split()]
        assert len(hero) == 1, f'{url}: one hero screenshot'
        assert hero[0].get('loading') != 'lazy', f'{url}: hero screenshot is not lazy-loaded'
        assert highlights, f'{url}: feature screenshots'
        for attrs in highlights:
            assert attrs.get('loading') == 'lazy', f'{url}: feature screenshots are lazy-loaded'
        for attrs in shots:
            srcset = attrs.get('srcset') or ''
            sizes = attrs.get('sizes') or ''
            assert srcset and sizes, f'{url}: screenshot has srcset and sizes'
            assert attrs.get('width') == '1280' and attrs.get('height') == '800', (
                f'{url}: screenshot keeps intrinsic 1280×800 dimensions')
            entries = [part.strip() for part in srcset.split(',') if part.strip()]
            widths = []
            for entry in entries:
                parts = entry.split()
                assert len(parts) == 2 and parts[1].endswith('w'), f'{url}: srcset entry {entry!r}'
                asset_url = parts[0]
                width = int(parts[1][:-1])
                widths.append(width)
                resolved = urlsplit(urljoin(url, asset_url))
                asset = root / unquote(resolved.path).lstrip('/')
                assert asset.is_file(), f'{url}: missing srcset target {asset_url}'
                assert image_size(asset)[0] == width, f'{url}: srcset width mismatch for {asset_url}'
            assert tuple(widths) == RESPONSIVE_SHOT_WIDTHS, f'{url}: expected widths {RESPONSIVE_SHOT_WIDTHS}'
            src = attrs.get('src') or ''
            assert src, f'{url}: screenshot src'
            src_asset = root / unquote(urlsplit(urljoin(url, src)).path).lstrip('/')
            assert src_asset.is_file(), f'{url}: missing screenshot src {src}'
            assert '800w' in src or src_asset.name.endswith('.webp'), f'{url}: src is a processed WebP'

        app = nodes['SoftwareApplication']
        screenshots = app.get('screenshot') or []
        assert screenshots, f'{url}: schema screenshots'
        for shot_url in screenshots:
            path = unquote(urlsplit(shot_url).path).lstrip('/')
            assert (root / path).is_file(), f'{url}: schema screenshot missing on disk: {shot_url}'
            assert path.startswith(f'img/{slug}/') and path.endswith('.webp'), (
                f'{url}: schema screenshot stays under img/{slug}/')

        home_row = next(
            row for row in re.findall(r'<article class="project">(.*?)</article>', results[SITE][0], re.DOTALL)
            if f'href="/{slug}/"' in row
        )
        assert 'srcset=' in home_row and 'project__shot' in home_row, (
            f'homepage {slug} card uses a responsive screenshot')


def check_static_img_versions(root):
    """Every built reference to a static/img file carries a matching ?v= content hash.

    DigitalOcean deploys do not purge Cloudflare. Same-path replacements of files under
    static/img/ would otherwise stay a stale edge HIT for up to s-maxage. HTML points at
    `/img/...?v=<md5[:12]>`, so a changed file gets a new cache key. The bare path can
    still be edge-cached until purged or expired; versioned URLs avoid needing that for
    page-referenced assets.
    """
    root = Path(root).resolve()
    static_img = REPO_ROOT / 'static' / 'img'
    assert static_img.is_dir(), 'static/img must exist'
    expected = {
        '/img/' + path.relative_to(static_img).as_posix(): hashlib.md5(path.read_bytes()).hexdigest()[
            :STATIC_IMG_VERSION_LEN
        ]
        for path in static_img.rglob('*')
        if path.is_file()
    }
    assert expected, 'static/img must contain at least one file'
    texts = []
    for path in root.rglob('*'):
        if not path.is_file():
            continue
        if path.suffix.lower() not in {'.html', '.webmanifest', '.json', '.xml', '.txt'}:
            continue
        texts.append((path, path.read_text(encoding='utf-8')))
    seen = set()
    for path, text in texts:
        for match in STATIC_IMG_REF.finditer(text):
            img_path, version = match.group(1), match.group(2)
            if img_path not in expected:
                continue
            assert version, f'{path}: {img_path} must carry ?v= content hash'
            assert version == expected[img_path], (
                f'{path}: {img_path}?v={version} does not match md5[:{STATIC_IMG_VERSION_LEN}] '
                f'{expected[img_path]}'
            )
            seen.add(img_path)
    # Favicons, product icons and the Workspace MCP dashboard are referenced from HTML.
    required = {
        '/img/favicon.ico',
        '/img/favicon.svg',
        '/img/apple-touch-icon.png',
        '/img/icon-192.png',
        '/img/icon-512.png',
        '/img/clipstay/icon-128.png',
        '/img/pagestay/icon-128.png',
        '/img/workspace-mcp/icon-128.png',
        '/img/workspace-mcp/dashboard.webp',
        '/img/companies-house/icon-128.png',
    }
    missing = required - seen
    assert not missing, f'built HTML must version these static/img files: {sorted(missing)}'


def check_homepage_card_actions(rows):
    """Each homepage card has one primary link and one Learn more to its own page.

    Add to Chrome must open that card's listing. Open on Apify must use the
    listing URL once, with a single UTM set. A plain span styled as a button
    does not count as the action.
    """
    assert rows, 'homepage project cards'
    seen = set()
    for row in rows:
        title = re.search(r'<h3 class="project__name"><a href="([^"]*)">', row)
        assert title, 'homepage card title link'
        product_path = urlsplit(urljoin(SITE, title.group(1))).path
        assert product_path not in seen, f'{product_path}: duplicate homepage card'
        seen.add(product_path)
        slug = product_path.strip('/').split('/')[0]
        links = [
            (_anchor_attr(raw, 'class').split(), unescape(_anchor_attr(raw, 'href')), text)
            for raw, text in re.findall(r'<a\b([^>]*)>([^<]*)</a>', row)
        ]
        learn = [item for item in links if item[2] == 'Learn more']
        assert len(learn) == 1, f'{product_path}: exactly one Learn more'
        learn_classes, learn_href, _ = learn[0]
        assert 'btn--primary' not in learn_classes, f'{product_path}: Learn more is not the primary button'
        assert urlsplit(urljoin(SITE, learn_href)).path == product_path, (
            f'{product_path}: Learn more opens this card')
        assert not urlsplit(learn_href).query and not urlsplit(learn_href).fragment, (
            f'{product_path}: Learn more has no query')
        primaries = [item for item in links if 'btn--primary' in item[0]]
        assert len(primaries) == 1, f'{product_path}: exactly one primary button'
        primary_classes, primary_href, primary_text = primaries[0]
        assert 'project__link' in primary_classes, f'{product_path}: primary button is a card link'
        parsed_row = Page()
        parsed_row.feed(row)
        for tag, attrs in parsed_row.elements:
            classes = attrs.get('class', '').split()
            if 'btn--primary' in classes or 'chip--live' in classes:
                assert tag == 'a' and attrs.get('href'), (
                    f'{product_path}: filled action must be a link')
        if slug in OUR_LISTINGS.values():
            assert primary_text == 'Add to Chrome', f'{product_path}: primary action'
            assert row.count('>Add to Chrome</a>') == 1, f'{product_path}: one Add to Chrome'
            parsed = cws_link(primary_href)
            assert parsed and len(parsed[0]) == 1 and OUR_LISTINGS.get(parsed[0][0]) == slug, (
                f'{product_path}: Add to Chrome opens this product')
            params = query_map(primary_href)
            keys = [key for key, _ in parse_qsl(urlsplit(primary_href).query, keep_blank_values=True)]
            for key in ('utm_source', 'utm_medium', 'utm_campaign', 'utm_content'):
                assert keys.count(key) == 1, f'{product_path}: duplicated {key}'
            assert params.get('utm_source') == 'ermolov.dev', f'{product_path}: utm_source'
            assert params.get('utm_medium') == 'referral', f'{product_path}: utm_medium'
            assert params.get('utm_campaign') == slug, f'{product_path}: utm_campaign'
            assert params.get('utm_content') == 'home-card', f'{product_path}: utm_content'
        elif slug == 'workspace-mcp':
            assert primary_text == 'GitHub', f'{product_path}: primary action'
            assert urlsplit(primary_href).path.rstrip('/') == '/viktorermolov/workspace-mcp', (
                f'{product_path}: GitHub destination')
            assert urlsplit(primary_href).query == WORKSPACE_HOME_QUERY, f'{product_path}: GitHub UTM'
        elif slug == 'companies-house':
            assert primary_text == 'Open on Apify', f'{product_path}: primary action'
            assert primary_href == COMPANIES_STORE, f'{product_path}: Apify listing'
            assert 'Add to Chrome' not in row, f'{product_path}: not a Chrome install'
            keys = [key for key, _ in parse_qsl(urlsplit(primary_href).query, keep_blank_values=True)]
            for key in ('utm_source', 'utm_medium', 'utm_campaign'):
                assert keys.count(key) == 1, f'{product_path}: duplicated {key}'
            assert 'utm_content' not in keys, f'{product_path}: store URL is used as written'
        else:
            raise AssertionError(f'{product_path}: unknown homepage card')


def check(root):
    root = Path(root).resolve()
    check_removed_note_alias_source()
    check_article_alias_source()
    check_article_product_source()
    # /notes/index.html and /notes/<slug>/ are Articles aliases only; exclude them from content checks.
    alias_paths = removed_note_alias_paths(root) | article_alias_paths(root)
    check_refund_assurances(root)
    check_not_found(root)
    check_google_analytics(root, alias_paths)
    pages = sorted(path for path in root.rglob('index.html') if path.resolve() not in alias_paths)
    results = {url: (text, page, metadata, nodes) for url, text, page, metadata, nodes in (check_page(root, path) for path in pages)}
    canonical = SITE

    # Rules for every page: no inquiry form, no leftover consulting copy, no internal review status.
    for url, (text, page, _, _) in results.items():
        assert not any(tag == 'form' for tag, _ in page.elements), f'{url}: the site has no contact form'
        assert 'pending review' not in text.lower(), f'{url}: never show the internal review status'
        assert '/api/' not in text, f'{url}: no references to the retired inquiry API'
        assert not any(phrase in text for phrase in ('US-based', 'Based in the US', 'in the US.')), f'{url}: no location line'
    articles = [url for url in results if url.startswith(ARTICLES_SECTION) and url != ARTICLES_SECTION]
    home_ids = results[SITE][1].ids
    assert ('latest-articles' in home_ids) == bool(articles), (
        'Homepage Latest articles section appears exactly when articles exist')
    assert 'notes' not in home_ids, 'Homepage must not render id="notes"'
    assert sorted(url.removeprefix(ARTICLES_SECTION).rstrip('/') for url in articles) == sorted(ARTICLE_SLUGS), (
        f'Published articles must be exactly the moved set: {sorted(articles)}')
    for url in results:
        path = urlsplit(url).path
        if re.fullmatch(r'/notes/[^/]+/', path) and path.strip('/').split('/')[-1] in ARTICLE_SLUGS:
            raise AssertionError(f'{url}: content pages must not keep the old /notes/<slug>/ address')
        if '/notes/' in path and any(f'/notes/{slug}/' in path for slug in ARTICLE_SLUGS):
            raise AssertionError(f'{url}: unexpected /notes/<slug>/ content page')
    check_section_feeds(root, results, articles)
    check_no_internal_utm(results)
    check_article_product_blocks(root, results, articles)

    text, page, metadata, nodes = results[canonical]
    assert set(nodes) == {'Person', 'WebSite', 'WebPage'}, 'Expected structured data entities'
    graph = list(nodes.values())
    assert all(node.get('url') == canonical for node in graph), 'Schema URLs match canonical'
    assert nodes['WebSite'].get('name') == nodes['Person'].get('alternateName') == metadata['og:site_name'], 'Brand agrees across schema and social metadata'
    assert nodes['Person'].get('name') and nodes['Person']['name'] != nodes['Person']['alternateName'], 'Person keeps the full name; the brand is its alternate name'
    assert nodes['WebSite'].get('alternateName') == 'ermolov.dev', 'Domain is an alternate site name'
    assert 'email' not in nodes['Person'], 'Do not duplicate contact email in structured data'
    assert nodes['WebPage'].get('inLanguage') == nodes['WebSite'].get('inLanguage') == 'en-US', 'Explicit structured data language'
    for section in ('projects', 'contact'):
        assert section in page.ids, f'Homepage section #{section}'
    assert '<h2 id="projects-title">Products</h2>' in text, 'Homepage Products heading keeps #projects'
    assert 'mailto:viktor@ermolov.dev' in text, 'Email contact'
    check_primary_nav(results)
    check_latest_articles_home(text, articles)
    check_product_guides(results)

    project_urls = sorted(url for url, (_, _, _, page_nodes) in results.items() if 'SoftwareApplication' in page_nodes)
    assert project_urls, 'At least one project page'
    rows = sum(1 for tag, attrs in page.elements if tag == 'article' and 'project' in attrs.get('class', '').split())
    # Chrome Web Store applications, source projects and actor projects each keep one homepage row.
    # An unlisted row, or a missing row, still fails.
    assert rows == len(project_urls) + len(SOURCE_PROJECTS) + len(ACTOR_PROJECTS), (
        'Every project page has exactly one homepage row')
    home_links = {urlsplit(urljoin(canonical, href)).path for href in hrefs(page)}
    for url in project_urls:
        assert urlsplit(url).path in home_links, f'{url}: linked from the homepage'
    for path in SOURCE_PROJECTS:
        assert path in home_links, f'{canonical + path.lstrip("/")}: linked from the homepage'
    for path in ACTOR_PROJECTS:
        assert path in home_links, f'{canonical + path.lstrip("/")}: linked from the homepage'
    check_footer_x_and_homepage_alternatives(root, results, alias_paths)
    check_site_legal_links(root, alias_paths)
    check_workspace_mcp(root, results, text)
    check_companies_house(root, results, text)
    check_hero_products(text)
    check_homepage_card_actions(re.findall(r'<article class="project">(.*?)</article>', text, re.DOTALL))

    privacy_url = canonical + PRIVACY_PATH.lstrip('/')
    assert privacy_url in results, f'Privacy policy must stay at {PRIVACY_PATH}'
    privacy_text = results[privacy_url][0]
    assert 'Add clipboard when the popup opens' in privacy_text, f'{privacy_url}: documents the popup clipboard setting'
    # Every product keeps its policy at <product page>privacy/ (listed in its store listing); each is a dated page that
    # separates the extension from the website's analytics.
    assert canonical + 'clipstay/' in project_urls, 'Clipstay keeps its product page'
    for url in project_urls:
        product_privacy = url + 'privacy/'
        assert product_privacy in results, f'{url}: privacy policy must exist at {product_privacy}'
        policy_text, _, _, policy_nodes = results[product_privacy]
        assert 'Last updated' in policy_text and 'WebPage' in policy_nodes, f'{product_privacy}: dated policy page'
        assert 'Cloudflare Web Analytics' in policy_text, f'{product_privacy}: distinguishes the website from the extension'
        assert 'Google Analytics 4' in policy_text and GA_MEASUREMENT_ID in policy_text, (
            f'{product_privacy}: discloses the website GA4 measurement ID')
        assert 'clicks on links to the Clipstay and Pagestay Chrome Web Store listings' in policy_text, (
            f'{product_privacy}: discloses Chrome Web Store click measurement')

    sitemap = ET.parse(root / 'sitemap.xml')
    sitemap_urls = [element.text for element in sitemap.iter() if element.tag == '{http://www.sitemaps.org/schemas/sitemap/0.9}loc']
    check_notes_and_article_urls_in_sitemap(sitemap_urls)
    assert sorted(sitemap_urls) == sorted(results), 'Sitemap lists exactly the content pages'
    for url, (_, page_obj, _, _) in results.items():
        for link in hrefs(page_obj):
            path = urlsplit(urljoin(url, link)).path
            if re.fullmatch(r'/notes/[^/]+/', path) and path.strip('/').split('/')[-1] in ARTICLE_SLUGS:
                raise AssertionError(f'{url}: internal link still points to {path}')

    for url, (page_text, page_obj, page_metadata, page_nodes) in results.items():
        if url == canonical:
            continue
        links = hrefs(page_obj)
        if url in project_urls:
            assert set(page_nodes) == {'Person', 'WebSite', 'WebPage', 'SoftwareApplication'}, f'{url}: product structured data'
            app = page_nodes['SoftwareApplication']
            assert app.get('url') == url and app.get('name') and app.get('description'), f'{url}: application identity'
            assert app.get('applicationCategory') == 'BrowserApplication', f'{url}: browser application category'
            assert app.get('operatingSystem') == 'Chrome', f'{url}: Chrome operating system'
            assert app.get('screenshot') and app.get('featureList') and app.get('image'), f'{url}: screenshots, features and icon'
            assert app.get('author', {}).get('@id') == nodes['Person'].get('@id'), f'{url}: author is the site owner'
            assert page_nodes['WebPage'].get('mainEntity', {}).get('@id') == app.get('@id'), f'{url}: page describes the application'
            assert page_nodes['WebPage'].get('inLanguage') == 'en-US', f'{url}: product WebPage language stays en-US'
            assert page_metadata.get('og:type') == 'website', f'{url}: Open Graph website type'
            path = urlsplit(url).path
            if path in ('/clipstay/', '/pagestay/'):
                assert app.get('inLanguage') == ['en', 'ja', 'zh-CN'], f'{url}: SoftwareApplication lists extension UI languages'
                languages_line = "Interface in English, Japanese and Simplified Chinese (follows Chrome's language)"
                assert languages_line in app.get('featureList', []), f'{url}: featureList includes languages'
                assert languages_line in page_text, f'{url}: feature list shows languages'
            if path == '/clipstay/':
                named_pins = (
                    'Name your pins (up to 60 characters); names are searchable and included in JSON and CSV exports'
                )
                assert named_pins in app.get('featureList', []), f'{url}: featureList includes named pins'
                assert named_pins in page_text, f'{url}: feature list shows named pins'
                assert '30-day refund, no questions asked' in page_text, f'{url}: Pro block includes refund terms'
                assert 'Clipstay Pro owners can add Pagestay Pro for $2 inside Clipstay.' in page_text, (
                    f'{url}: Pro block includes in-extension $2 Pagestay upgrade')
            if path == '/pagestay/':
                assert 'Pagestay Pro owners can add Clipstay Pro for $2 in Options → Plan.' in page_text, (
                    f'{url}: Pro block includes in-extension $2 Clipstay upgrade')
            assert urlsplit(url).path + 'privacy/' in {urlsplit(urljoin(url, link)).path for link in links}, f'{url}: links to its privacy policy'
            assert 'mailto:viktor@ermolov.dev' in page_text, f'{url}: support email'
            assert PROJECT_SECTIONS <= page_obj.ids, f'{url}: product page sections {PROJECT_SECTIONS - page_obj.ids}'
            store_links = [link for link in links if STORE_HOST in link]
            if 'Coming soon to the' in page_text:
                assert not store_links and 'installUrl' not in app and STORE_HOST not in page_text, f'{url}: no store link until the product is live'
            else:
                install = app.get('installUrl') or ''
                listing = store_listing(install)
                assert store_links and listing and any(
                    store_listing(link) == listing or store_listing(link).startswith(listing.rstrip('/') + '/')
                    for link in store_links), f'{url}: live product links to the store'
                assert f'{STORE_HOST}/detail/' in install, f'{url}: store listing URL'
                assert not urlsplit(install).query and not urlsplit(install).fragment, (
                    f'{url}: installUrl stays the store listing without campaign parameters')
                # Add to Chrome and Leave a review. Alternatives UTM is checked separately.
                campaign = urlsplit(url).path.strip('/').split('/')[0]
                buttons = [attrs.get('href', '') for tag, attrs in page_obj.elements
                           if tag == 'a' and 'btn--primary' in attrs.get('class', '').split()
                           and STORE_HOST in (attrs.get('href') or '')]
                assert buttons, f'{url}: Add to Chrome button links to the store'
                expected_utm = {
                    'utm_source': 'ermolov.dev',
                    'utm_medium': 'referral',
                    'utm_campaign': campaign,
                    'utm_content': 'hero-add',
                }
                for href in buttons:
                    assert store_listing(href) == listing, f'{url}: Add to Chrome opens the store listing'
                    assert query_map(href) == expected_utm, f'{url}: product store button UTM parameters'
                reviews = [attrs.get('href', '') for tag, attrs in page_obj.elements
                           if tag == 'a' and urlsplit(attrs.get('href') or '').path.rstrip('/').endswith('/reviews')]
                # Pagestay hides the reviews CTA while the CWS listing has no public ratings.
                if path == '/pagestay/':
                    assert len(reviews) == 0, f'{url}: Leave a review hidden while CWS has no ratings'
                    assert 'Leave a review' not in page_text, f'{url}: no Leave a review copy'
                else:
                    assert len(reviews) == 1, f'{url}: Leave a review link'
                    review_utm = {
                        'utm_source': 'ermolov.dev',
                        'utm_medium': 'referral',
                        'utm_campaign': f'{campaign}-reviews',
                        'utm_content': 'hero-review',
                    }
                    for href in reviews:
                        assert store_listing(href).rstrip('/') == listing.rstrip('/') + '/reviews', (
                            f'{url}: Leave a review opens the listing reviews page')
                        assert query_map(href) == review_utm, f'{url}: review link UTM parameters'
            continue
        if url == ARTICLES_SECTION:
            assert set(page_nodes) == {'Person', 'WebSite', 'CollectionPage'}, f'{url}: collection structured data'
            list_text = page_text
            for article_url in articles:
                assert article_url in {urljoin(url, link) for link in links} or urlsplit(article_url).path in {
                    urlsplit(urljoin(url, link)).path for link in links}, (
                    f'{url}: lists {article_url}')
                slug = urlsplit(article_url).path.strip('/').split('/')[-1]
                assert f'datetime="' in list_text and slug, f'{url}: article dates are shown'
            times = [attrs.get('datetime') for tag, attrs in page_obj.elements if tag == 'time']
            assert len(times) == len(articles), f'{url}: date on every article list item'
        elif 'WebPage' in page_nodes:
            assert set(page_nodes) == {'Person', 'WebSite', 'WebPage'}, f'{url}: standalone page structured data'
            assert page_nodes['WebPage'].get('url') == url, f'{url}: standalone page URL'
            assert page_metadata.get('og:type') == 'website', f'{url}: Open Graph website type'
        else:
            article = page_nodes.get('BlogPosting')
            assert article and article.get('url') == url and article.get('headline') and article.get('datePublished'), f'{url}: article structured data'
            assert page_metadata.get('og:type') == 'article', f'{url}: Open Graph article type'
    check_alternatives_store_utm(results)
    check_title_suffix(results)
    check_product_responsive_shots(root, results)
    check_cws_links(root)
    check_note_code_block(root, results)
    robots = RobotFileParser()
    robots.parse((root / 'robots.txt').read_text().splitlines())
    assert robots.site_maps() == [canonical + 'sitemap.xml'], 'Robots references the canonical sitemap'
    for crawler in ('Googlebot', 'bingbot', '*'):
        assert robots.can_fetch(crawler, canonical), 'Homepage remains crawlable'
        for asset_path in ('css/main.css', 'js/app.js', 'fonts/BricolageGrotesque-Latin.woff2', 'fonts/Newsreader-Latin.woff2', 'og/og-default.png'):
            assert robots.can_fetch(crawler, canonical + asset_path), f'Render asset remains crawlable: {asset_path}'
    for asset in ('og/og-default.png', 'og/og-clipstay.png', 'img/favicon.ico', 'img/favicon.svg', 'img/apple-touch-icon.png'):
        assert (root / asset).is_file(), f'Missing asset: {asset}'
    assert (root / 'site.webmanifest').is_file(), 'Missing asset: site.webmanifest'
    check_static_img_versions(root)
    print(
        f'PASS: {len(results)} pages; {len(project_urls)} store project page(s), '
        f'{len(SOURCE_PROJECTS)} source project page(s), '
        f'{len(ACTOR_PROJECTS)} actor project page(s), anchors, local assets, SEO and structured data'
    )


def check_store_query_join():
    """A listing query stays in the query string when UTM and /reviews are added."""
    hugo = shutil.which('hugo')
    if not hugo:
        raise SystemExit('hugo is required to check store URL query joining')
    repo = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as tmp_name:
        tmp = Path(tmp_name)
        content = tmp / 'content'
        shutil.copytree(repo / 'content', content)
        for ext, slug in OUR_LISTINGS.items():
            path = content / f'{slug}.md'
            text = path.read_text(encoding='utf-8')
            bare = f'https://chromewebstore.google.com/detail/{ext}'
            needle = f'storeURL: "{bare}"'
            assert text.count(needle) == 1, f'{slug}: storeURL to patch'
            path.write_text(text.replace(needle, f'storeURL: "{bare}?hl=en"', 1), encoding='utf-8')
        dest = tmp / 'site'
        built = subprocess.run(
            [hugo, '--environment', 'production', '--destination', str(dest), '--contentDir', str(content)],
            cwd=repo, capture_output=True, text=True)
        if built.returncode != 0:
            sys.stderr.write(built.stdout)
            sys.stderr.write(built.stderr)
            raise SystemExit(f'hugo store-query build failed ({built.returncode})')
        for ext, slug in OUR_LISTINGS.items():
            bare = f'https://chromewebstore.google.com/detail/{ext}'
            page = Page()
            page.feed((dest / slug / 'index.html').read_text(encoding='utf-8'))
            hrefs = [attrs.get('href') for tag, attrs in page.elements if tag == 'a']
            add = (f'{bare}?hl=en&utm_source=ermolov.dev&utm_medium=referral'
                   f'&utm_campaign={slug}&utm_content=hero-add')
            review = (f'{bare}/reviews?hl=en&utm_source=ermolov.dev'
                      f'&utm_medium=referral&utm_campaign={slug}-reviews&utm_content=hero-review')
            assert add in hrefs, f'{slug}: Add to Chrome keeps the existing query'
            if slug == 'pagestay':
                assert review not in hrefs, f'{slug}: Leave a review stays hidden while CWS has no ratings'
            else:
                assert review in hrefs, f'{slug}: Leave a review keeps the existing query before UTM'
            assert '?hl=en/reviews' not in '\n'.join(hrefs), f'{slug}: reviews path must stay out of the query'
            schema = json.loads(''.join(page.schema_text))
            installs = [node.get('installUrl') for node in schema.get('@graph', [])
                        if node.get('@type') == 'SoftwareApplication']
            assert installs == [f'{bare}?hl=en'], f'{slug}: installUrl stays the listing, without UTM'
    print('PASS: store URL query joining')


def expect_check_failure(root, label, needle):
    """A mutated build must fail, and the message must name that break."""
    try:
        check(root)
    except AssertionError as error:
        message = str(error)
        assert needle in message, f'{label}: unexpected failure: {message}'
        return
    raise AssertionError(f'{label}: checker accepted a broken build')


def expect_workspace_failure(root, label, needle):
    """A broken Workspace MCP card or page must fail, and the message must name that break."""
    expect_check_failure(root, label, needle)


def prove_hero_products_visible(root):
    """Hidden, commented or data-href hero tiles must fail the hero products check."""
    root = Path(root).resolve()
    home = root / 'index.html'
    original = home.read_text(encoding='utf-8')
    clipstay_li = (
        '<li>\n'
        '            <a href="/clipstay/">\n'
        '              <img src="' + versioned_static_img('/img/clipstay/icon-128.png') + '" alt="" width="44" height="44">\n'
        '              <span class="hero-products__text">\n'
        '                <span class="hero-products__name">Clipstay</span>\n'
        '                <span class="hero-products__caption">Clipboard history for Chrome</span>\n'
        '              </span>\n'
        '            </a>\n'
        '          </li>'
    )
    cases = (
        (
            'hero tile hidden',
            clipstay_li,
            clipstay_li.replace('<li>', '<li hidden>', 1),
            '/clipstay/: hero tile must be visible',
        ),
        (
            'hero list hidden',
            '<ul class="hero-products__list">',
            '<ul class="hero-products__list" hidden>',
            '/clipstay/: hero tile must be visible',
        ),
        (
            'hero link aria-hidden',
            '            <a href="/clipstay/">',
            '            <a href="/clipstay/" aria-hidden="true" tabindex="-1">',
            '/clipstay/: hero product link must be visible',
        ),
        (
            'hero tile display none',
            clipstay_li,
            clipstay_li.replace('<li>', '<li style="display:none">', 1),
            '/clipstay/: hero tile must be visible',
        ),
        (
            'hero list commented out',
            None,
            None,
            'hero products follow project weight',
        ),
        (
            'extra hero link',
            '</ul>\n      </nav>',
            '</ul><a href="https://example.com/">x</a>\n      </nav>',
            'hero products row has exactly one link per tile',
        ),
        (
            'data-href disguise',
            '            <a href="/clipstay/">',
            '            <a data-href="/clipstay/" href="https://example.com/">',
            'hero product link https://example.com/',
        ),
    )
    try:
        for label, old, new, needle in cases:
            if label == 'hero list commented out':
                match = re.search(
                    r'<ul class="hero-products__list">.*?</ul>',
                    original,
                    re.DOTALL,
                )
                assert match, f'{label}: hero list'
                mutated = original[:match.start()] + f'<!-- {match.group(0)} -->' + original[match.end():]
                home.write_text(mutated, encoding='utf-8')
            else:
                assert original.count(old) == 1, f'{label}: expected one occurrence of {old!r}'
                home.write_text(original.replace(old, new, 1), encoding='utf-8')
            expect_check_failure(root, label, needle)
            home.write_text(original, encoding='utf-8')
            print(f'FAIL check_site: {label}')
    finally:
        home.write_text(original, encoding='utf-8')
    check(root)
    print('PASS: hero products row visibility and href attributes are pinned')


def prove_workspace_copy_pinned(root):
    """Name, tagline and meta-link class are checked on their own elements, not via alt text."""
    root = Path(root).resolve()
    home = root / 'index.html'
    page = root / 'workspace-mcp' / 'index.html'
    original_home = home.read_text(encoding='utf-8')
    original_page = page.read_text(encoding='utf-8')
    tagline_p = f'<p class="project__tagline">{WORKSPACE_TAGLINE}</p>'
    name_a = f'<a href="/workspace-mcp/">{WORKSPACE_NAME}</a>'
    heading = f'<h1 id="product-title" class="hero__title">{WORKSPACE_TAGLINE}</h1>'
    brand = (
        f'<p class="product-hero__brand"><img src="{versioned_static_img("/img/workspace-mcp/icon-128.png")}" '
        f'alt="" width="44" height="44"><span>{WORKSPACE_NAME}</span></p>'
    )
    github_class = 'class="btn btn--primary project__link" href="https://github.com/viktorermolov/workspace-mcp?'
    article_class = 'class="project__link" href="/articles/workspace-mcp/"'
    cases = (
        ('tagline removed', home, original_home, tagline_p, '', 'homepage Workspace MCP card: tagline'),
        (
            'tagline changed',
            home,
            original_home,
            tagline_p,
            '<p class="project__tagline">A shared task board for AI agents.</p>',
            'homepage Workspace MCP card: tagline',
        ),
        (
            'card name changed',
            home,
            original_home,
            name_a,
            '<a href="/workspace-mcp/">Workspace</a>',
            'homepage Workspace MCP card: name',
        ),
        (
            'page heading changed',
            page,
            original_page,
            heading,
            '<h1 id="product-title" class="hero__title">A shared task board.</h1>',
            f'{WORKSPACE_URL}: heading',
        ),
        (
            'brand name changed',
            page,
            original_page,
            brand,
            brand.replace(f'<span>{WORKSPACE_NAME}</span>', '<span>Workspace</span>', 1),
            f'{WORKSPACE_URL}: brand name',
        ),
        (
            'github link class removed',
            home,
            original_home,
            github_class,
            github_class.replace('project__link', 'text-link', 1),
            'homepage Workspace MCP card: project__link',
        ),
        (
            'article link class removed',
            home,
            original_home,
            article_class,
            article_class.replace('class="project__link"', 'class="text-link"', 1),
            'homepage Workspace MCP card: project__link',
        ),
    )
    try:
        for label, path, original, old, new, needle in cases:
            assert original.count(old) == 1, f'{label}: expected one occurrence, found {original.count(old)}'
            path.write_text(original.replace(old, new, 1), encoding='utf-8')
            expect_workspace_failure(root, label, needle)
            path.write_text(original, encoding='utf-8')
            print(f'FAIL check_site: {label}')
    finally:
        home.write_text(original_home, encoding='utf-8')
        page.write_text(original_page, encoding='utf-8')
    check(root)
    print('PASS: Workspace MCP name, tagline and meta-link class are pinned to their elements')


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else 'public'
    check(root)
    prove_hero_products_visible(root)
    prove_workspace_copy_pinned(root)
    check_store_query_join()


if __name__ == '__main__':
    main()
