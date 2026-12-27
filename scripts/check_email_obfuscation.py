#!/usr/bin/env python3
"""Check email obfuscation stays off and built mailto links are exempt.

No network requests or credentials are used. CI checks the repository
definition and a Hugo build. It does not fetch production: live HTML keeps
the Cloudflare rewrite until the template change is deployed.
scripts/check_live_email.py is the post-deploy fetch and is not part of CI.
"""
import json
import re
import sys
from pathlib import Path

from check_site import (
    ARTICLE_SLUGS,
    ARTICLES_SECTION,
    REMOVED_NOTE_SLUGS,
    alias_redirect,
    assert_alias_has_no_email,
    check,
    homepage_alias_redirect,
)

ROOT = Path(__file__).resolve().parents[1]
DEFINITION = {
    'zone_id': '3532291be695455e1ce46639f0a7dcb4',
    'id': 'email_obfuscation',
    'value': 'off',
}
OPEN = '<!--email_off-->'
CLOSE = '<!--/email_off-->'
REGION = re.compile(re.escape(OPEN) + r'(.*?)' + re.escape(CLOSE), re.DOTALL)
MAILTO = 'mailto:viktor@ermolov.dev'
ADDRESS = 'viktor@ermolov.dev'
REQUIRED = (
    'index.html',
    '404.html',
    'clipstay/index.html',
    'pagestay/index.html',
    'clipstay/privacy/index.html',
    'pagestay/privacy/index.html',
    'clipstay/refunds/index.html',
    'pagestay/refunds/index.html',
    'clipstay/alternatives/index.html',
    'pagestay/alternatives/index.html',
    'workspace-mcp/index.html',
    'companies-house/index.html',
    'mdrw/index.html',
    'mdrw/support/index.html',
    'mdrw/privacy/index.html',
    'orefall/index.html',
    'orefall/support/index.html',
    'orefall/privacy/index.html',
    'voltgrave/index.html',
    'voltgrave/support/index.html',
    'voltgrave/privacy/index.html',
)


def check_definition(payload):
    assert payload == DEFINITION, (
        'email-obfuscation.json must record only email_obfuscation=off '
        f'for zone {DEFINITION["zone_id"]}'
    )


def check_page(path, html):
    assert html.count(OPEN) == html.count(CLOSE), f'{path}: unbalanced email_off comments'
    assert OPEN in html, f'{path}: missing email_off exception'
    regions = REGION.findall(html)
    assert regions, f'{path}: email_off comments are not paired'
    for region in regions:
        assert OPEN not in region and CLOSE not in region, f'{path}: nested email_off comments'
    stripped = REGION.sub('', html)
    assert OPEN not in stripped and CLOSE not in stripped, f'{path}: email_off comment left outside a pair'
    assert 'mailto:' not in stripped, f'{path}: mailto link is outside email_off'
    assert ADDRESS not in stripped, f'{path}: contact address is outside email_off'
    assert MAILTO in html, f'{path}: missing {MAILTO}'
    assert '/cdn-cgi/l/email-protection' not in html, f'{path}: built HTML must not contain the edge rewrite'
    assert '__cf_email__' not in html, f'{path}: built HTML must not contain the edge rewrite'


def check_built_pages(root):
    pages = sorted(path for path in root.rglob('*.html') if path.is_file())
    assert pages, f'{root}: no HTML pages'
    missing = [rel for rel in REQUIRED if not (root / rel).is_file()]
    assert not missing, f'{root}: missing {missing}'
    removed_aliases = {f'notes/{slug}/index.html' for slug in REMOVED_NOTE_SLUGS}
    article_aliases = {f'notes/{slug}/index.html' for slug in ARTICLE_SLUGS}
    notes_index = 'notes/index.html'
    notes_is_articles_alias = (
        (root / notes_index).is_file()
        and alias_redirect((root / notes_index).read_text(), ARTICLES_SECTION))
    alias_pages = 0
    content_pages = 0
    for path in pages:
        relative = path.relative_to(root)
        label = relative.as_posix()
        html = path.read_text()
        if label in removed_aliases:
            assert_alias_has_no_email(label, html)
            assert homepage_alias_redirect(html), (
                f'{relative}: removed note must be a homepage alias with no email address')
            alias_pages += 1
            continue
        if label in article_aliases:
            target = f'{ARTICLES_SECTION}{label.split("/")[1]}/'
            assert_alias_has_no_email(label, html)
            assert alias_redirect(html, target), (
                f'{relative}: article alias must refresh to {target} with no email address')
            alias_pages += 1
            continue
        if label == notes_index and notes_is_articles_alias:
            assert_alias_has_no_email(label, html)
            assert alias_redirect(html, ARTICLES_SECTION), (
                f'{relative}: old /notes/ path alias must refresh to {ARTICLES_SECTION} with no email address')
            alias_pages += 1
            continue
        check_page(relative, html)
        content_pages += 1
    expected_aliases = len(REMOVED_NOTE_SLUGS) + len(ARTICLE_SLUGS) + (1 if notes_is_articles_alias else 0)
    assert alias_pages == expected_aliases, (
        f'alias redirects: expected {expected_aliases}, found {alias_pages}')
    return content_pages


def prove_alias_email_rejected(root):
    """Each injected address or edge-rewrite marker must fail both checkers."""
    path = root / 'notes' / 'dependable-automation' / 'index.html'
    original = path.read_text()
    injections = (
        ('bare address', '<body><p>viktor@ermolov.dev</p></body>'),
        ('cdn-cgi marker', '<a href="/cdn-cgi/l/email-protection"></a>'),
        ('cf email class', '<span class="__cf_email__"></span>'),
        ('entity mailto', '<p>&#109;ailto:</p>'),
        ('other address', '<p>other@example.com</p>'),
    )
    runners = (
        ('check_email_obfuscation', check_built_pages),
        ('check_site', check),
    )
    try:
        for label, snippet in injections:
            path.write_text(original.replace('</html>', snippet + '\n</html>', 1))
            for name, runner in runners:
                try:
                    runner(root)
                except AssertionError as error:
                    message = str(error)
                    assert 'notes/dependable-automation/index.html' in message, (
                        f'{label} via {name} did not name the alias file: {message}')
                    print(f'FAIL {name}: {label}: {message}')
                    continue
                raise AssertionError(f'{label}: {name} accepted an alias that must be rejected')
    finally:
        path.write_text(original)
    check_built_pages(root)
    print('PASS: alias files restored and the clean build still passes')


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: python3 scripts/check_email_obfuscation.py <hugo-destination>')
    root = Path(sys.argv[1]).resolve()
    payload = json.loads((ROOT / 'infrastructure/cloudflare/email-obfuscation.json').read_text())
    check_definition(payload)
    content_pages = check_built_pages(root)
    print(f'PASS: email_obfuscation=off and {content_pages} HTML pages keep mailto inside email_off')
    prove_alias_email_rejected(root)


if __name__ == '__main__':
    main()
