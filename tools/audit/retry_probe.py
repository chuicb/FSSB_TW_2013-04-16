"""Shared notation for the continuation of 19:10/13 → 11:143. Offline observations only."""

from client import publish

PAIR = 11, 143
OLD = 11, 6
STAND = 1, 19


def text(pair):
    return ':'.join(map(str, pair))


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        '[被封後改投](../retry.md) · [值 7 的來路](block-retry.md) · [出手與計分](../jumper.md) · [投失搶板](../rebound.md)',
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'retry-{name}.md', lines, check)
