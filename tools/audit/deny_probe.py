"""Defending the two TW alley-oops. Common constants; no live observations."""

from client import publish

RECEIVE = 0x502840
TIP = 0x5060C0
DT = 1 / 16


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        (
            '[空接防守](../deny.md) · [空中接力](../alley.md) · [火鍋](../block.md) · [搶板](../rebound.md) · [計次](../legacy.md) · '
            f'[工具](../../tools/audit/deny_{name}.py)'
        ),
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'deny-{name}.md', lines, check)
