#!/usr/bin/env python3
"""Check the repository canonical-redirect definition.

No network requests or credentials are used. CI checks the recorded ruleset
only; it does not read or change Cloudflare.
"""
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTES_REF = 'ermolov_notes_removed'
ARTICLES_REF = 'ermolov_notes_to_articles'
RULE_ORDER = (
    'ermolov_index_canonical',
    NOTES_REF,
    ARTICLES_REF,
    'ermolov_trailing_slash',
    'ermolov_www_canonical',
)
NOTES_PATHS = (
    '/notes/dependable-automation',
    '/notes/dependable-automation/',
    '/notes/does-this-need-ai',
    '/notes/does-this-need-ai/',
    '/notes/first-saas-release',
    '/notes/first-saas-release/',
)
UNMATCHED_NOTES_PATHS = (
    '/notes',
    '/notes/',
    '/notes/__probe-notes-unlock__',
    '/notes/__probe-notes-unlock__/',
    '/notes/dependable-automation/extra',
)
ALIAS_LINE = re.compile(r'^\s+-\s+(/[^\s"\']*)\s*$')
ARTICLES_ACTION = {
    'from_value': {
        'status_code': 301,
        'target_url': {
            'expression': 'concat("https://ermolov.dev", wildcard_replace(http.request.uri.path, "/notes/*", "/articles/${1}"))'
        },
        'preserve_query_string': True,
    }
}
ARTICLES_UNMATCHED = ('/notes', '/notes/index.xml') + NOTES_PATHS
NOTES_EXPRESSION = re.compile(
    r'\(http\.host in \{"ermolov\.dev" "www\.ermolov\.dev"\}\) and '
    r'\(http\.request\.method in \{"GET" "HEAD"\}\) and '
    r'\(http\.request\.uri\.path in \{(?P<paths>.*)\}\)'
)
NOTES_ACTION = {
    'from_value': {
        'status_code': 301,
        'target_url': {'value': 'https://ermolov.dev/'},
        'preserve_query_string': False,
    }
}
OTHER_RULES = {
    'ermolov_index_canonical': {
        'ref': 'ermolov_index_canonical',
        'description': 'Canonical homepage without index.html',
        'expression': '(http.host in {"ermolov.dev" "www.ermolov.dev"}) and (http.request.method in {"GET" "HEAD"}) and http.request.uri.path eq "/index.html"',
        'action': 'redirect',
        'action_parameters': {
            'from_value': {
                'status_code': 301,
                'target_url': {'value': 'https://ermolov.dev/'},
                'preserve_query_string': True,
            }
        },
        'enabled': True,
    },
    'ermolov_trailing_slash': {
        'ref': 'ermolov_trailing_slash',
        'description': 'Directory pages without trailing slash to slash version',
        'expression': '(http.host in {"ermolov.dev" "www.ermolov.dev"}) and (http.request.method in {"GET" "HEAD"}) and (http.request.uri.path in {"/clipstay" "/pagestay" "/workspace-mcp" "/clipstay/alternatives" "/pagestay/alternatives" "/clipstay/privacy" "/pagestay/privacy" "/clipstay/refunds" "/pagestay/refunds"})',
        'action': 'redirect',
        'action_parameters': {
            'from_value': {
                'status_code': 301,
                'target_url': {
                    'expression': 'concat("https://ermolov.dev", http.request.uri.path, "/")'
                },
                'preserve_query_string': True,
            }
        },
        'enabled': True,
    },
    'ermolov_www_canonical': {
        'ref': 'ermolov_www_canonical',
        'description': 'Canonical apex for public pages and assets',
        'expression': 'http.host eq "www.ermolov.dev" and (http.request.method in {"GET" "HEAD"}) and not starts_with(http.request.uri.path, "/api/") and not starts_with(http.request.uri.path, "/cdn-cgi/")',
        'action': 'redirect',
        'action_parameters': {
            'from_value': {
                'status_code': 301,
                'target_url': {
                    'expression': 'concat("https://ermolov.dev", http.request.uri.path)'
                },
                'preserve_query_string': True,
            }
        },
        'enabled': True,
    },
}


def notes_paths(expression):
    match = NOTES_EXPRESSION.fullmatch(expression)
    assert match, 'notes redirect must keep the apex/www GET/HEAD scope and an exact path list'
    quoted = ' '.join(json.dumps(path) for path in NOTES_PATHS)
    assert match.group('paths') == quoted, (
        'notes redirect must list only the three removed slugs, with and without a trailing slash'
    )
    return tuple(json.loads(item) for item in match.group('paths').split(' '))


def article_aliases():
    """Return the /notes/ aliases declared in content/articles front matter."""
    aliases = []
    for path in sorted((ROOT / 'content/articles').glob('*.md')):
        lines = path.read_text().split('\n')
        assert lines[0] == '---', f'{path.name} must start with front matter'
        in_aliases = False
        for line in lines[1:]:
            if line == '---':
                break
            if line.startswith('aliases:'):
                assert line.strip() == 'aliases:', (
                    f'{path.name}: write aliases as a block list of unquoted paths'
                )
                in_aliases = True
                continue
            if in_aliases:
                match = ALIAS_LINE.match(line)
                if match:
                    if match.group(1).startswith('/notes/'):
                        aliases.append(match.group(1))
                    continue
                assert not line[:1].isspace() and not line.startswith('-'), (
                    f'{path.name}: unreadable alias line {line!r}; use "  - /path/"'
                )
                in_aliases = False
    return aliases


def articles_paths(expression):
    match = NOTES_EXPRESSION.fullmatch(expression)
    assert match, 'notes-to-articles redirect must keep the apex/www GET/HEAD scope and an exact path list'
    paths = tuple(json.loads(item) for item in match.group('paths').split(' '))
    assert match.group('paths') == ' '.join(json.dumps(path) for path in paths)
    return paths


def check_articles_rule(rule):
    paths = articles_paths(rule['expression'])
    aliases = article_aliases()
    assert '/notes/' in aliases, 'the articles section must keep the /notes/ alias'
    assert len(paths) == len(set(paths)), 'notes-to-articles paths must not repeat'
    assert set(paths) == set(aliases), (
        'notes-to-articles paths must equal the /notes/ aliases in content/articles: '
        f'missing {sorted(set(aliases) - set(paths))}, extra {sorted(set(paths) - set(aliases))}'
    )
    for path in paths:
        assert path.startswith('/notes/') and path.endswith('/'), f'{path} must be a /notes/ directory path'
    for path in ARTICLES_UNMATCHED:
        assert path not in paths, f'{path} must not redirect to /articles/'
    assert 'starts_with(' not in rule['expression']
    assert rule['description'] == 'Renamed notes articles to /articles/'
    assert rule['action'] == 'redirect'
    assert rule['action_parameters'] == ARTICLES_ACTION
    assert rule['enabled'] is True


def check_definition(ruleset):
    assert ruleset.get('name') == 'ermolov.dev canonical URLs', 'Redirect ruleset name changed'
    assert ruleset.get('kind') == 'zone', 'Redirect ruleset must remain zone-scoped'
    assert ruleset.get('phase') == 'http_request_dynamic_redirect', 'Wrong redirect phase'
    assert set(ruleset) == {'name', 'kind', 'phase', 'rules'}, 'Unexpected redirect ruleset fields'
    rules = ruleset.get('rules')
    assert [rule.get('ref') for rule in rules] == list(RULE_ORDER), 'Redirect rule order changed'
    for rule in rules:
        assert set(rule) == {
            'ref', 'description', 'expression', 'action', 'action_parameters', 'enabled'
        }, f"Unexpected fields on {rule.get('ref')}"
        if rule['ref'] == NOTES_REF:
            paths = notes_paths(rule['expression'])
            assert paths == NOTES_PATHS, f'notes redirect paths changed: {paths}'
            for path in UNMATCHED_NOTES_PATHS:
                assert path not in paths, f'{path} must not 301 to the homepage'
            assert 'starts_with(http.request.uri.path, "/notes/")' not in rule['expression']
            assert rule['description'] == 'Removed notes slugs to homepage'
            assert rule['action'] == 'redirect'
            assert rule['action_parameters'] == NOTES_ACTION
            assert rule['enabled'] is True
        elif rule['ref'] == ARTICLES_REF:
            check_articles_rule(rule)
        else:
            assert rule == OTHER_RULES[rule['ref']], f"{rule['ref']} changed"


def main():
    ruleset = json.loads((ROOT / 'infrastructure/cloudflare/canonical-redirects.json').read_text())
    check_definition(ruleset)
    print('PASS: canonical redirects keep the narrowed notes rule, the notes-to-articles rule and the other three rules')


if __name__ == '__main__':
    main()
